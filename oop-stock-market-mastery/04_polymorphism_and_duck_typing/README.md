# 04 · Polymorphism and duck typing

A caller can ask several objects the same question and receive different answers. In Python a class can satisfy a protocol simply by providing its methods.

## Run it

From this lesson folder, with Python 3.11 or newer:

```sh
python lesson.py
```

Output from this example:

```text
CashEquity: INR 8400
DemoFuture: INR 1680
MarketOrder at 4200: eligible
LimitOrder at 4200: waiting
StopLossOrder at 4200: waiting
```

## Walk through the code

1. Call `calculate_margin(8400)` on both rules. The cash example returns 8,400 and the fictional futures rule returns 1,680.
2. Send the same HAL ask to each buy order through `check_order()`.
3. At 4,200 a market buy is eligible, a 4,190 limit waits, and a 4,210 buy stop waits.
4. A protocol documents the shared shape. None of the three order classes has to inherit from `BuyOrder`.

## Class relationships

![Class diagram](assets/classes.svg)

<details><summary>View editable Mermaid diagram</summary>

```mermaid
classDiagram
    class BuyOrder {
        execute_order()
    }
    class MarketOrder {
        execute_order()
    }
    class LimitOrder {
        ceiling
        execute_order()
    }
    class StopLossOrder {
        trigger
        execute_order()
    }
    class MarginRule {
        calculate_margin()
    }
    class CashEquity {
        calculate_margin()
    }
    class DemoFuture {
        calculate_margin()
    }
    BuyOrder <|.. MarketOrder
    BuyOrder <|.. LimitOrder
    BuyOrder <|.. StopLossOrder
    MarginRule <|.. CashEquity
    MarginRule <|.. DemoFuture
```

</details>

## Data flow

![Data flow](assets/flow.svg)

<details><summary>View editable Mermaid flow</summary>

```mermaid
flowchart TD
    n0["Receive ask"]
    n1["Ask order rule"]
    n2["Return eligibility"]
    n0 --> n1 --> n2
```

</details>

## Common pitfalls

Eligibility does not guarantee a fill. These are buy-side examples. Sell limits and sell stops use different inequalities. The deposit percentage is an exercise assumption.

## Try it

1. At an ask of 4,180, which orders are eligible?

   <details><summary>Solution</summary>

   The market buy and the 4,190 limit buy. The buy stop still waits.

   </details>

2. Add an order eligible only inside a price band.

   <details><summary>Solution</summary>

   Define `execute_order(self, ask)` returning `lower <= ask <= upper`. Pass the instance to `check_order` without changing the caller.

   </details>

[Back to syllabus](../README.md) · [Next lesson](../05_abstraction/README.md)
