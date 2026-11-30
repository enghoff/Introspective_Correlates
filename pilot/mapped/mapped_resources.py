"""Distinct bounded engineering guard, with original shared guard unchanged."""

import threading
import time

from resources import ResourceGuard,limit_threads


class MappedGuard(ResourceGuard):
    def check(self):
        free,rss,private = self.measure()
        self.minimum_free = free if self.minimum_free is None else min(free,self.minimum_free)
        self.maximum_rss = max(rss,self.maximum_rss)
        self.maximum_private = max(private,self.maximum_private)
        if free < 4*1024**3 or max(rss,private) >= int(2.5*1024**3) or time.monotonic()-self.started >= 120:
            raise RuntimeError(f"Mapped engineering resource limit reached: {self.read()}")


def start_guard():
    guard = MappedGuard()
    guard.check()
    threading.Thread(target=guard.watch,daemon=True).start()
    return guard
