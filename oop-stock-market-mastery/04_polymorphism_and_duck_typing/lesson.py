"""Use a common method name for different buy-order behaviours."""

from dataclasses import dataclass
from typing import Protocol


class MarginRule(Protocol):
    def calculate_margin(self, value: int) -> int: ...


class CashEquity:
    def calculate_margin(self, value: int) -> int:
        return value


class DemoFuture:
    def calculate_margin(self, value: int) -> int:
        # Fictional 20% deposit, rounded up to whole rupees.
        return (value + 4) // 5


class BuyOrder(Protocol):
    def execute_order(self, ask: int) -> bool: ...


class MarketOrder:
    def execute_order(self, ask: int) -> bool:
        return True


@dataclass
class LimitOrder:
    ceiling: int

    def execute_order(self, ask: int) -> bool:
        return ask <= self.ceiling


@dataclass
class StopLossOrder:
    trigger: int

    def execute_order(self, ask: int) -> bool:
        # Buy stop for a short position; this toy uses the ask as trigger.
        return ask >= self.trigger


def check_order(order: BuyOrder, ask: int) -> str:
    if ask <= 0:
        raise ValueError("Expected a positive ask")
    return "eligible" if order.execute_order(ask) else "waiting"


def main() -> None:
    rules: list[MarginRule] = [CashEquity(), DemoFuture()]
    for rule in rules:
        print(f"{type(rule).__name__}: INR {rule.calculate_margin(8400)}")
    orders: list[BuyOrder] = [MarketOrder(), LimitOrder(4190), StopLossOrder(4210)]
    for order in orders:
        print(f"{type(order).__name__} at 4200: {check_order(order, 4200)}")
    assert check_order(LimitOrder(4200), 4200) == "eligible"
    assert check_order(StopLossOrder(4200), 4200) == "eligible"


if __name__ == "__main__":
    main()
