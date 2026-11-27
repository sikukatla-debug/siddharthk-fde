"""Wire a strategy to a replay feed and a paper broker."""

from abc import ABC, abstractmethod
from collections.abc import Iterator


class MarketDataFeed(ABC):
    @abstractmethod
    def prices(self) -> Iterator[int]: ...


class TradingStrategy(ABC):
    @abstractmethod
    def wants_to_buy(self, price: int) -> bool: ...


class BaseBrokerAdapter(ABC):
    @abstractmethod
    def buy_one(self, symbol: str, price: int) -> str: ...


class ReplayFeed(MarketDataFeed):
    def prices(self) -> Iterator[int]:
        yield from (4210, 4180)


class BelowLevel(TradingStrategy):
    def wants_to_buy(self, price: int) -> bool:
        return price < 4200


class PaperBroker(BaseBrokerAdapter):
    def buy_one(self, symbol: str, price: int) -> str:
        return f"Paper fill: 1 {symbol} at INR {price}"


def replay(
    feed: MarketDataFeed, strategy: TradingStrategy, broker: BaseBrokerAdapter
) -> list[str]:
    # The loop knows the contracts; dependencies decide how to fulfil them.
    return [broker.buy_one("HAL", p) for p in feed.prices() if strategy.wants_to_buy(p)]


def main() -> None:
    fills = replay(ReplayFeed(), BelowLevel(), PaperBroker())
    print(*fills, sep="\n")
    assert fills == ["Paper fill: 1 HAL at INR 4180"]


if __name__ == "__main__":
    main()
