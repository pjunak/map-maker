"""Run one heavy command at a time on this machine, on a part of its processor.

    python tools/heavy.py [--cpus 8] [--memory 21] [--wait 240] [--timeout 60] -- COMMAND ARG...

The development machine resets when every core is loaded for minutes, which happens when
several builds, test runs or sweeps run side by side. Every build, test run, app run and
sweep is started through this guard. It

1. waits its turn: one guarded command runs at a time, in the order they asked;
2. waits until nothing else loads the machine (a run started without the guard);
3. keeps the command and everything it starts on the first ``--cpus`` logical processors
   and caps the thread pools of Numba and the BLAS libraries to as many;
4. caps the memory the command and everything it starts may commit together at
   ``--memory`` GiB (default 70 % of the machine's physical memory, rounded down; 0 means
   no ceiling), so a runaway run fails to allocate instead of paging the machine to a
   standstill, and reports the peak when the command ends;
5. ends the command and everything it started when ``--timeout`` minutes pass (30
   unless another figure is given; 0 means no limit), or when the guard itself is ended.
   A run that hangs or outgrows its estimate would otherwise hold the machine's one
   place for hours.

It exits with the command's status, 124 after a timeout, 75 when the machine stayed busy
for ``--wait`` minutes, 70 when the limits could not be set and 127 when the program is
not found. Outside Windows it only caps the thread pools and applies the timeout;
``--memory`` is accepted and ignored. Tests name a private mutex in
``MAP_MAKER_HEAVY_MUTEX`` so they do not queue behind real runs.
"""

import argparse
import ctypes
import os
import shutil
import subprocess
import sys
import time
from ctypes import wintypes

MUTEX = os.environ.get("MAP_MAKER_HEAVY_MUTEX", "Local\\map-maker-heavy-run")
IDLE_LOAD = 0.25  # the share of the processor others may use when a command starts
SAMPLE_S = 10.0
MEMORY_SHARE = 0.7  # the default memory ceiling, as a share of physical memory
TIMEOUT_MINUTES = 30.0  # the default time limit of a command
THREAD_SETTINGS = ("NUMBA_NUM_THREADS", "OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS",
                   "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS")
LIMITS_FAILED, BUSY, TIMED_OUT, NOT_FOUND = 70, 75, 124, 127


def say(text: str) -> None:
    print(f"[heavy {time.strftime('%H:%M:%S')}] {text}", file=sys.stderr, flush=True)


class _Times(ctypes.Structure):
    _fields_ = (("low", wintypes.DWORD), ("high", wintypes.DWORD))

    def ticks(self) -> int:
        return (self.high << 32) | self.low


class _JobLimits(ctypes.Structure):
    _fields_ = (
        ("PerProcessUserTimeLimit", ctypes.c_int64), ("PerJobUserTimeLimit", ctypes.c_int64),
        ("LimitFlags", wintypes.DWORD), ("MinimumWorkingSetSize", ctypes.c_size_t),
        ("MaximumWorkingSetSize", ctypes.c_size_t), ("ActiveProcessLimit", wintypes.DWORD),
        ("Affinity", ctypes.c_size_t), ("PriorityClass", wintypes.DWORD),
        ("SchedulingClass", wintypes.DWORD),
    )


class _JobExtendedLimits(ctypes.Structure):
    _fields_ = (
        ("BasicLimitInformation", _JobLimits), ("IoInfo", ctypes.c_uint64 * 6),
        ("ProcessMemoryLimit", ctypes.c_size_t), ("JobMemoryLimit", ctypes.c_size_t),
        ("PeakProcessMemoryUsed", ctypes.c_size_t), ("PeakJobMemoryUsed", ctypes.c_size_t),
    )


class _MemoryStatus(ctypes.Structure):
    _fields_ = (
        ("dwLength", wintypes.DWORD), ("dwMemoryLoad", wintypes.DWORD),
        ("ullTotalPhys", ctypes.c_uint64), ("ullAvailPhys", ctypes.c_uint64),
        ("ullTotalPageFile", ctypes.c_uint64), ("ullAvailPageFile", ctypes.c_uint64),
        ("ullTotalVirtual", ctypes.c_uint64), ("ullAvailVirtual", ctypes.c_uint64),
        ("ullAvailExtendedVirtual", ctypes.c_uint64),
    )


class _CompletionPort(ctypes.Structure):
    _fields_ = (("CompletionKey", ctypes.c_void_p), ("CompletionPort", wintypes.HANDLE))


JOB_MEMORY_LIMIT = 0x200
KILL_ON_JOB_CLOSE = 0x2000
EXTENDED_LIMITS = 9
ASSOCIATE_PORT = 7
MSG_JOB_MEMORY_LIMIT = 10  # a process tried to commit memory past the job's ceiling
WAIT_TIMEOUT = 0x102
GIB = 2**30


