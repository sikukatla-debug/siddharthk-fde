"""Bounded offline pipeline. Prices are synthetic whole INR, quantities are shares."""

from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from queue import PriorityQueue, Queue
from threading import Event, Lock
from time import monotonic

STOP = None


@dataclass(frozen=True)
class Tick:
    sequence: int
    symbol: str
    price: int
    shares: int
    priority: int


@dataclass
class Review:
    tick: Tick
    reply: Queue[bool]


class Ledger:
    def __init__(self, cash: int) -> None:
        self.cash = cash
        self.holdings: dict[str, int] = {}
        self.reserved: dict[int, int] = {}
        self.filled: set[int] = set()
        self.lock = Lock()

    def reserve(self, tick: Tick) -> bool:
        cost = tick.price * tick.shares
        with self.lock:
            available = self.cash - sum(self.reserved.values())
            if (
                min(tick.price, tick.shares) <= 0
                or cost > min(available, 5000)
                or tick.sequence in self.reserved
                or tick.sequence in self.filled
            ):
                return False
            self.reserved[tick.sequence] = cost
            return True

    def settle(self, tick: Tick, approved: bool) -> None:
        with self.lock:
            cost = self.reserved.pop(tick.sequence)
            if approved:
                self.cash -= cost
                self.holdings[tick.symbol] = (
                    self.holdings.get(tick.symbol, 0) + tick.shares
                )
                self.filled.add(tick.sequence)


def simulate() -> tuple[Ledger, dict[int, str], list[float]]:
    ticks: Queue[Tick | None] = Queue(4)
    orders: PriorityQueue[tuple[int, int, Tick | None]] = PriorityQueue(4)
    reviews: Queue[Review | None] = Queue(2)
    ledger = Ledger(10000)
    # One writer per result collection. Read only after the worker futures finish.
    risk_rejects: dict[int, str] = {}
    dispatched: dict[int, str] = {}
    send_times: list[float] = []
    shutdown = Event()

    def produce(stream: tuple[Tick, ...]) -> None:
        for tick in stream:
            ticks.put(tick, timeout=3)

    def validate() -> None:
        while True:
            tick = ticks.get(timeout=4)
            try:
                if tick is STOP:
                    return
                if ledger.reserve(tick):
                    try:
                        orders.put((tick.priority, tick.sequence, tick), timeout=2)
                    except Exception:
                        ledger.settle(tick, False)
                        raise
                else:
                    risk_rejects[tick.sequence] = "risk rejected"
            finally:
                ticks.task_done()

    def review() -> None:
        # Deterministic operator stand-in: HAL is approved, RELIANCE is declined.
        while True:
            alert = reviews.get(timeout=4)
            try:
                if alert is STOP:
                    return
                alert.reply.put_nowait(alert.tick.symbol == "HAL")
            finally:
                reviews.task_done()

    def dispatch() -> None:
        next_send = 0.0
        while True:
            _, _, tick = orders.get(timeout=4)
            try:
                if tick is STOP:
                    return
                approved = False
                try:
                    approved_by_desk = True
                    if tick.price * tick.shares >= 2000:
                        reply: Queue[bool] = Queue(1)
                        reviews.put(Review(tick, reply), timeout=1)
                        approved_by_desk = reply.get(timeout=1)
                    if approved_by_desk:
                        # One dispatcher owns the broker clock; no ledger lock while waiting.
                        if shutdown.wait(max(0.0, next_send - monotonic())):
                            raise RuntimeError("Dispatcher interrupted")
                        sent = monotonic()
                        send_times.append(sent)
                        next_send = sent + 0.025
                        approved = True  # Local paper broker has acknowledged the fill.
                    dispatched[tick.sequence] = (
                        "filled" if approved else "desk declined"
                    )
                finally:
                    ledger.settle(tick, approved)
            finally:
                orders.task_done()

    streams = (
        (Tick(1, "HAL", 4200, 1, 1), Tick(3, "TCS", 3500, 2, 1)),
        (Tick(2, "INFY", 1500, 1, 2), Tick(4, "RELIANCE", 2500, 1, 0)),
    )
    with ThreadPoolExecutor(5, thread_name_prefix="paper") as pool:
        risk, broker, desk = [pool.submit(fn) for fn in (validate, dispatch, review)]
        try:
            producers = [pool.submit(produce, stream) for stream in streams]
            for job in producers:
                job.result(timeout=4)
            ticks.put(STOP, timeout=2)
            risk.result(timeout=5)
            orders.put((99, 99, STOP), timeout=2)
            broker.result(timeout=5)
            reviews.put(STOP, timeout=2)
            desk.result(timeout=5)
            for work in (ticks, orders, reviews):
                work.join()
        finally:
            shutdown.set()
    return ledger, risk_rejects | dispatched, send_times


def main() -> None:
    ledger, outcomes, sent = simulate()
    for sequence, outcome in sorted(outcomes.items()):
        print(f"Ticket {sequence}: {outcome}")
    print(f"Cash INR {ledger.cash}; holdings {sorted(ledger.holdings.items())}")
    assert outcomes == {
        1: "filled",
        2: "filled",
        3: "risk rejected",
        4: "desk declined",
    }
    assert ledger.cash == 4300 and ledger.holdings == {"HAL": 1, "INFY": 1}
    assert not ledger.reserved and ledger.filled == {1, 2}
    assert len(sent) == 2 and sent[1] - sent[0] >= 0.024


if __name__ == "__main__":
    main()
