"""Wall-clock and memory guard for the rented single-GPU Linux pod (capability screen v1-olmo).

On a dedicated pod nothing is shared, so the guard bounds paid time and records resources:
- a measured threshold breach (3,600 s of child runtime, host MemAvailable below 2 GiB, or GPU free memory below
  1 GiB) is a ResourceLimit: its reason and measurements are written to resource-stop.json and the child exits 75,
  the only code that permits the resource-only retry;
- a failure to measure is a guard fault: written to guard-fault.json, exit 70, no retry.
The synchronous check (after every call) and the background watcher classify identically.
"""

import json
import os
from pathlib import Path
import threading
import time

GIB = 1024 ** 3
MAX_SECONDS = 3600
MIN_HOST_AVAILABLE = 2 * GIB
MIN_GPU_FREE = 1 * GIB
RESOURCE_EXIT = 75
GUARD_FAULT_EXIT = 70
THREADS = "4"


class ResourceLimit(RuntimeError):
    def __init__(self, reason, measurements):
        super().__init__(f"{reason}: {measurements}")
        self.reason, self.measurements = reason, measurements


class GuardFault(RuntimeError):
    pass


def limit_threads():
    for variable in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
        os.environ[variable] = THREADS
    os.environ["CUBLAS_WORKSPACE_CONFIG"] = ":4096:8"
    os.environ["TOKENIZERS_PARALLELISM"] = "false"
    os.environ["HF_HUB_OFFLINE"] = "1"
    os.environ["HF_HUB_DISABLE_IMPLICIT_TOKEN"] = "1"


def linux_measure():
    import torch
    values = {}
    with open("/proc/meminfo", encoding="ascii") as stream:
        for line in stream:
            if line.startswith("MemAvailable:"):
                values["host_available"] = int(line.split()[1]) * 1024
    with open("/proc/self/status", encoding="ascii") as stream:
        for line in stream:
            if line.startswith("VmHWM:"):
                values["process_peak_rss"] = int(line.split()[1]) * 1024
    values["gpu_free"] = int(torch.cuda.mem_get_info()[0])
    values["gpu_max_allocated"] = int(torch.cuda.max_memory_allocated())
    if set(values) != {"host_available", "process_peak_rss", "gpu_free", "gpu_max_allocated"}:
        raise GuardFault(f"incomplete measurement {sorted(values)}")
    return values


class PodGuard:
    def __init__(self, measure=None, clock=time.monotonic):
        if measure is None:
            if not os.path.exists("/proc/meminfo"):
                raise GuardFault("this guard requires a Linux pod")
            import torch
            if not torch.cuda.is_available():
                raise GuardFault("this guard requires CUDA")
            measure = linux_measure
        self._measure, self.clock = measure, clock
        self.started = clock()
        self.record_dir = None
        self.extrema = {"minimum_host_available_bytes": None, "maximum_process_rss_bytes": 0,
                        "minimum_gpu_free_bytes": None, "maximum_gpu_allocated_bytes": 0}
        self.lock = threading.Lock()

    def measure(self):
        try:
            values = self._measure()
        except GuardFault:
            raise
        except Exception as error:  # any failure to read a measurement is a guard fault, not a resource stop
            raise GuardFault(f"measurement failed: {type(error).__name__}: {error}") from error
        return values

    def check(self):
        values = self.measure()
        with self.lock:
            e = self.extrema
            e["minimum_host_available_bytes"] = (values["host_available"] if e["minimum_host_available_bytes"] is None
                                                 else min(values["host_available"], e["minimum_host_available_bytes"]))
            e["maximum_process_rss_bytes"] = max(values["process_peak_rss"], e["maximum_process_rss_bytes"])
            e["minimum_gpu_free_bytes"] = (values["gpu_free"] if e["minimum_gpu_free_bytes"] is None
                                           else min(values["gpu_free"], e["minimum_gpu_free_bytes"]))
            e["maximum_gpu_allocated_bytes"] = max(values["gpu_max_allocated"], e["maximum_gpu_allocated_bytes"])
        elapsed = self.clock() - self.started
        measurements = dict(values, elapsed_seconds=elapsed)
        if elapsed >= MAX_SECONDS:
            raise ResourceLimit("runtime_cap", measurements)
        if values["host_available"] < MIN_HOST_AVAILABLE:
            raise ResourceLimit("host_memory_floor", measurements)
        if values["gpu_free"] < MIN_GPU_FREE:
            raise ResourceLimit("gpu_memory_floor", measurements)

    def read(self):
        with self.lock:
            return dict(self.extrema)

    def stop_record(self, error):
        """Write the cause before exiting; returns the exit code for this cause."""
        if isinstance(error, ResourceLimit):
            name, code = "resource-stop.json", RESOURCE_EXIT
            body = {"reason": error.reason, "measurements": error.measurements, "extrema": self.read()}
        else:
            name, code = "guard-fault.json", GUARD_FAULT_EXIT
            body = {"error": f"{type(error).__name__}: {error}", "extrema": self.read()}
        if self.record_dir is not None:
            path = Path(self.record_dir) / name
            if not path.exists():
                path.write_text(json.dumps(body, indent=1, default=str) + "\n", encoding="utf-8")
        return code

    def watch(self, exit=os._exit, interval=1.0, sleep=time.sleep):
        while True:
            sleep(interval)
            try:
                self.check()
            except (ResourceLimit, GuardFault) as error:
                exit(self.stop_record(error))
                return


def start_guard():
    guard = PodGuard()
    guard.check()
    threading.Thread(target=guard.watch, daemon=True).start()
    return guard
