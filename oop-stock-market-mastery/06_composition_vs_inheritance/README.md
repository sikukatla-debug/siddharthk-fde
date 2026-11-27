# 06 · Composition vs inheritance

A portfolio has positions, uses a risk checker, and sends notifications. These are separate jobs. Composition lets the desk change its risk rule without creating a new kind of portfolio.

## Run it

From this lesson folder, with Python 3.11 or newer:

```sh
python lesson.py
```

Output from this example:

```text
Holding: 3 TCS
Rejected 4 TCS
```

## Walk through the code

1. Inject a five-share `RiskEngine` and a `NotificationService` when constructing the portfolio.
2. Add three TCS shares. The check passes and the portfolio stores an immutable `Position`.
3. Try adding four more. Seven exceeds the five-share cap, so the original holding stays at three.

## Class relationships

![Class diagram](assets/classes.svg)

<details><summary>View editable Mermaid diagram</summary>

```mermaid
classDiagram
    class Portfolio {
        __init__()
        add()
    }
    class Position {
        symbol
        shares
    }
    class RiskEngine {
        max_shares_per_symbol
        permits()
    }
    class NotificationService {
        send()
    }
    Portfolio *-- Position
    Portfolio --> RiskEngine
    Portfolio --> NotificationService
```

</details>

## Data flow

![Data flow](assets/flow.svg)

<details><summary>View editable Mermaid flow</summary>

```mermaid
flowchart TD
    n0["Read holding"]
    n1["Check combined shares"]
    n2["Update if allowed"]
    n3["Notify"]
    n0 --> n1 --> n2 --> n3
```

</details>

## Common pitfalls

Validate the combined holding, not just the new order. Avoid inheriting from a risk engine merely to call its methods.

## Try it

1. Can the same portfolio accept two more TCS shares?

   <details><summary>Solution</summary>

   Yes. Three plus two equals the cap. One more after that would fail.

   </details>

2. Use a different cap without editing `Portfolio`.

   <details><summary>Solution</summary>

   Construct `Portfolio(RiskEngine(10), NotificationService())`. Both policies can be used in the same program.

   </details>

[Back to syllabus](../README.md) · [Next lesson](../07_magic_dunder_methods/README.md)
