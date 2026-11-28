"""Two async consumers compete for one affordable paper order."""
import asyncio
from concurrent.futures import ThreadPoolExecutor
from threading import Lock


class CashLedger:
    def __init__(self, cash: int) -> None:
        self.cash = cash
        self.lock = Lock()

    def try_buy(self, price: int) -> bool:
        if price <= 0:
            raise ValueError("Expected a positive price")
        # This method runs on worker threads: check and debit inside one lock.
        with self.lock:
            if self.cash < price:
                return False
            self.cash -= price
            return True


async def main() -> None:
    queue: asyncio.Queue[int | None] = asyncio.Queue(maxsize=1)
    ledger = CashLedger(5000)
    loop = asyncio.get_running_loop()

    async def produce() -> None:
        for price in (4200, 4200):
            await queue.put(price)  # Full queue makes the producer yield.
        for _ in range(2):
            await queue.put(None)  # One end-of-stream marker per consumer.

    async def consume(pool: ThreadPoolExecutor) -> int:
        fills = 0
        while True:
            price = await queue.get()
            try:
                if price is None:
                    return fills
                fills += await loop.run_in_executor(pool, ledger.try_buy, price)
            finally:
                queue.task_done()  # Includes declines and stop markers.

    with ThreadPoolExecutor(2) as pool:
        async with asyncio.TaskGroup() as group:
            workers = [group.create_task(consume(pool)) for _ in range(2)]
            group.create_task(produce())
        await queue.join()
    filled = sum(worker.result() for worker in workers)
    assert (filled, ledger.cash) == (1, 800)
    print(f"HAL tickets=2, filled={filled}, remaining cash=INR {ledger.cash}")


if __name__ == "__main__":
    asyncio.run(main())
