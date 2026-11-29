"""Bridge a blocking quote API into an asyncio watchlist. Python 3.11+."""
import asyncio
from concurrent.futures import Future, ThreadPoolExecutor
from threading import Event

PRICES = {"HAL": 4200, "TCS": 3500, "INFY": 1500}


def broker_quote(symbol: str, market_open: Event) -> int:
    # This synchronous call occupies a worker. The deadline bounds its lifetime.
    if not market_open.wait(timeout=3):
        raise TimeoutError("Replay did not open")
    try:
        return PRICES[symbol]
    except KeyError as cause:
        raise LookupError(f"No quote for {symbol}") from cause


async def read_ticket(symbol: str, receipt: Future[int]) -> tuple[str, int | str]:
    try:
        # submit() returns a concurrent.futures.Future. wrap_future() connects
        # completion in the worker thread to a future owned by this event loop.
        price = await asyncio.wrap_future(receipt)
    except LookupError as error:
        return symbol, str(error)
    return symbol, price


async def main() -> None:
    symbols = ("HAL", "MISSING", "TCS", "INFY")
    opened = Event()
    with ThreadPoolExecutor(max_workers=2, thread_name_prefix="quote") as pool:
        receipts = [pool.submit(broker_quote, s, opened) for s in symbols]
        coroutines = [read_ticket(s, f) for s, f in zip(symbols, receipts)]
        tasks = [asyncio.create_task(coro) for coro in coroutines]
        # The loop itself opens the gate. Calling receipt.result() here would
        # block this thread and stop it from delivering that signal in time.
        asyncio.get_running_loop().call_soon(opened.set)
        rows = await asyncio.gather(*tasks)
    # gather returns rows in request order, regardless of worker finish order.
    assert rows == [("HAL", 4200), ("MISSING", "No quote for MISSING"),
                    ("TCS", 3500), ("INFY", 1500)]
    for symbol, value in rows:
        print(f"{symbol}: INR {value}" if isinstance(value, int) else f"{symbol}: {value}")


if __name__ == "__main__":
    asyncio.run(main())
