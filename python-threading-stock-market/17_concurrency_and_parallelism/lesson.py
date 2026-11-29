"""Compare overlapping feed waits with independent CPU work on price windows."""
import asyncio
import multiprocessing as mp
from concurrent.futures import ProcessPoolExecutor
from time import perf_counter

WINDOWS = {"HAL": (4200, 4202, 4201), "TCS": (3500, 3499, 3502)}


async def fetch_window(symbol: str) -> tuple[int, ...]:
    await asyncio.sleep(0.03)  # Simulated round trip; the loop can serve another feed.
    return WINDOWS[symbol]


def score(prices: tuple[int, ...]) -> int:
    # Repeat a small pure-Python calculation to make dispatch overhead observable.
    # This checksum is a teaching workload, not a trading signal.
    total = 0
    for _ in range(40000):
        for left, right in zip(prices, prices[1:]):
            total += (right - left) ** 2
    return total


async def main() -> None:
    start = perf_counter()
    serial = [await fetch_window(s) for s in WINDOWS]
    serial_time = perf_counter() - start

    start = perf_counter()
    tasks = [asyncio.create_task(fetch_window(s)) for s in WINDOWS]
    concurrent = await asyncio.gather(*tasks)
    print(f"Feed waits: serial {serial_time:.3f}s, overlapping {perf_counter() - start:.3f}s")
    assert serial == concurrent

    start = perf_counter()
    baseline = [score(window) for window in serial]
    cpu_time = perf_counter() - start

    start = perf_counter()
    loop = asyncio.get_running_loop()
    with ProcessPoolExecutor(2, mp_context=mp.get_context("spawn")) as pool:
        # Each top-level worker can execute in its own interpreter on a separate core.
        jobs = [loop.run_in_executor(pool, score, window) for window in concurrent]
        scores = await asyncio.gather(*jobs)
    print(f"CPU: serial {cpu_time:.3f}s, process pool {perf_counter() - start:.3f}s")
    assert baseline == scores == [200000, 400000]
    print("Matching scores:", dict(zip(WINDOWS, scores)))


if __name__ == "__main__":
    # Spawned workers import the module. Only the parent starts the replay.
    asyncio.run(main())
