"""Connect a replay ticker to two interchangeable price strategies."""

from __future__ import annotations

from dataclasses import dataclass
from typing import ClassVar, Literal, Protocol


class MarketSession:
    _instance: ClassVar[MarketSession | None] = None

    def __new__(cls) -> MarketSession:
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    venue = "NSE paper session"


@dataclass(frozen=True)
class MarketOrder:
    symbol: str


@dataclass(frozen=True)
class LimitOrder:
    symbol: str
    limit: int


class OrderFactory:
    @staticmethod
    def create(
        kind: Literal["market", "limit"], symbol: str, limit: int | None = None
    ) -> MarketOrder | LimitOrder:
        if kind == "market" and limit is None:
            return MarketOrder(symbol)
        if kind == "limit" and limit is not None and limit > 0:
            return LimitOrder(symbol, limit)
        raise ValueError("Invalid combination of order kind and limit")


class Strategy(Protocol):
    def on_price(self, symbol: str, price: int) -> str: ...


@dataclass
class MeanReversion:
    reference: int

    def on_price(self, symbol: str, price: int) -> str:
        return "buy candidate" if price < self.reference else "wait"


@dataclass
class Momentum:
    breakout: int

    def on_price(self, symbol: str, price: int) -> str:
        return "buy candidate" if price > self.breakout else "wait"


class PriceTicker:
    def __init__(self) -> None:
        self._subscribers: list[Strategy] = []

    def subscribe(self, strategy: Strategy) -> None:
        self._subscribers.append(strategy)

    def publish(self, symbol: str, price: int) -> list[str]:
        return [
            f"{type(s).__name__}: {s.on_price(symbol, price)}"
            for s in self._subscribers
        ]


def main() -> None:
    print(MarketSession().venue)
    assert MarketSession() is MarketSession()
    ticker = PriceTicker()
    ticker.subscribe(MeanReversion(4200))
    ticker.subscribe(Momentum(4250))
    for price in (4180, 4260):
        print(f"HAL {price} | " + " | ".join(ticker.publish("HAL", price)))
    print(OrderFactory.create("limit", "HAL", 4180))
    assert isinstance(OrderFactory.create("market", "TCS"), MarketOrder)


if __name__ == "__main__":
    main()
