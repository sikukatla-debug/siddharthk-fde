# 05 · Abstraction

A paper desk needs three promises. A feed supplies prices, a strategy decides when to buy, and a broker accepts the request. An abstract base class spells out each promise.

## Run it

From this lesson folder, with Python 3.11 or newer:

```sh
python lesson.py
```

Output from this example:

```text
Paper fill: 1 HAL at INR 4180
```

## Walk through the code

1. Read the abstract methods first. They define the minimum implementation that a concrete subclass must supply.
2. `ReplayFeed` yields 4,210 then 4,180. `BelowLevel` selects values strictly below 4,200.
3. `replay()` connects the three contracts and collects broker replies. Only the second tick creates a paper fill.

## Class relationships

![Class diagram](assets/classes.svg)

<details><summary>View editable Mermaid diagram</summary>

```mermaid
classDiagram
    class MarketDataFeed {
        prices()
    }
    class ReplayFeed {
        prices()
    }
    class TradingStrategy {
        wants_to_buy()
    }
    class BelowLevel {
        wants_to_buy()
    }
    class BaseBrokerAdapter {
        buy_one()
    }
    class PaperBroker {
        buy_one()
    }
    MarketDataFeed <|-- ReplayFeed
    TradingStrategy <|-- BelowLevel
    BaseBrokerAdapter <|-- PaperBroker
```

</details>

## Data flow

![Data flow](assets/flow.svg)

<details><summary>View editable Mermaid flow</summary>

```mermaid
flowchart TD
    n0["Replay price"]
    n1["Apply strategy"]
    n2["Submit paper buy"]
    n3["Collect receipt"]
    n0 --> n1 --> n2 --> n3
```

</details>

## Common pitfalls

An ABC can enforce that a method exists, but it cannot prove that the prices or fills are correct. Keep concrete broker setup outside the loop.

## Try it

1. Will 4,200 trigger `BelowLevel`?

   <details><summary>Solution</summary>

   No. `price < 4200` is strict. Add 4,200 to the replay to check the boundary.

   </details>

2. What happens if a broker subclass omits `buy_one`?

   <details><summary>Solution</summary>

   Instantiating that subclass raises `TypeError` because the method remains abstract.

   </details>

[Back to syllabus](../README.md) · [Next lesson](../06_composition_vs_inheritance/README.md)
