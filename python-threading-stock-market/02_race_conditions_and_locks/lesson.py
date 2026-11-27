"""Force two desks to spend the same cash, then protect the transaction."""

from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
from threading import Barrier, Lock


@dataclass
class Ledger:
    cash: int = 5000
    shares: int = 0
    lock: Lock = field(default_factory=Lock)


def run(locked: bool) -> tuple[int, int, int]:
    ledger = Ledger()
    meet = Barrier(2, timeout=3)

    def buy() -> bool:
        if locked:
            meet.wait()
            with ledger.lock:
                if ledger.cash < 4200:
                    return False
                ledger.cash -= 4200
                ledger.shares += 1
                return True
        cash, shares = ledger.cash, ledger.shares
        meet.wait()  # Both desks now hold the same obsolete snapshot.
        if cash >= 4200:
            ledger.cash, ledger.shares = cash - 4200, shares + 1
            return True
        return False

    with ThreadPoolExecutor(2) as pool:
        futures = [pool.submit(buy) for _ in range(2)]
        accepted = sum(f.result(timeout=4) for f in futures)
    return accepted, ledger.cash, ledger.shares


def main() -> None:
    for locked in (False, True):
        accepted, cash, shares = run(locked)
        print(f"Lock={locked}: accepted={accepted}, cash={cash}, shares={shares}")
        assert (accepted, cash, shares) == (1 if locked else 2, 800, 1)


if __name__ == "__main__":
    main()
