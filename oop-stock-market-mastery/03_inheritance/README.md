# 03 · Inheritance

A catalogue can list an equity share, an ETF and a derivative together because each is a financial instrument. Inheritance lets them share symbol handling while describing their own contracts.

## Run it

From this lesson folder, with Python 3.11 or newer:

```sh
python lesson.py
```

Output from this example:

```text
HAL | ordinary share
TCS | call, strike 3500, expiry demo month-end
INFY | future, expiry demo month-end
NIFTYBEES | exchange-traded fund
```

## Walk through the code

1. Follow the symbol into `FinancialInstrument.__init__`. Every subclass gets the same normalization rule.
2. `Option` and `Futures` add contract fields after calling `super().__init__`.
3. Read the four `description()` implementations. Python picks the one belonging to the actual object.
4. Iterate over one catalogue and compare the printed descriptions.

## Class relationships

![Class diagram](assets/classes.svg)

<details><summary>View editable Mermaid diagram</summary>

```mermaid
classDiagram
    class FinancialInstrument {
        __init__()
        description()
    }
    class Equity {
        description()
    }
    class Option {
        __init__()
        description()
    }
    class Futures {
        __init__()
        description()
    }
    class ETF {
        description()
    }
    FinancialInstrument <|-- Equity
    FinancialInstrument <|-- Option
    FinancialInstrument <|-- Futures
    FinancialInstrument <|-- ETF
```

</details>

## Data flow

![Data flow](assets/flow.svg)

<details><summary>View editable Mermaid flow</summary>

```mermaid
flowchart TD
    n0["Read catalogue"]
    n1["Select actual instrument"]
    n2["Call description"]
    n3["Print contract"]
    n0 --> n1 --> n2 --> n3
```

</details>

## Common pitfalls

An option symbol alone cannot identify its expiry and strike. Copying symbol validation into each subclass also lets rules drift.

## Try it

1. Construct `Equity(' hal ')`. What symbol appears?

   <details><summary>Solution</summary>

   `HAL`. The inherited constructor strips whitespace and uppercases it.

   </details>

2. Add a bond carrying a maturity year.

   <details><summary>Solution</summary>

   Subclass `FinancialInstrument`, call `super().__init__(symbol)`, store `maturity`, and override `description()` to include it.

   </details>

[Back to syllabus](../README.md) · [Next lesson](../04_polymorphism_and_duck_typing/README.md)
