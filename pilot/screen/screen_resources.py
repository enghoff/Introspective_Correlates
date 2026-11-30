"""Study-scoped 3,600-second guard for capability screen v1, preserving earlier studies' guards."""

import threading
import time

from resources import ResourceGuard, limit_threads  # noqa: F401  (limit_threads re-exported)

MAX_SECONDS = 3600
MIN_FREE = 4 * 1024 ** 3
MAX_PROCESS = 6 * 1024 ** 3


class ScreenGuard(ResourceGuard):
    def check(self):
        free, rss, private = self.measure()
        self.minimum_free = free if self.minimum_free is None else min(free, self.minimum_free)
        self.maximum_rss = max(rss, self.maximum_rss)
        self.maximum_private = max(private, self.maximum_private)
        if free < MIN_FREE or max(rss, private) >= MAX_PROCESS or time.monotonic() - self.started >= MAX_SECONDS:
            raise RuntimeError(f"Capability screen resource limit reached: {self.read()}")


def start_guard():
    guard = ScreenGuard()
    guard.check()
    threading.Thread(target=guard.watch, daemon=True).start()
    return guard
