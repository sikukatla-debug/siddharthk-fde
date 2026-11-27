"""Plug a replay feed and toy strategy into the mini exchange."""

from abc import ABC, abstractmethod
from collections.abc import Iterable
from dataclasses import dataclass
from typing import Protocol

from lesson import Exchange, Portfolio, RiskEngine, TradeTape


@dataclass(frozen=True)
class Quote:
    symbol: str
    ask: int


class Feed(ABC):
    @abstractmethod
    def quotes(self) -> Iterable[Quote]: ...


class ReplayFeed(Feed):
    def quotes(self) -> Iterable[Quote]:
        yield Quote("HAL", 420000)
        yield Quote("HAL", 419000)


class BuyRule(Protocol):
    def accepts(self, quote: Quote) -> bool: ...


@dataclass
class BelowLimit:
    ceiling: int

    def accepts(self, quote: Quote) -> bool:
        return quote.ask <= self.ceiling


class Broker(ABC):
    @abstractmethod
    def buy_one(self, quote: Quote) -> int: ...


class PaperBroker(Broker):
    def __init__(self, exchange: Exchange, account: str) -> None:
        self.exchange = exchange
        self.account = account

    def buy_one(self, quote: Quote) -> int:
        if quote.symbol != self.exchange.symbol:
            raise ValueError("Wrong order book")
        return self.exchange.submit(self.account, "buy", quote.ask, 1)


def run(feed: Feed, strategy: BuyRule, broker: Broker) -> list[int]:
    return [broker.buy_one(q) for q in feed.quotes() if strategy.accepts(q)]


def main() -> None:
    accounts = {"Buyer": Portfolio(500000), "Seller": Portfolio(0, 1)}
    book = Exchange("HAL", accounts, RiskEngine())
    tape = TradeTape()
    book.subscribe(tape)
    book.submit("Seller", "sell", 419000, 1)
    receipts = run(ReplayFeed(), BelowLimit(419500), PaperBroker(book, "Buyer"))
    print(f"Accepted orders: {receipts}; tape: {tape.trades}")
    assert len(receipts) == len(tape.trades) == 1
    assert accounts["Buyer"].cash == 81000


if __name__ == "__main__":
    main()
