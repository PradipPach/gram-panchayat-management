import math
import threading
import time
from collections import OrderedDict, deque


class ApiRateLimiter:
    def __init__(self, max_buckets: int = 10000):
        self._requests: OrderedDict[tuple[str, str], deque[float]] = OrderedDict()
        self._lock = threading.Lock()
        self._max_buckets = max_buckets

    def retry_after(self, client_ip: str, bucket: str, limit: int, window: int) -> int | None:
        now = time.monotonic()
        key = (client_ip, bucket)
        with self._lock:
            requests = self._requests.setdefault(key, deque())
            cutoff = now - window
            while requests and requests[0] <= cutoff:
                requests.popleft()

            if len(requests) >= limit:
                self._requests.move_to_end(key)
                return max(1, math.ceil(window - (now - requests[0])))

            requests.append(now)
            self._requests.move_to_end(key)
            while len(self._requests) > self._max_buckets:
                self._requests.popitem(last=False)
        return None


api_rate_limiter = ApiRateLimiter()
