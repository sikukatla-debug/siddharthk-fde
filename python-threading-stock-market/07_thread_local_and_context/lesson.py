"""Scope a correlation label to one desk request, even when workers are reused."""

from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from threading import Barrier, local
from typing import Iterator

context = local()


@contextmanager
def request(label: str) -> Iterator[None]:
    previous = getattr(context, "label", None)
    context.label = label
    try:
        yield
    finally:
        if previous is None:
            del context.label
        else:
            context.label = previous


def trace(symbol: str, meet: Barrier) -> str:
    with request(f"replay-{symbol}"):
        meet.wait()
        with request("nested-risk"):
            assert context.label == "nested-risk"
        value = context.label
    assert not hasattr(context, "label")
    return value


def main() -> None:
    meet = Barrier(2, timeout=3)
    with ThreadPoolExecutor(2) as pool:
        jobs = [pool.submit(trace, symbol, meet) for symbol in ("HAL", "INFY")]
        labels = [job.result(timeout=4) for job in jobs]
    with ThreadPoolExecutor(1) as single:
        single.submit(trace, "TCS", Barrier(1)).result(timeout=2)
        assert single.submit(hasattr, context, "label").result(timeout=2) is False
    print("Independent traces:", ", ".join(labels))
    print("Reused worker starts clean")


if __name__ == "__main__":
    main()
