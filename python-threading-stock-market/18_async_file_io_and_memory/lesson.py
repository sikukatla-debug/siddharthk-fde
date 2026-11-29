"""Read a tick CSV off the event loop and measure the price of retaining rows."""
import asyncio
import csv
import gc
import tracemalloc
from collections.abc import Iterator
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from itertools import islice
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TextIO

ROWS = 24000
BATCH = 256


def make_ticks(path: Path) -> None:
    with path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(("symbol", "price", "shares"))
        for number in range(ROWS):
            writer.writerow(("HAL" if number % 2 == 0 else "TCS",
                             4200 if number % 2 == 0 else 3500, 1))


@contextmanager
def tick_lines(path: Path) -> Iterator[TextIO]:
    with path.open(encoding="utf-8", newline="") as file:
        if next(file, "").strip() != "symbol,price,shares":
            raise ValueError("Unexpected tick file header")
        yield file


def total(path: Path, retain_all: bool) -> tuple[int, int]:
    count = value = 0
    with tick_lines(path) as file:
        rows = csv.reader(file)
        # One worker owns the handle, the reader and every read until close.
        # Only the two-number summary crosses back to the event loop.
        while True:
            batch = list(rows) if retain_all else list(islice(rows, BATCH))
            if not batch:
                break
            for _, price, shares in batch:
                count += 1
                value += int(price) * int(shares)
            del batch  # Release this list before reading the next batch.
    return count, value


async def main() -> None:
    loop = asyncio.get_running_loop()
    with TemporaryDirectory() as folder, ThreadPoolExecutor(1) as pool:
        path = Path(folder) / "ticks.csv"
        await asyncio.to_thread(make_ticks, path)
        summaries = []
        for retain_all in (True, False):
            gc.collect()  # Separate demonstration measurements.
            tracemalloc.start()
            try:
                summary = await loop.run_in_executor(pool, total, path, retain_all)
                _, peak = tracemalloc.get_traced_memory()
            finally:
                tracemalloc.stop()
            summaries.append(summary)
            mode = "All rows" if retain_all else f"Batches of {BATCH}"
            print(f"{mode}: {summary[0]} ticks, traced peak {peak / 1024:.0f} KiB")
        assert summaries[0] == summaries[1] == (ROWS, 92400000)
        print(f"Same traded value: INR {summaries[1][1]:,}")


if __name__ == "__main__":
    asyncio.run(main())
