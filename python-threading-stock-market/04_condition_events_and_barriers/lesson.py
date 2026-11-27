"""Coordinate two warm feeds and a paper alert desk."""

from concurrent.futures import ThreadPoolExecutor
from threading import Barrier, Condition, Event


def main() -> None:
    warm = Barrier(3, timeout=3)
    opened, killed = Event(), Event()
    changed = Condition()
    quotes: dict[str, int] = {}

    def feed(symbol: str, price: int) -> None:
        warm.wait()
        if not opened.wait(3):
            raise TimeoutError("Session did not open")
        with changed:
            quotes[symbol] = price
            changed.notify_all()

    def alert() -> bool:
        with changed:
            ready = changed.wait_for(
                lambda: quotes.get("HAL", 0) >= 4200 or killed.is_set(), timeout=4
            )
            return ready and not killed.is_set()

    with ThreadPoolExecutor(3) as pool:
        listener = pool.submit(alert)
        producers = [pool.submit(feed, "HAL", 4210), pool.submit(feed, "TCS", 3500)]
        warm.wait()  # Main is the third participant.
        opened.set()
        assert listener.result(timeout=5)
        for job in producers:
            job.result(timeout=4)
        with changed:
            killed.set()
            changed.notify_all()
        assert not alert()
    print("Two feeds warm; HAL crossed 4200; kill switch suppresses further alerts")


if __name__ == "__main__":
    main()
