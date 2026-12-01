"""Wall-clock and memory guard for the rented single-GPU Linux pod (capability screen v1-olmo).

On a dedicated pod nothing is shared, so the guard's job is to bound paid time and record resources:
- stop at 3,600 s of child runtime (the v1 cap);
- stop if host MemAvailable falls below 2 GiB or the GPU has under 1 GiB free.
It reads Linux /proc and CUDA memory only; it refuses to start elsewhere.
"""

import os
import threading
import time

GIB = 1024 ** 3
MAX_SECONDS = 3600
MIN_HOST_AVAILABLE = 2 * GIB
MIN_GPU_FREE = 1 * GIB


def limit_threads():
    os.environ["CUBLAS_WORKSPACE_CONFIG"] = ":4096:8"
    os.environ["TOKENIZERS_PARALLELISM"] = "false"
    os.environ["HF_HUB_OFFLINE"] = "1"
    os.environ["HF_HUB_DISABLE_IMPLICIT_TOKEN"] = "1"


def _meminfo_available():
    with open("/proc/meminfo", encoding="ascii") as stream:
        for line in stream:
            if line.startswith("MemAvailable:"):
                return int(line.split()[1]) * 1024
    raise RuntimeError("MemAvailable missing from /proc/meminfo")


def _process_peak_rss():
    with open("/proc/self/status", encoding="ascii") as stream:
        for line in stream:
            if line.startswith("VmHWM:"):
                return int(line.split()[1]) * 1024
    raise RuntimeError("VmHWM missing from /proc/self/status")


class PodGuard:
    def __init__(self):
        if not os.path.exists("/proc/meminfo"):
            raise RuntimeError("This guard requires a Linux pod")
        import torch
        if not torch.cuda.is_available():
            raise RuntimeError("This guard requires CUDA")
        self.torch = torch
        self.started = time.monotonic()
        self.minimum_host_available = None
        self.maximum_process_rss = 0
        self.minimum_gpu_free = None
        self.error = None

    def measure(self):
        free_gpu, _total = self.torch.cuda.mem_get_info()
        return _meminfo_available(), _process_peak_rss(), free_gpu

    def check(self):
        if self.error is not None:
            raise RuntimeError(self.error)
        host, rss, gpu = self.measure()
        self.minimum_host_available = host if self.minimum_host_available is None else min(host, self.minimum_host_available)
        self.maximum_process_rss = max(rss, self.maximum_process_rss)
        self.minimum_gpu_free = gpu if self.minimum_gpu_free is None else min(gpu, self.minimum_gpu_free)
        if host < MIN_HOST_AVAILABLE or gpu < MIN_GPU_FREE or time.monotonic() - self.started >= MAX_SECONDS:
            raise RuntimeError(f"Pod resource limit reached: {self.read()}")

    def watch(self):
        while True:
            time.sleep(1)
            try:
                self.check()
            except RuntimeError as error:
                self.error = str(error)
                os._exit(75)

    def read(self):
        return {"minimum_host_available_bytes": self.minimum_host_available,
                "maximum_process_rss_bytes": self.maximum_process_rss,
                "minimum_gpu_free_bytes": self.minimum_gpu_free,
                "maximum_gpu_allocated_bytes": int(self.torch.cuda.max_memory_allocated())}


def start_guard():
    guard = PodGuard()
    guard.check()
    threading.Thread(target=guard.watch, daemon=True).start()
    return guard
