"""The physical memory this machine has available right now."""

import ctypes
import sys
from pathlib import Path

MEMINFO = Path("/proc/meminfo")


class _MemoryStatus(ctypes.Structure):
    _fields_ = [
        ("length", ctypes.c_ulong),
        ("load", ctypes.c_ulong),
        ("total_phys", ctypes.c_ulonglong),
        ("avail_phys", ctypes.c_ulonglong),
        ("total_page_file", ctypes.c_ulonglong),
        ("avail_page_file", ctypes.c_ulonglong),
        ("total_virtual", ctypes.c_ulonglong),
        ("avail_virtual", ctypes.c_ulonglong),
        ("avail_extended_virtual", ctypes.c_ulonglong),
    ]


def available_memory_bytes() -> int | None:
    """Bytes of physical memory programs can use without paging, or None when unknown.

    Windows reports it through ``GlobalMemoryStatusEx``, Linux through ``MemAvailable``.
    Other systems, and any failure to read, give None.
    """
    try:
        if sys.platform == "win32":
            status = _MemoryStatus()
            status.length = ctypes.sizeof(status)
            kernel = ctypes.WinDLL("kernel32", use_last_error=True)
            kernel.GlobalMemoryStatusEx.argtypes = [ctypes.c_void_p]
            kernel.GlobalMemoryStatusEx.restype = ctypes.c_int
            if not kernel.GlobalMemoryStatusEx(ctypes.byref(status)):
                return None
            return int(status.avail_phys)
        if sys.platform.startswith("linux"):
            for line in MEMINFO.read_text(encoding="ascii").splitlines():
                if line.startswith("MemAvailable:"):
                    return int(line.split()[1]) * 1024
    except (OSError, ValueError, IndexError):
        return None
    return None
