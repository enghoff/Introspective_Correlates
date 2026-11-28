"""Keep the short Windows CPU run within MEDIA's shared resource limits."""

import ctypes
from ctypes import wintypes
import os
import sys
import threading
import time

GIB = 1024 ** 3
MIN_FREE = 4 * GIB
MAX_PROCESS = 6 * GIB
MAX_SECONDS = 14 * 60


def limit_threads():
    for variable in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
        os.environ[variable] = "4"
    os.environ["CUBLAS_WORKSPACE_CONFIG"] = ":4096:8"
    os.environ["TOKENIZERS_PARALLELISM"] = "false"
    os.environ["HF_HUB_OFFLINE"] = "1"
    os.environ["HF_HUB_DISABLE_IMPLICIT_TOKEN"] = "1"


class MemoryStatus(ctypes.Structure):
    _fields_ = [
        ("length", wintypes.DWORD), ("memory_load", wintypes.DWORD),
        ("total_physical", ctypes.c_ulonglong), ("available_physical", ctypes.c_ulonglong),
        ("total_page_file", ctypes.c_ulonglong), ("available_page_file", ctypes.c_ulonglong),
        ("total_virtual", ctypes.c_ulonglong), ("available_virtual", ctypes.c_ulonglong),
        ("available_extended_virtual", ctypes.c_ulonglong),
    ]


class ProcessMemory(ctypes.Structure):
    _fields_ = [("size", wintypes.DWORD), ("page_faults", wintypes.DWORD)] + [
        (field, ctypes.c_size_t) for field in (
            "peak_working_set", "working_set", "peak_paged_pool", "paged_pool",
            "peak_nonpaged_pool", "nonpaged_pool", "pagefile", "peak_pagefile", "private_usage",
        )
    ]


class ResourceGuard:
    def __init__(self):
        if os.name != "nt":
            raise RuntimeError("This runner's shared-memory guard requires native Windows")
        self.started = time.monotonic()
        self.minimum_free = None
        self.maximum_rss = 0
        self.maximum_private = 0

        kernel = ctypes.WinDLL("kernel32", use_last_error=True)
        psapi = ctypes.WinDLL("psapi", use_last_error=True)
        kernel.GetCurrentProcess.restype = wintypes.HANDLE
        self.process = kernel.GetCurrentProcess()

        self.system_memory = kernel.GlobalMemoryStatusEx
        self.system_memory.argtypes = [ctypes.POINTER(MemoryStatus)]
        self.system_memory.restype = wintypes.BOOL
        self.process_memory = psapi.GetProcessMemoryInfo
        self.process_memory.argtypes = [wintypes.HANDLE, ctypes.POINTER(ProcessMemory), wintypes.DWORD]
        self.process_memory.restype = wintypes.BOOL

    def measure(self):
        status = MemoryStatus(length=ctypes.sizeof(MemoryStatus))
        mem = ProcessMemory(size=ctypes.sizeof(ProcessMemory))
        if not self.system_memory(ctypes.byref(status)):
            raise ctypes.WinError(ctypes.get_last_error())
        if not self.process_memory(self.process, ctypes.byref(mem), mem.size):
            raise ctypes.WinError(ctypes.get_last_error())
        return status.available_physical, mem.peak_working_set, mem.private_usage

    def check(self):
        free, rss, private = self.measure()
        self.minimum_free = free if self.minimum_free is None else min(free, self.minimum_free)
        self.maximum_rss = max(rss, self.maximum_rss)
        self.maximum_private = max(private, self.maximum_private)
        if free < MIN_FREE or max(rss, private) >= MAX_PROCESS or time.monotonic() - self.started >= MAX_SECONDS:
            raise RuntimeError(f"Shared resource limit reached: {self.read()}")

    def watch(self):
        while True:
            try:
                self.check()
            except (RuntimeError, OSError) as error:
                print(error, file=sys.stderr, flush=True)
                os._exit(75)
            time.sleep(0.2)

    def read(self):
        return {
            "minimum_windows_free_bytes": self.minimum_free,
            "maximum_working_set_bytes": self.maximum_rss,
            "maximum_private_bytes": self.maximum_private,
        }


def start_guard():
    guard = ResourceGuard()
    guard.check()
    threading.Thread(target=guard.watch, daemon=True).start()
    return guard
