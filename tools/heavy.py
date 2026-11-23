"""Run one heavy command at a time on this machine, on a part of its processor.

    python tools/heavy.py [--cpus 8] [--wait 240] [--timeout 60] -- COMMAND ARG...

The development machine resets when every core is loaded for minutes, which happens when
several builds, test runs or sweeps run side by side. Every build, test run, app run and
sweep is started through this guard. It

1. waits its turn: one guarded command runs at a time, in the order they asked;
2. waits until nothing else loads the machine (a run started without the guard);
3. keeps the command and everything it starts on the first ``--cpus`` logical processors
   and caps the thread pools of Numba and the BLAS libraries to as many;
4. ends the command and everything it started when ``--timeout`` minutes pass, or when
   the guard itself is ended.

It exits with the command's status, 124 after a timeout, 75 when the machine stayed busy
for ``--wait`` minutes and 127 when the program is not found. Outside Windows it only
caps the thread pools and applies the timeout.
"""

import argparse
import ctypes
import os
import shutil
import subprocess
import sys
import time
from ctypes import wintypes

MUTEX = "Local\\map-maker-heavy-run"
IDLE_LOAD = 0.25  # the share of the processor others may use when a command starts
SAMPLE_S = 10.0
THREAD_SETTINGS = ("NUMBA_NUM_THREADS", "OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS",
                   "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS")
BUSY, TIMED_OUT, NOT_FOUND = 75, 124, 127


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


KILL_ON_JOB_CLOSE = 0x2000
EXTENDED_LIMITS = 9
WAIT_TIMEOUT = 0x102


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
    kernel.AssignProcessToJobObject.argtypes = (wintypes.HANDLE, wintypes.HANDLE)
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
    while (load := _load(kernel, SAMPLE_S)) > idle_load:
        if not told:
            say(f"the machine is busy ({load:.0%} of the processor); waiting until it is free")
            told = True
        if time.monotonic() > until:
            return False
        time.sleep(20)
    return True


def _confine(kernel: ctypes.WinDLL, cpus: int) -> wintypes.HANDLE:
    """Keep this process and its children on the first ``cpus`` processors, and make a job
    that ends them all when this process ends."""
    kernel.SetProcessAffinityMask(kernel.GetCurrentProcess(), (1 << cpus) - 1)
    job = kernel.CreateJobObjectW(None, None)
    limits = _JobExtendedLimits()
    limits.BasicLimitInformation.LimitFlags = KILL_ON_JOB_CLOSE
    kernel.SetInformationJobObject(job, EXTENDED_LIMITS, ctypes.byref(limits),
                                   ctypes.sizeof(limits))
    return job


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=(__doc__ or "").split("\n")[0])
    parser.add_argument("--cpus", type=int, default=8,
                        help="logical processors the command may use (default 8 of 16)")
    parser.add_argument("--wait", type=float, default=240.0,
                        help="minutes to wait for a busy machine (default 240)")
    parser.add_argument("--timeout", type=float, default=None,
                        help="minutes after which the command is ended")
    parser.add_argument("--idle-load", type=float, default=IDLE_LOAD,
                        help="share of the processor others may use at the start "
                             "(default 0.25; raise it only to test the guard)")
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
    kernel = None
    if sys.platform == "win32":
        kernel = _kernel()
        if not _wait_turn(kernel, args.wait, args.idle_load):
            say(f"the machine stayed busy for {args.wait:g} minutes; nothing was started")
            return BUSY
        job = _confine(kernel, cpus)
    say(f"starting on {cpus} processors: {' '.join(command)[:120]}")
    started = time.monotonic()
    process = subprocess.Popen(command, env=env)
    if kernel is not None and job is not None:
        kernel.AssignProcessToJobObject(job, int(process._handle))  # type: ignore[attr-defined]
    try:
        status = process.wait(None if args.timeout is None else args.timeout * 60)
    except subprocess.TimeoutExpired:
        say(f"ended after {args.timeout:g} minutes")
        process.kill()
        if kernel is not None and job is not None:
            kernel.CloseHandle(job)  # ends everything the command started
        return TIMED_OUT
    say(f"finished with status {status} after {(time.monotonic() - started) / 60:.1f} minutes")
    return status


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
