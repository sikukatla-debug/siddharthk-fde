"""Make trading objects work with ordinary Python expressions."""

from dataclasses import dataclass
from decimal import Decimal
from functools import total_ordering
from types import NotImplementedType


@dataclass(frozen=True)
class Position:
    symbol: str
    shares: int

    def __add__(self, other: object) -> "Position | NotImplementedType":
        if not isinstance(other, Position):
            return NotImplemented
        if self.symbol != other.symbol:
            raise ValueError("Only holdings in the same symbol can be merged")
        return Position(self.symbol, self.shares + other.shares)


@total_ordering
@dataclass(frozen=True)
class OrderPrice:
    rupees: Decimal

    def __lt__(self, other: object) -> bool | NotImplementedType:
        if not isinstance(other, OrderPrice):
            return NotImplemented
        return self.rupees < other.rupees


class Portfolio:
    def __init__(self, *holdings: Position) -> None:
        self._holdings: dict[str, Position] = {}
        for item in holdings:
            current = self._holdings.get(item.symbol, Position(item.symbol, 0))
            self._holdings[item.symbol] = current + item

    def __len__(self) -> int:
        return len(self._holdings)

    def __getitem__(self, symbol: str) -> Position:
        return self._holdings[symbol]


def main() -> None:
    holding = Position("INFY", 2) + Position("INFY", 3)
    book = Portfolio(holding, Position("TCS", 1))
    low, high = OrderPrice(Decimal("4199.95")), OrderPrice(Decimal("4200.00"))
    print(f"{len(book)} tickers; INFY shares: {book['INFY'].shares}")
    print(f"Lower bid < higher bid: {low < high}")
    assert high > low and low < high
    assert book["INFY"].shares == 5


if __name__ == "__main__":
    main()
