"""Separate simultaneous connections from requests per second."""

from concurrent.futures import ThreadPoolExecutor
from threading import BoundedSemaphore, Lock, Semaphore
from time import monotonic, sleep


class TokenBucket:
    def __init__(self, rate: float, capacity: int) -> None:
        if rate <= 0 or capacity < 1:
            raise ValueError("Positive rate and capacity required")
        self.rate = rate
        self.capacity = capacity
        self.tokens = float(capacity)
        self.updated = monotonic()
        self.lock = Lock()

    def take(self, timeout: float = 2) -> float:
        deadline = monotonic() + timeout
        while True:
            with self.lock:
                now = monotonic()
                self.tokens = min(
                    self.capacity, self.tokens + (now - self.updated) * self.rate
                )
                self.updated = now
                if self.tokens >= 1:
                    self.tokens -= 1
                    return now
                delay = (1 - self.tokens) / self.rate
            if now + delay > deadline or now >= deadline:
                raise TimeoutError("Rate-limit deadline")
            sleep(delay)  # Other workers can check the bucket during our wait.


def main() -> None:
    slots = BoundedSemaphore(2)
    bucket = TokenBucket(rate=20, capacity=1)
    lock = Lock()
    active = peak = 0

    def poll(symbol: str) -> tuple[str, float]:
        nonlocal active, peak
        with slots:
            start = bucket.take()
            with lock:
                active += 1
                peak = max(peak, active)
            try:
                sleep(0.07)  # Local stand-in for network latency.
            finally:
                with lock:
                    active -= 1
        return symbol, start

    with ThreadPoolExecutor(4) as pool:
        samples = list(pool.map(poll, ("HAL", "TCS", "INFY", "RELIANCE")))
    times = sorted(t for _, t in samples)
    assert 1 <= peak <= 2 and times[-1] - times[0] >= 0.149
    ordinary = Semaphore(1)
    ordinary.release()  # Allowed, even though nobody acquired a permit.
    try:
        slots.release()
    except ValueError:
        print("Bounded semaphore caught an extra release")
    else:
        raise AssertionError("Expected over-release detection")
    print(f"4 replies; peak active={peak}; configured rate=20/s, burst=1")


if __name__ == "__main__":
    main()
