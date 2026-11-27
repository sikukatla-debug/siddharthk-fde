"""A single-threaded, in-memory limit order book. Prices are integer paise."""

from dataclasses import dataclass
from typing import Literal, Protocol

Side = Literal["buy", "sell"]


@dataclass
class Portfolio:
    cash: int
    shares: int = 0
    reserved_cash: int = 0
    reserved_shares: int = 0

    @property
    def available_cash(self) -> int:
        return self.cash - self.reserved_cash


@dataclass
class Order:
    number: int
    owner: str
    side: Side
    limit: int
    remaining: int


@dataclass(frozen=True)
class Fill:
    buyer: str
    seller: str
    price: int
    shares: int


class FillListener(Protocol):
    def on_fill(self, fill: Fill) -> None: ...


class TradeTape:
    def __init__(self) -> None:
        self.trades: list[Fill] = []

    def on_fill(self, fill: Fill) -> None:
        self.trades.append(fill)


class RiskEngine:
    def reserve(self, wallet: Portfolio, side: Side, limit: int, shares: int) -> None:
        if side == "buy":
            if wallet.available_cash < limit * shares:
                raise ValueError("Insufficient available cash")
            wallet.reserved_cash += limit * shares
        else:
            if wallet.shares - wallet.reserved_shares < shares:
                raise ValueError("Insufficient available shares")
            wallet.reserved_shares += shares


class Exchange:
    def __init__(
        self, symbol: str, accounts: dict[str, Portfolio], risk: RiskEngine
    ) -> None:
        self.symbol = symbol
        self.accounts = accounts
        self.risk = risk
        self._resting: dict[int, Order] = {}
        self._sequence = 0
        self._listeners: list[FillListener] = []

    def subscribe(self, listener: FillListener) -> None:
        self._listeners.append(listener)

    def __len__(self) -> int:
        return len(self._resting)

    def submit(self, owner: str, side: Side, limit: int, shares: int) -> int:
        if side not in ("buy", "sell") or owner not in self.accounts:
            raise ValueError("Unknown side or account")
        if any(type(n) is not int or n <= 0 for n in (limit, shares)):
            raise ValueError("Limit and quantity must be positive integers")
        crossing = [
            o
            for o in self._resting.values()
            if o.side != side
            and (o.limit <= limit if side == "buy" else o.limit >= limit)
        ]
        # Best price first; the sequence number breaks ties by arrival time.
        crossing.sort(key=lambda o: (o.limit if side == "buy" else -o.limit, o.number))
        left = shares
        for maker in crossing:
            if maker.owner == owner:
                raise ValueError("Order would trade with its own account")
            left -= maker.remaining
            if left <= 0:
                break

        self.risk.reserve(self.accounts[owner], side, limit, shares)
        self._sequence += 1
        incoming = Order(self._sequence, owner, side, limit, shares)
        fills: list[Fill] = []
        for maker in crossing:
            size = min(incoming.remaining, maker.remaining)
            buy, sell = (incoming, maker) if side == "buy" else (maker, incoming)
            buyer, seller = self.accounts[buy.owner], self.accounts[sell.owner]
            value = maker.limit * size
            buyer.reserved_cash -= buy.limit * size
            buyer.cash -= value
            buyer.shares += size
            seller.reserved_shares -= size
            seller.shares -= size
            seller.cash += value
            fills.append(Fill(buy.owner, sell.owner, maker.limit, size))
            incoming.remaining -= size
            maker.remaining -= size
            if maker.remaining == 0:
                del self._resting[maker.number]
            if incoming.remaining == 0:
                break
        if incoming.remaining:
            self._resting[incoming.number] = incoming
        # Publish only after the book and both portfolios have settled.
        for fill in fills:
            for listener in self._listeners:
                listener.on_fill(fill)
        return incoming.number

    def cancel(self, owner: str, number: int) -> None:
        order = self._resting[number]
        if owner != order.owner:
            raise ValueError("Only the owner can cancel")
        wallet = self.accounts[owner]
        if order.side == "buy":
            wallet.reserved_cash -= order.remaining * order.limit
        else:
            wallet.reserved_shares -= order.remaining
        del self._resting[number]


def main() -> None:
    accounts = {
        "Buyer": Portfolio(2000000),
        "Desk A": Portfolio(0, 3),
        "Desk B": Portfolio(0, 3),
    }
    exchange = Exchange("HAL", accounts, RiskEngine())
    tape = TradeTape()
    exchange.subscribe(tape)
    exchange.submit("Desk A", "sell", 420000, 2)
    last = exchange.submit("Desk B", "sell", 420000, 3)
    exchange.submit("Buyer", "buy", 421000, 4)
    for fill in tape.trades:
        print(
            f"{exchange.symbol}: {fill.shares} from {fill.seller} at INR {fill.price / 100:.2f}"
        )
    assert [f.seller for f in tape.trades] == ["Desk A", "Desk B"]
    assert accounts["Buyer"].cash == 320000
    assert accounts["Buyer"].reserved_cash == 0
    assert accounts["Desk B"].reserved_shares == 1
    exchange.cancel("Desk B", last)
    assert len(exchange) == 0 and accounts["Desk B"].reserved_shares == 0
    assert sum(p.cash for p in accounts.values()) == 2000000
    assert sum(p.shares for p in accounts.values()) == 6
    print(f"Buyer holds 4 HAL | cash INR {accounts['Buyer'].cash / 100:.2f}")


if __name__ == "__main__":
    main()
