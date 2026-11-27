"""Ordered watchlist results, completion-order polling and cancellation."""

from concurrent.futures import ThreadPoolExecutor, TimeoutError, as_completed
from threading import Event


def quote(symbol: str) -> tuple[str, int]:
    return symbol, {"HAL": 4200, "INFY": 1500, "TCS": 3500}[symbol]


def main() -> None:
    symbols = ("HAL", "INFY", "TCS")
    with ThreadPoolExecutor(2) as pool:
        ordered = list(pool.map(quote, symbols))
        jobs = [pool.submit(quote, symbol) for symbol in symbols]
        arrivals = [f.result() for f in as_completed(jobs, timeout=3)]
        assert sorted(arrivals) == sorted(ordered)
        print("Map order:", ordered)
        print("All completion-order results collected:", len(arrivals))

    started, release = Event(), Event()

    def slow_poll() -> str:
        started.set()
        if not release.wait(3):
            raise TimeoutError("Worker deadline")
        return "stopped at checkpoint"

    with ThreadPoolExecutor(1) as pool:
        running = pool.submit(slow_poll)
        assert started.wait(2)
        queued = pool.submit(quote, "HAL")
        try:
            running.result(timeout=0.01)
        except TimeoutError:
            assert not running.cancel() and queued.cancel()
            print("Caller timed out; pending request cancelled")
        finally:
            release.set()
        assert queued.cancelled()
        print(running.result(timeout=2))


if __name__ == "__main__":
    main()