def _kernel() -> ctypes.WinDLL:
    kernel = ctypes.WinDLL("kernel32", use_last_error=True)
    kernel.CreateMutexW.restype = wintypes.HANDLE
    kernel.CreateMutexW.argtypes = (ctypes.c_void_p, wintypes.BOOL, wintypes.LPCWSTR)
    kernel.WaitForSingleObject.argtypes = (wintypes.HANDLE, wintypes.DWORD)
    kernel.GetCurrentProcess.restype = wintypes.HANDLE
    kernel.SetProcessAffinityMask.argtypes = (wintypes.HANDLE, ctypes.c_size_t)
    kernel.CreateJobObjectW.restype = wintypes.HANDLE
    kernel.CreateJobObjectW.argtypes = (ctypes.c_void_p, wintypes.LPCWSTR)
    kernel.SetInformationJobObject.argtypes = (wintypes.HANDLE, ctypes.c_int, ctypes.c_void_p,
                                               wintypes.DWORD)
    kernel.QueryInformationJobObject.argtypes = (wintypes.HANDLE, ctypes.c_int, ctypes.c_void_p,
                                                 wintypes.DWORD, ctypes.c_void_p)
    kernel.AssignProcessToJobObject.argtypes = (wintypes.HANDLE, wintypes.HANDLE)
    kernel.CreateIoCompletionPort.restype = wintypes.HANDLE
    kernel.CreateIoCompletionPort.argtypes = (wintypes.HANDLE, wintypes.HANDLE, ctypes.c_size_t,
                                              wintypes.DWORD)
    kernel.GetQueuedCompletionStatus.argtypes = (
        wintypes.HANDLE, ctypes.POINTER(wintypes.DWORD), ctypes.POINTER(ctypes.c_size_t),
        ctypes.POINTER(ctypes.c_void_p), wintypes.DWORD)
    kernel.CloseHandle.argtypes = (wintypes.HANDLE,)
    return kernel


def _load(kernel: ctypes.WinDLL, seconds: float) -> float:
    """The share of the whole processor in use over ``seconds``."""
    def read() -> tuple[int, int]:
        idle, system, user = _Times(), _Times(), _Times()
        kernel.GetSystemTimes(ctypes.byref(idle), ctypes.byref(system), ctypes.byref(user))
        return idle.ticks(), system.ticks() + user.ticks()  # system time includes idle

    idle_a, all_a = read()
    time.sleep(seconds)
    idle_b, all_b = read()
    return 1.0 - (idle_b - idle_a) / max(all_b - all_a, 1)


def _wait_turn(kernel: ctypes.WinDLL, wait_minutes: float, idle_load: float) -> bool:
    """Take the machine's one place for a heavy command; False when it stayed busy."""
    until = time.monotonic() + wait_minutes * 60
    mutex = kernel.CreateMutexW(None, False, MUTEX)  # held until this process ends
    told = False
    while kernel.WaitForSingleObject(mutex, 30_000) == WAIT_TIMEOUT:
        if not told:
            say("another guarded command is running; waiting for my turn")
            told = True
        if time.monotonic() > until:
            return False
    told = False
    while idle_load < 1.0 and (load := _load(kernel, SAMPLE_S)) > idle_load:
        if not told:
            say(f"the machine is busy ({load:.0%} of the processor); waiting until it is free")
            told = True
        if time.monotonic() > until:
            return False
        time.sleep(20)
    return True


