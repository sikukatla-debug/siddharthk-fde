"""Refactor a buy pipeline into narrow, substitutable roles."""

from dataclasses import dataclass
from typing import Protocol


@dataclass(frozen=True)
class Ticket:
    symbol: str
    quantity: int
    price: int


class Rule(Protocol):
    def allows(self, ticket: Ticket) -> bool: ...


class ExecutionPort(Protocol):
    def submit(self, ticket: Ticket) -> str: ...


@dataclass
class NotionalCap:
    maximum: int

    def allows(self, ticket: Ticket) -> bool:
        return ticket.price * ticket.quantity <= self.maximum


@dataclass
class AllowedSymbols:
    symbols: set[str]

    def allows(self, ticket: Ticket) -> bool:
        return ticket.symbol in self.symbols


class PaperBroker:
    def submit(self, ticket: Ticket) -> str:
        return f"Accepted {ticket.quantity} {ticket.symbol} at INR {ticket.price}"


class RecordingBroker:
    def __init__(self) -> None:
        self.sent: list[Ticket] = []

    def submit(self, ticket: Ticket) -> str:
        self.sent.append(ticket)
        return f"Recorded ticket {len(self.sent)}"


class Pipeline:
    def __init__(self, rules: list[Rule], broker: ExecutionPort) -> None:
        self.rules = rules
        self.broker = broker

    def process(self, ticket: Ticket) -> str:
        if ticket.price <= 0 or ticket.quantity <= 0:
            return "Rejected: invalid ticket"
        if not all(rule.allows(ticket) for rule in self.rules):
            return "Rejected: risk rule"
        return self.broker.submit(ticket)


def main() -> None:
    rules: list[Rule] = [NotionalCap(10000), AllowedSymbols({"HAL", "INFY"})]
    ticket = Ticket("HAL", 2, 4200)
    print(Pipeline(rules, PaperBroker()).process(ticket))
    recorder = RecordingBroker()
    pipeline = Pipeline(rules, recorder)
    print(pipeline.process(ticket))
    print(pipeline.process(Ticket("HAL", 3, 4200)))
    assert recorder.sent == [ticket]


if __name__ == "__main__":
    main()
