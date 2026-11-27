# 10 · Real-time paper trading engine

Two feed workers replay four tickets. A risk worker reserves cash, a dispatcher respects the paper broker's pace, and an operator simulation answers larger requests.

## Run

From this folder, use Python 3.11 or newer:

```sh
python lesson.py
python test_engine.py
```

Sample output from one verified run (timings and scheduling may vary):

```text
Ticket 1: filled
Ticket 2: filled
Ticket 3: risk rejected
Ticket 4: desk declined
Cash INR 4300; holdings [('HAL', 1), ('INFY', 1)]
```

## Follow the synchronization points

1. Producers submit to a bounded FIFO queue. The risk worker validates each candidate and reserves under one ledger lock.
2. Approved tickets enter a priority queue with a stable sequence tie-breaker. Priority applies only to tickets still waiting.
3. The dispatcher sends review requests of INR 2,000 or more to the operator queue and waits on a per-ticket reply with a deadline. Limits and approvals are fictional teaching policies.
4. A single dispatcher owns the monotonic send clock. It credits holdings on a paper fill or releases reserved cash on rejection. All replies and rate waits occur outside the ledger lock.
5. Shutdown follows dependencies: finish producers, stop risk, drain dispatch, stop the review desk, then verify task counts. The final INR 4,300 and two holdings are independent of producer scheduling.

### Timeline

![Real-time paper trading engine: Timeline](assets/timeline.svg)

<details><summary>Native Mermaid diagram</summary>

```mermaid
sequenceDiagram
    autonumber
    Feed->>Risk: queue tick
    Risk->>Ledger: reserve
    Risk->>Dispatcher: enqueue approved ticket
    Dispatcher->>Desk: request decision for large ticket
    Desk->>Dispatcher: reply
    Dispatcher->>Ledger: settle or release
```

</details>

### Synchronization

![Real-time paper trading engine: Synchronization](assets/synchronization.svg)

<details><summary>Native Mermaid diagram</summary>

```mermaid
stateDiagram-v2
    state "Received" as S0
    state "Risk check" as S1
    state "Reserved" as S2
    state "Under review" as S3
    state "Filled or declined" as S4
    state "Reconciled" as S5
    [*] --> S0
    S0 --> S1
    S1 --> S2
    S2 --> S3
    S3 --> S4
    S4 --> S5
    S5 --> [*]
```

</details>

### Architecture

![Real-time paper trading engine: Architecture](assets/architecture.svg)

<details><summary>Native Mermaid diagram</summary>

```mermaid
flowchart TD
    n0["HAL and TCS feed"]
    n1["Tick queue"]
    n2["INFY and RELIANCE feed"]
    n3["Risk worker"]
    n4["Priority queue"]
    n5["Dispatcher"]
    n6["Review desk"]
    n7["Ledger"]
    n0 --> n1
    n2 --> n1
    n1 --> n3
    n3 --> n4
    n4 --> n5
    n5 --> n6
    n5 --> n7
    n3 --> n7
```

</details>

## Common mistakes

Priority cannot interrupt an in-flight request. This engine has no durable order IDs, broker reconciliation or crash recovery. A real broker timeout can mean unknown execution status; production systems must reconcile before releasing reservations or retrying.

## Try it

**1.** Explain why RELIANCE leaves no holding even though its ticket passed risk.

<details><summary>Solution</summary>

Its INR 2,500 reservation triggers review. The scripted desk declines, and settlement releases the cash without debiting it.

</details>

**2.** What if the same HAL ticket reaches risk while reserved or after its fill?

<details><summary>Solution</summary>

The ledger rejects its sequence under lock. The regression tests probe both paths; declined IDs are intentionally reusable in this teaching model.

</details>

[Master syllabus](../README.md)
