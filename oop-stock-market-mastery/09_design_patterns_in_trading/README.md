# 09 · Design patterns in trading

A replay session has one venue, several order constructors and multiple listeners. Each pattern solves a different part of that problem.

## Run it

From this lesson folder, with Python 3.11 or newer:

```sh
python lesson.py
```

Output from this example:

```text
NSE paper session
HAL 4180 | MeanReversion: buy candidate | Momentum: wait
HAL 4260 | MeanReversion: wait | Momentum: buy candidate
LimitOrder(symbol='HAL', limit=4180)
```

## Walk through the code

1. Singleton: two `MarketSession()` calls return the same object inside this teaching process.
2. Factory: `OrderFactory.create` picks a market or limit object and validates the combination.
3. Observer: `PriceTicker` publishes a price to each subscriber.
4. Strategy: swap the decision rule by subscribing `MeanReversion` or `Momentum`. For 4,180 the first signals a candidate. For 4,260 the second does.

## Class relationships

![Class diagram](assets/classes.svg)

<details><summary>View editable Mermaid diagram</summary>

```mermaid
classDiagram
    class PriceTicker {
        __init__()
        subscribe()
        publish()
    }
    class Strategy {
        on_price()
    }
    class MeanReversion {
        reference
        on_price()
    }
    class Momentum {
        breakout
        on_price()
    }
    class OrderFactory {
        create()
    }
    class LimitOrder {
        symbol
        limit
    }
    class MarketOrder {
        symbol
    }
    class MarketSession {
        __new__()
    }
    PriceTicker --> Strategy
    Strategy <|.. MeanReversion
    Strategy <|.. Momentum
    OrderFactory --> LimitOrder
    OrderFactory --> MarketOrder
```

</details>

## Data flow

![Data flow](assets/flow.svg)

<details><summary>View editable Mermaid flow</summary>

```mermaid
flowchart TD
    n0["Replay HAL tick"]
    n1["Notify subscribers"]
    n2["Evaluate each rule"]
    n3["Display signals"]
    n0 --> n1 --> n2 --> n3
```

</details>

## Common pitfalls

Singleton state can leak across tests and is process-local. A strategy signal is a candidate, not an executed order. A shared ticker should not need to know each strategy's thresholds.

## Try it

1. What happens when a market order also supplies a limit?

   <details><summary>Solution</summary>

   The factory raises `ValueError`. That combination is ambiguous.

   </details>

2. How can a third strategy join without editing the ticker?

   <details><summary>Solution</summary>

   Implement `on_price(symbol, price)` and pass the object to `subscribe()`. It receives each subsequent update.

   </details>

[Back to syllabus](../README.md) · [Next lesson](../10_capstone_mini_exchange/README.md)
