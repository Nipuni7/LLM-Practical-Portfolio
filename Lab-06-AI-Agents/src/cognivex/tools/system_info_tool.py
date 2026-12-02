
"""System Information Tool for Cognivex AI.

PUSL3205 - Lab 06 - Part A
Retrieves Windows OS, processor, and physical memory details.
"""

import ctypes
import os
import platform
import subprocess
import sys

from langchain_core.tools import tool


class MEMORYSTATUSEX(ctypes.Structure):
    """Windows memory status structure."""

    _fields_ = [
        ("dwLength", ctypes.c_ulong),
        ("dwMemoryLoad", ctypes.c_ulong),
        ("ullTotalPhys", ctypes.c_ulonglong),
        ("ullAvailPhys", ctypes.c_ulonglong),
        ("ullTotalPageFile", ctypes.c_ulonglong),
        ("ullAvailPageFile", ctypes.c_ulonglong),
        ("ullTotalVirtual", ctypes.c_ulonglong),
        ("ullAvailVirtual", ctypes.c_ulonglong),
        ("ullAvailExtendedVirtual", ctypes.c_ulonglong),
    ]


def get_total_memory_gib() -> float:
    """Retrieve total physical RAM using the Windows API."""

    memory_status = MEMORYSTATUSEX()
    memory_status.dwLength = ctypes.sizeof(MEMORYSTATUSEX)

    success = ctypes.windll.kernel32.GlobalMemoryStatusEx(
        ctypes.byref(memory_status)
    )

    if not success:
        raise OSError("Unable to retrieve physical memory.")

    return round(
        memory_status.ullTotalPhys / (1024 ** 3),
        2,
    )


def get_windows_name() -> str:
    """Identify Windows 10 or 11 using the OS build number."""

    if platform.system() != "Windows":
        return platform.system()

    version = sys.getwindowsversion()

    # Windows 11 starts at build 22000.
    if version.major == 10 and version.build >= 22000:
        return "Windows 11"

    if version.major == 10:
        return "Windows 10"

    return f"Windows {platform.release()}"


@tool
def get_system_information() -> str:
    """Get accurate Windows OS, processor, CPU core, and RAM details."""

    if sys.platform != "win32":
        return "System information tool currently supports Windows."

    try:
        os_name = get_windows_name()
        os_version = platform.version()
        architecture = platform.machine()

        processor = platform.processor()

        try:
            completed = subprocess.run(
                [
                    "powershell.exe",
                    "-NoProfile",
                    "-NonInteractive",
                    "-Command",
                    "(Get-CimInstance Win32_Processor).Name",
                ],
                capture_output=True,
                text=True,
                timeout=15,
                check=True,
            )

            processor_names = [
                name.strip()
                for name in completed.stdout.splitlines()
                if name.strip()
            ]

            if processor_names:
                processor = "; ".join(processor_names)

        except (OSError, subprocess.SubprocessError):
            pass

        if not processor:
            processor = "Processor information unavailable"

        logical_cores = os.cpu_count()
        total_memory = get_total_memory_gib()

        return (
            "SYSTEM INFORMATION\n"
            "------------------\n"
            f"Operating System: {os_name}\n"
            f"OS Version: {os_version}\n"
            f"Architecture: {architecture}\n"
            f"Processor: {processor}\n"
            f"Logical CPU Cores: {logical_cores}\n"
            f"OS-visible Physical RAM: {total_memory} GiB"
        )

    except (OSError, AttributeError) as exc:
        return f"Unable to retrieve system information: {exc}"


if __name__ == "__main__":
    print(get_system_information.invoke({}))

