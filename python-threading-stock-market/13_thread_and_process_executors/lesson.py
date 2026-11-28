"""Keep an event loop responsive while using two kinds of worker pool."""
import asyncio
import multiprocessing as mp
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from time import sleep


def blocking_quote(symbol: str) -> int:
    sleep(0.01)  # Represents a synchronous broker SDK call.
    return {"HAL": 4200, "INFY": 1500}[symbol]


def squared_tick_moves(prices: tuple[int, ...]) -> int:
    # A small deterministic stand-in for a larger CPU-heavy backtest.
    return sum((b - a) ** 2 for a, b in zip(prices, prices[1:]))


async def main() -> None:
    loop = asyncio.get_running_loop()
    with ThreadPoolExecutor(max_workers=2) as threads:
        requests = [loop.run_in_executor(threads, blocking_quote, s) for s in ("HAL", "INFY")]
        prices = await asyncio.gather(*requests)
    with ProcessPoolExecutor(max_workers=2, mp_context=mp.get_context("spawn")) as processes:
        # Module-level functions and simple tuples can be serialized to child processes.
        windows = [(4200, 4202, 4201), (1500, 1503, 1503)]
        jobs = [loop.run_in_executor(processes, squared_tick_moves, w) for w in windows]
        scores = await asyncio.gather(*jobs)
    assert prices == [4200, 1500] and scores == [5, 9]
    print(f"Thread pool quotes: {prices}")
    print(f"Process pool squared tick moves: {scores}")


if __name__ == "__main__":
    asyncio.run(main())
