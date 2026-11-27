# 08 · SOLID principles

Imagine one function checking limits, choosing a broker and saving test orders. Every new rule changes that function. Split it into a pipeline with small roles.

## Run it

From this lesson folder, with Python 3.11 or newer:

```sh
python lesson.py
```

Output from this example:

```text
Accepted 2 HAL at INR 4200
Recorded ticket 1
Rejected: risk rule
```

## Walk through the code

1. Single Responsibility: `NotionalCap` checks value; `RecordingBroker` records accepted tickets.
2. Open/Closed: add another `Rule` to the list without editing `Pipeline.process`.
3. Liskov Substitution: both broker implementations accept the same valid ticket and return a receipt string. The recording broker makes that behavior easy to inspect.
4. Interface Segregation: the pipeline needs only `submit` from a broker; rules expose only `allows`.
5. Dependency Inversion: the constructor accepts a broker protocol. The caller chooses the concrete broker.

### Refactor a coupled function

Before, `process` chose its own broker and embedded one desk's rules:

```python
def process(ticket: Ticket) -> str:
    if ticket.price * ticket.quantity > 10000:
        return "Rejected: risk rule"
    return PaperBroker().submit(ticket)
```

After, construct `Pipeline([NotionalCap(10000)], RecordingBroker())`. The rule can change and the broker can be replaced independently. The caller still submits a ticket through one method.

## Class relationships

![Class diagram](assets/classes.svg)

<details><summary>View editable Mermaid diagram</summary>

```mermaid
classDiagram
    class Pipeline {
        __init__()
        process()
    }
    class Rule {
        allows()
    }
    class ExecutionPort {
        submit()
    }
    class NotionalCap {
        maximum
        allows()
    }
    class AllowedSymbols {
        symbols
        allows()
    }
    class RecordingBroker {
        __init__()
        submit()
    }
    class PaperBroker {
        submit()
    }
    Pipeline --> Rule
    Pipeline --> ExecutionPort
    Rule <|.. NotionalCap
    Rule <|.. AllowedSymbols
    ExecutionPort <|.. RecordingBroker
    ExecutionPort <|.. PaperBroker
```

</details>

## Data flow

![Data flow](assets/flow.svg)

<details><summary>View editable Mermaid flow</summary>

```mermaid
flowchart TD
    n0["Receive ticket"]
    n1["Validate fields"]
    n2["Run all rules"]
    n3["Submit approved ticket"]
    n0 --> n1 --> n2 --> n3
```

</details>

## Common pitfalls

A subclass that rejects every normally valid ticket breaks the intended contract even if its signature matches. An interface with unrelated methods forces every test double to implement them.

## Try it

1. Add a rule limiting a ticket to five shares.

   <details><summary>Solution</summary>

   Create `MaxFive` with `allows(self, ticket)` returning `ticket.quantity <= 5`, then append `MaxFive()` to the rules.

   </details>

2. How can a test prove a rejected ticket never reached the broker?

   <details><summary>Solution</summary>

   Inject `RecordingBroker`, process the rejected ticket, and assert that `recorder.sent` is empty.

   </details>

[Back to syllabus](../README.md) · [Next lesson](../09_design_patterns_in_trading/README.md)
