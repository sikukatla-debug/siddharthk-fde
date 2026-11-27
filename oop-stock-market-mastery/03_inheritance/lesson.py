"""Share instrument identity while keeping contract descriptions specific."""


class FinancialInstrument:
    def __init__(self, symbol: str) -> None:
        if not symbol.strip():
            raise ValueError("Missing symbol")
        self.symbol = symbol.strip().upper()

    def description(self) -> str:
        return self.symbol


class Equity(FinancialInstrument):
    def description(self) -> str:
        return f"{super().description()} | ordinary share"


class Option(FinancialInstrument):
    def __init__(self, symbol: str, strike: int, expiry: str) -> None:
        super().__init__(symbol)
        self.strike = strike
        self.expiry = expiry

    def description(self) -> str:
        return f"{self.symbol} | call, strike {self.strike}, expiry {self.expiry}"


class Futures(FinancialInstrument):
    def __init__(self, symbol: str, expiry: str) -> None:
        super().__init__(symbol)
        self.expiry = expiry

    def description(self) -> str:
        return f"{self.symbol} | future, expiry {self.expiry}"


class ETF(FinancialInstrument):
    def description(self) -> str:
        return f"{self.symbol} | exchange-traded fund"


def main() -> None:
    # All four can occupy the same instrument catalogue.
    catalogue: list[FinancialInstrument] = [
        Equity("HAL"),
        Option("TCS", 3500, "demo month-end"),
        Futures("INFY", "demo month-end"),
        ETF("NIFTYBEES"),
    ]
    for instrument in catalogue:
        print(instrument.description())
    assert len({item.description() for item in catalogue}) == 4


if __name__ == "__main__":
    main()