def _default_memory_gib(kernel: ctypes.WinDLL) -> int:
    """70 % of the machine's physical memory, in whole GiB."""
    status = _MemoryStatus()
    status.dwLength = ctypes.sizeof(status)
    if not kernel.GlobalMemoryStatusEx(ctypes.byref(status)):
        raise ctypes.WinError(ctypes.get_last_error())
    return int(status.ullTotalPhys * MEMORY_SHARE // GIB)


def _confine(kernel: ctypes.WinDLL, cpus: int, memory_gib: float
             ) -> tuple[wintypes.HANDLE, wintypes.HANDLE | None]:
    """Keep this process and its children on the first ``cpus`` processors, and make a job
    that ends them all when this process ends and caps their committed memory at
    ``memory_gib`` (0: no cap). Returns the job and, with a cap, the port that reports a
    process hitting it. Raises OSError when a limit cannot be set."""
    kernel.SetProcessAffinityMask(kernel.GetCurrentProcess(), (1 << cpus) - 1)
    job = kernel.CreateJobObjectW(None, None)
    if not job:
        raise ctypes.WinError(ctypes.get_last_error())
    limits = _JobExtendedLimits()
    limits.BasicLimitInformation.LimitFlags = KILL_ON_JOB_CLOSE
    port = None
    if memory_gib > 0:
        limits.BasicLimitInformation.LimitFlags |= JOB_MEMORY_LIMIT
        limits.JobMemoryLimit = int(memory_gib * GIB)
        port = kernel.CreateIoCompletionPort(wintypes.HANDLE(-1), None, 0, 1)
        if not port:
            raise ctypes.WinError(ctypes.get_last_error())
        link = _CompletionPort(None, port)
        if not kernel.SetInformationJobObject(job, ASSOCIATE_PORT, ctypes.byref(link),
                                              ctypes.sizeof(link)):
            raise ctypes.WinError(ctypes.get_last_error())
    if not kernel.SetInformationJobObject(job, EXTENDED_LIMITS, ctypes.byref(limits),
                                          ctypes.sizeof(limits)):
        raise ctypes.WinError(ctypes.get_last_error())
    return job, port


def _hit_ceiling(kernel: ctypes.WinDLL, port: wintypes.HANDLE | None) -> bool:
    """Whether the job reported a process trying to commit past the ceiling."""
    if port is None:
        return False
    size, key, overlapped = wintypes.DWORD(), ctypes.c_size_t(), ctypes.c_void_p()
    while kernel.GetQueuedCompletionStatus(port, ctypes.byref(size), ctypes.byref(key),
                                           ctypes.byref(overlapped), 0):
        if size.value == MSG_JOB_MEMORY_LIMIT:
            return True
    return False


def _report_memory(kernel: ctypes.WinDLL, job: wintypes.HANDLE, port: wintypes.HANDLE | None,
                   memory_gib: float) -> None:
    """Say the most memory the command and its children held together."""
    limits = _JobExtendedLimits()
    if not kernel.QueryInformationJobObject(job, EXTENDED_LIMITS, ctypes.byref(limits),
                                            ctypes.sizeof(limits), None):
        say("could not read the peak memory of the command")
        return
    peak = f"peak committed memory {limits.PeakJobMemoryUsed / GIB:.2f} GiB"
    if _hit_ceiling(kernel, port):
        say(f"{peak}; the command ran into the memory ceiling of {memory_gib:g} GiB")
    else:
        say(peak)


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=(__doc__ or "").split("\n")[0])
    parser.add_argument("--cpus", type=int, default=8,
                        help="logical processors the command may use (default 8 of 16)")
    parser.add_argument("--memory", type=float, default=None,
                        help="GiB of committed memory the command and its children may hold "
                             "together (default 70%% of physical memory; 0 for no ceiling; "
                             "Windows only)")
    parser.add_argument("--wait", type=float, default=240.0,
                        help="minutes to wait for a busy machine (default 240)")
    parser.add_argument("--timeout", type=float, default=TIMEOUT_MINUTES,
                        help="minutes after which the command is ended (default 30; 0 for "
                             "no limit); give about twice the time the run should take")
    parser.add_argument("--idle-load", type=float, default=IDLE_LOAD,
                        help="share of the processor others may use at the start "
                             "(default 0.25; 1 skips the check; raise it only to "
                             "test the guard)")
    parser.add_argument("command", nargs=argparse.REMAINDER)
    args = parser.parse_args(argv)
    command = args.command[1:] if args.command[:1] == ["--"] else args.command
    if not command:
        parser.error("give a command after --")
    program = shutil.which(command[0])
    if program is None:
        say(f"no such program: {command[0]}")
        return NOT_FOUND
    command[0] = os.path.abspath(program)
    cpus = max(1, min(args.cpus, os.cpu_count() or 1))
    env = dict(os.environ)
    for name in THREAD_SETTINGS:
        env[name] = str(cpus)

    job = None
    port = None
    kernel = None
    memory_gib = 0.0
    ceiling = ""
    if sys.platform == "win32":
        kernel = _kernel()
        if not _wait_turn(kernel, args.wait, args.idle_load):
            say(f"the machine stayed busy for {args.wait:g} minutes; nothing was started")
            return BUSY
        try:
            memory_gib = _default_memory_gib(kernel) if args.memory is None else args.memory
            job, port = _confine(kernel, cpus, memory_gib)
        except OSError as error:
            say(f"could not set the limits of the command ({error}); nothing was started")
            return LIMITS_FAILED
        ceiling = f", at most {memory_gib:g} GiB" if memory_gib > 0 else ", no memory ceiling"
    limit = f", for at most {args.timeout:g} minutes" if args.timeout > 0 else ", no time limit"
    say(f"starting on {cpus} processors{ceiling}{limit}: {' '.join(command)[:120]}")
    started = time.monotonic()
    process = subprocess.Popen(command, env=env)
    if (kernel is not None and job is not None
            and not kernel.AssignProcessToJobObject(job, int(process._handle))):  # type: ignore[attr-defined]
        error = ctypes.WinError(ctypes.get_last_error())
        process.kill()
        say(f"could not put the command into its limits ({error}); it was ended")
        return LIMITS_FAILED
    try:
        status = process.wait(args.timeout * 60 if args.timeout > 0 else None)
    except subprocess.TimeoutExpired:
        say(f"ended after {args.timeout:g} minutes")
        process.kill()
        if kernel is not None and job is not None:
            kernel.CloseHandle(job)  # ends everything the command started
        return TIMED_OUT
    if kernel is not None and job is not None:
        _report_memory(kernel, job, port, memory_gib)
    say(f"finished with status {status} after {(time.monotonic() - started) / 60:.1f} minutes")
    return status


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
