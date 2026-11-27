"""Give an account a small, validated public interface."""

from decimal import Decimal


class Account:
    def __init__(self, api_key: str) -> None:
        self.__api_key = api_key
        self._balance = Decimal("0.00")

    @property
    def balance(self) -> Decimal:
        return self._balance

    def deposit(self, amount: Decimal) -> None:
        if not amount.is_finite() or amount <= 0:
            raise ValueError("Deposit must be positive")
        self._balance += amount

    def matches_key(self, candidate: str) -> bool:
        # A teaching example: callers can check a match without reading the field.
        return candidate == self.__api_key


class Order:
    def __init__(self, quantity: int) -> None:
        self.quantity = quantity

    @property
    def quantity(self) -> int:
        return self._quantity

    @quantity.setter
    def quantity(self, value: int) -> None:
        if type(value) is not int or value <= 0:
            raise ValueError("Quantity must be a positive whole number")
        self._quantity = value


def main() -> None:
    account = Account("<demo-key>")
    account.deposit(Decimal("10000"))
    print(f"Available: INR {account.balance:.2f}")
    order = Order(2)
    try:
        order.quantity = -1
    except ValueError as error:
        print(f"Rejected: {error}")
    assert order.quantity == 2
    assert account.matches_key("<demo-key>")
    assert Account.balance.fset is None


if __name__ == "__main__":
    main()
