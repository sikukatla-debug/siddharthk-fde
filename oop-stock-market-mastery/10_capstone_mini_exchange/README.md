# 10 · Capstone mini exchange

Two desks offer HAL at the same price. A buyer wants four shares. The book must choose who trades first, charge the actual fill price, track leftover shares and release reservations on cancellation.

## Run it

From this lesson folder, with Python 3.11 or newer:

```sh
python lesson.py
```

Output from this example:

```text
HAL: 2 from Desk A at INR 4200.00
HAL: 2 from Desk B at INR 4200.00
Buyer holds 4 HAL | cash INR 3200.00
```

## Walk through the code

1. Read prices as integer paise. A limit of 420000 means INR 4,200. Each desk starts with cash and/or shares.
2. `RiskEngine.reserve` locks cash at the buyer's limit or shares for a seller. A second order cannot spend the same resources.
3. `Exchange.submit` considers only crossing prices. A buy takes the lowest ask first; a sell takes the highest bid. Equal prices use arrival order.
4. Each fill trades at the resting order's limit. The buyer's unused price allowance becomes available immediately. Any unfilled quantity stays in the book.
5. Settlement updates both portfolios before the trade tape receives a fill. `cancel()` releases the remaining reservation. The demo checks conservation of cash and shares.

### Run the integrated replay and tests

```sh
python replay.py
python test_exchange.py
```

`replay.py` wires an abstract feed and broker to a replaceable buy rule. The feed replays two observations; the rule buys once and the exchange settles against the resting seller. `test_exchange.py` checks price priority, FIFO, partial fills, reservation limits, cancellation ownership and atomic rejection of a self-cross.

## Class relationships

![Class diagram](assets/classes.svg)

<details><summary>View editable Mermaid diagram</summary>

```mermaid
classDiagram
    class Exchange {
        __init__()
        subscribe()
        __len__()
        submit()
    }
    class Order {
        number
        owner
        side
        limit
    }
    class RiskEngine {
        reserve()
    }
    class Portfolio {
        cash
        shares
        reserved_cash
        reserved_shares
    }
    class FillListener {
        on_fill()
    }
    class TradeTape {
        __init__()
        on_fill()
    }
    class Fill {
        buyer
        seller
        price
        shares
    }
    Exchange *-- Order
    Exchange --> RiskEngine
    Exchange --> Portfolio
    Exchange --> FillListener
    FillListener <|.. TradeTape
    TradeTape --> Fill
```

</details>

## Data flow

![Data flow](assets/flow.svg)

<details><summary>View editable Mermaid flow</summary>

```mermaid
flowchart TD
    n0["Validate and reserve"]
    n1["Match by price and time"]
    n2["Settle both portfolios"]
    n3["Publish fills"]
    n0 --> n1 --> n2 --> n3
```

</details>

## Common pitfalls

An order is a request; a fill is an event. Never debit an entire order twice after a partial fill. The teaching book is single-symbol and single-threaded with in-memory state. It omits fees, auctions, tick-size rules, persistence and broker connections.

## Try it

1. Two sellers ask 4,205 and 4,200 in that order. A buyer bids 4,210 for one. Which price prints?

   <details><summary>Solution</summary>

   4,200. Better price wins before arrival time. The execution price is the resting ask.

   </details>

2. A buyer posts two shares at 4,200 and cancels before any fill. What changes?

   <details><summary>Solution</summary>

   The initial reservation is 840000 paise. Cancellation restores that amount to available cash, leaves total cash intact and creates no trade.

   </details>

[Back to syllabus](../README.md)
