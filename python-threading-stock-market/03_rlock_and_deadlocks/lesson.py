"""Observe a circular wait with a deadline, then order locks consistently."""

from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
from threading import Barrier, Lock, RLock


@dataclass
class Account:
    number: int
    cash: int = 100
    lock: RLock = field(default_factory=RLock)

    def debit(self, amount: int) -> None:
        with self.lock:
            if amount <= 0 or self.cash < amount:
                raise ValueError("Invalid transfer")
            self.cash -= amount


def circular_wait() -> list[bool]:
    a, b = Lock(), Lock()
    holding = Barrier(2, timeout=3)
    finished_attempt = Barrier(2, timeout=3)

    def attempt(first: Lock, second: Lock) -> bool:
        with first:
            holding.wait()
            acquired = second.acquire(timeout=0.08)
            if acquired:
                second.release()
            # Both attempts finish before either worker releases its first lock.
            finished_attempt.wait()
            return acquired

    with ThreadPoolExecutor(2) as pool:
        jobs = [pool.submit(attempt, a, b), pool.submit(attempt, b, a)]
        return [job.result(timeout=4) for job in jobs]


def transfer(source: Account, target: Account, amount: int) -> None:
    if source.number == target.number:
        raise ValueError("Expected distinct accounts")
    first, second = sorted((source, target), key=lambda item: item.number)
    with first.lock, second.lock:
        source.debit(amount)  # Re-enters the source lock from the same thread.
        target.cash += amount


def main() -> None:
    assert circular_wait() == [False, False]
    print("Opposite lock order: two timed-out attempts; no transfer")
    a, b = Account(1), Account(2)
    with ThreadPoolExecutor(2) as pool:
        jobs = [pool.submit(transfer, a, b, 30), pool.submit(transfer, b, a, 20)]
        for job in jobs:
            job.result(timeout=3)
    assert (a.cash, b.cash) == (90, 110)
    print(f"Ordered transfer: Desk A={a.cash}, Desk B={b.cash}")


if __name__ == "__main__":
    main()
