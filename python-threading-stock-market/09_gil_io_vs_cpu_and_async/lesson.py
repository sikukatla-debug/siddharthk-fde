"""Compare equal workloads; verify every checksum before comparing elapsed time."""

import asyncio
import multiprocessing as mp
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from time import perf_counter, sleep
from typing import Callable

JOBS = tuple(range(8))


def io_job(seed: int) -> int:
    sleep(0.025)
    return seed


def indicator(seed: int) -> int:
    # Pure Python arithmetic approximates the CPU shape of a backtest loop.
    total = 0
    for day in range(90000):
        total = (total + (seed + day) ** 2) % 1000003
    return total


async def async_run(cpu: bool) -> list[int]:
    slots = asyncio.Semaphore(4)

    async def job(seed: int) -> int:
        async with slots:
            if cpu:
                return indicator(seed)  # No await inside: blocks this event loop.
            await asyncio.sleep(0.025)
            return seed

    return list(await asyncio.gather(*(job(seed) for seed in JOBS)))


def benchmark(cpu: bool) -> None:
    work = indicator if cpu else io_job
    expected = [work(i) for i in JOBS]

    def timed(label: str, run: Callable[[], list[int]]) -> None:
        start = perf_counter()
        result = run()
        elapsed = perf_counter() - start
        assert result == expected
        print(f"{label:10} {elapsed:.3f}s  checksum={sum(result)}")

    def threads() -> list[int]:
        with ThreadPoolExecutor(4) as pool:
            return list(pool.map(work, JOBS))

    def processes() -> list[int]:
        with ProcessPoolExecutor(4, mp_context=mp.get_context("spawn")) as pool:
            return list(pool.map(work, JOBS))

    print("CPU loop" if cpu else "I/O wait")
    timed("serial", lambda: [work(i) for i in JOBS])
    timed("threads", threads)
    timed("processes", processes)
    timed("asyncio", lambda: asyncio.run(async_run(cpu)))


if __name__ == "__main__":
    benchmark(False)
    benchmark(True)
