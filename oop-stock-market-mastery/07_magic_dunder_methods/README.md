# 07 · Magic methods

Python can make a portfolio feel like a dictionary and a holding behave like an addable value. Dunder methods define exactly what each operation means for this domain.

## Run it

From this lesson folder, with Python 3.11 or newer:

```sh
python lesson.py
```

Output from this example:

```text
2 tickers; INFY shares: 5
Lower bid < higher bid: True
```

## Walk through the code

1. `Position.__add__` creates a new position when the symbols match.
2. `OrderPrice.__lt__` compares rupee amounts. `@total_ordering` combines it with equality to provide `>` and other comparisons.
3. `Portfolio.__len__` counts distinct tickers. `__getitem__` returns the holding for a symbol.

## Class relationships

![Class diagram](assets/classes.svg)

<details><summary>View editable Mermaid diagram</summary>

```mermaid
classDiagram
    class Portfolio {
        __init__()
        __len__()
        __getitem__()
    }
    class Position {
        symbol
        shares
        __add__()
    }
    class OrderPrice {
        rupees
        __lt__()
    }
    Portfolio *-- Position
```

</details>

## Data flow

![Data flow](assets/flow.svg)

<details><summary>View editable Mermaid flow</summary>

```mermaid
flowchart TD
    n0["Combine same ticker"]
    n1["Build holdings index"]
    n2["Look up ticker"]
    n0 --> n1 --> n2
```

</details>

## Common pitfalls

Adding TCS shares to INFY shares has no meaningful ticker result. Return `NotImplemented` for unrelated operand types so Python can try its usual fallback.

## Try it

1. What is `len(Portfolio(Position('HAL', 2), Position('HAL', 3)))`?

   <details><summary>Solution</summary>

   One. The indexed HAL position holds five shares.

   </details>

2. What does `book['UNKNOWN']` do?

   <details><summary>Solution</summary>

   It raises `KeyError`, matching a normal dictionary lookup.

   </details>

[Back to syllabus](../README.md) · [Next lesson](../08_solid_principles/README.md)
