# 01 · Classes and objects

A stock screen changes every second. An order ticket should remember the price the trader saw. A class describes what each record holds. Each object carries the values for one stock, order or desk.

## Run it

From this lesson folder, with Python 3.11 or newer:

```sh
python lesson.py
```

Output from this example:

```text
Screen: HAL at INR 4210.00
Ticket: BUY 2 HAL | INR 8400.00
Debug: Order(symbol='HAL', quantity=2, quote=Decimal('4200'))
```

## Walk through the code

1. Construct HAL at INR 4,200. Python calls `Stock.__init__` to store the normalized symbol and price.
2. Call `Trader.buy(hal, 2)`. The new `Order` keeps a stock reference and a separate snapshot of its quote.
3. Change the screen price to 4,210. The ticket still estimates 8,400 because its captured quote was 4,200.
4. `print(ticket)` calls `__str__` for a desk-friendly line. `f'{ticket!r}'` calls `__repr__` for debugging.

## Class relationships

![Class diagram](assets/classes.svg)

<details><summary>View editable Mermaid diagram</summary>

```mermaid
classDiagram
    class Trader {
        __init__()
        buy()
    }
    class Order {
        __init__()
        estimated_value()
        __str__()
        __repr__()
    }
    class Stock {
        __init__()
        __str__()
        __repr__()
    }
    Trader --> Order
    Order --> Stock
```

</details>

## Data flow

![Data flow](assets/flow.svg)

<details><summary>View editable Mermaid flow</summary>

```mermaid
flowchart TD
    n0["Read stock quote"]
    n1["Create buy ticket"]
    n2["Snapshot price"]
    n3["Print estimate"]
    n0 --> n1 --> n2 --> n3
```

</details>

## Common pitfalls

A class-level orders list would mix tickets from different desks. Computing ticket value from the latest price would silently change its original estimate.

## Try it

1. Create a second trader and place one order. How many orders does the first trader gain?

   <details><summary>Solution</summary>

   Zero. Each constructor creates its own `self.orders = []`.

   </details>

2. What should a three-share ticket created after the price update show?

   <details><summary>Solution</summary>

   `desk.buy(hal, 3).estimated_value()` returns `Decimal('12630')`.

   </details>

[Back to syllabus](../README.md) · [Next lesson](../02_encapsulation_and_properties/README.md)
