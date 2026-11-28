"""Separate invalid input, feed failures, deadlines and cancellation."""
import asyncio


class FeedUnavailable(Exception):
    """The replay feed has no quote for this symbol."""


def read_quote(symbol: str) -> int:
    try:
        return {"HAL": 4200}[symbol]
    except KeyError as cause:
        # Preserve the original lookup failure for debugging.
        raise FeedUnavailable(symbol) from cause


async def slow_quote(entered: asyncio.Event, closed: asyncio.Event) -> int:
    try:
        entered.set()
        await asyncio.Event().wait()  # Caller controls the deadline or cancellation.
        return 4200
    finally:
        closed.set()  # In a real feed, release the connection here.


async def main() -> None:
    for raw, symbol in (("2", "HAL"), ("two", "HAL"), ("1", "UNKNOWN")):
        try:
            quantity = int(raw)
            if quantity <= 0:
                raise ValueError("Expected positive quantity")
            price = read_quote(symbol)
        except ValueError:
            print("Rejected quantity:", raw)
        except FeedUnavailable as error:
            assert isinstance(error.__cause__, KeyError)
            print("Unavailable:", symbol)
        else:
            print(f"Paper estimate: INR {quantity * price}")

    entered, closed = asyncio.Event(), asyncio.Event()
    try:
        async with asyncio.timeout(0.02):
            await slow_quote(entered, closed)
    except TimeoutError:
        print("Quote expired; connection released")
    assert entered.is_set() and closed.is_set()

    entered, closed = asyncio.Event(), asyncio.Event()
    task = asyncio.create_task(slow_quote(entered, closed))
    await entered.wait()
    task.cancel()
    try:
        await task
    except asyncio.CancelledError:
        print("Caller confirmed cancellation")
    assert task.cancelled() and closed.is_set()


if __name__ == "__main__":
    asyncio.run(main())
