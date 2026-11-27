"""Turn a trader's request into a printable order ticket."""

from decimal import Decimal


class Stock:
    def __init__(self, symbol: str, price: Decimal) -> None:
        if not symbol.strip() or not price.is_finite() or price <= 0:
            raise ValueError("A stock needs a symbol and a positive price")
        self.symbol = symbol.strip().upper()
        self.price = price

    def __str__(self) -> str:
        return f"{self.symbol} at INR {self.price:.2f}"

    def __repr__(self) -> str:
        return f"Stock({self.symbol!r}, {self.price!r})"


class Order:
    def __init__(self, stock: Stock, quantity: int) -> None:
        if type(quantity) is not int or quantity <= 0:
            raise ValueError("Quantity must be a positive whole number")
        self.stock = stock
        self.quantity = quantity
        # A ticket remembers the quoted price even if the stock moves later.
        self.quoted_price = stock.price

    def estimated_value(self) -> Decimal:
        return self.quantity * self.quoted_price

    def __str__(self) -> str:
        return f"BUY {self.quantity} {self.stock.symbol} | INR {self.estimated_value():.2f}"

    def __repr__(self) -> str:
        return f"Order(symbol={self.stock.symbol!r}, quantity={self.quantity}, quote={self.quoted_price!r})"


class Trader:
    def __init__(self, desk: str) -> None:
        self.desk = desk
        self.orders: list[Order] = []

    def buy(self, stock: Stock, quantity: int) -> Order:
        ticket = Order(stock, quantity)
        self.orders.append(ticket)
        return ticket


def main() -> None:
    hal = Stock("HAL", Decimal("4200"))
    desk = Trader("Paper desk")
    ticket = desk.buy(hal, 2)
    hal.price = Decimal("4210")
    print(f"Screen: {hal}")
    print(f"Ticket: {ticket}")
    print(f"Debug: {ticket!r}")
    assert ticket.estimated_value() == Decimal("8400")
    assert not Trader("Another desk").orders


if __name__ == "__main__":
    main()
