"""Assemble a portfolio from replaceable components."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Position:
    symbol: str
    shares: int


@dataclass(frozen=True)
class RiskEngine:
    max_shares_per_symbol: int

    def permits(self, current: int, added: int) -> bool:
        return type(added) is int and 0 < added <= self.max_shares_per_symbol - current


class NotificationService:
    def send(self, message: str) -> None:
        print(message)


class Portfolio:
    def __init__(self, risk: RiskEngine, alerts: NotificationService) -> None:
        self.positions: dict[str, Position] = {}
        self.risk = risk
        self.alerts = alerts

    def add(self, symbol: str, shares: int) -> bool:
        current = self.positions.get(symbol, Position(symbol, 0))
        if not self.risk.permits(current.shares, shares):
            self.alerts.send(f"Rejected {shares} {symbol}")
            return False
        # Replace the immutable holding only after the check succeeds.
        self.positions[symbol] = Position(symbol, current.shares + shares)
        self.alerts.send(f"Holding: {self.positions[symbol].shares} {symbol}")
        return True


def main() -> None:
    book = Portfolio(RiskEngine(5), NotificationService())
    book.add("TCS", 3)
    book.add("TCS", 4)
    assert book.positions["TCS"].shares == 3


if __name__ == "__main__":
    main()
