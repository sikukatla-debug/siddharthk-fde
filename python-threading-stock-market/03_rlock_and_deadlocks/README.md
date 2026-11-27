# 03 · RLock and deadlocks

A desk-to-desk transfer touches two wallets. If each desk holds its own wallet while waiting for the other, neither can finish.

## Run

From this folder, use Python 3.11 or newer:

```sh
python lesson.py
```

Sample output from one verified run (timings and scheduling may vary):

```text
Opposite lock order: two timed-out attempts; no transfer
Ordered transfer: Desk A=90, Desk B=110
```

## Follow the synchronization points

1. `circular_wait` makes each worker acquire a different first lock. A barrier ensures both locks are held.
2. Each attempts the opposite lock with a deadline. A second barrier keeps both first locks held until both attempts have timed out.
3. `transfer` sorts by immutable account number. Both workers acquire in the same order, even for opposite money flows.
4. `source.debit` enters a lock the same thread already owns. An `RLock` permits this nested acquire; context managers balance the releases.

### Timeline

![RLock and deadlocks: Timeline](assets/timeline.svg)

<details><summary>Native Mermaid diagram</summary>

```mermaid
sequenceDiagram
    autonumber
    DeskA->>AccountA: lock A
    DeskB->>AccountB: lock B
    DeskA->>AccountB: attempt with deadline
    DeskB->>AccountA: attempt with deadline
```

</details>

### Synchronization

![RLock and deadlocks: Synchronization](assets/synchronization.svg)

<details><summary>Native Mermaid diagram</summary>

```mermaid
stateDiagram-v2
    state "Acquire first" as S0
    state "Attempt second" as S1
    state "Timeout" as S2
    state "Release first" as S3
    state "Retry in stable order" as S4
    [*] --> S0
    S0 --> S1
    S1 --> S2
    S2 --> S3
    S3 --> S4
    S4 --> [*]
```

</details>

### Architecture

![RLock and deadlocks: Architecture](assets/architecture.svg)

<details><summary>Native Mermaid diagram</summary>

```mermaid
flowchart TD
    n0["Transfer"]
    n1["Lower account"]
    n2["Higher account"]
    n3["Nested debit"]
    n0 --> n1
    n0 --> n2
    n1 --> n3
```

</details>

## Common mistakes

An RLock solves same-thread re-entry only. A timeout on lock two must leave balances untouched and release lock one. Treat account numbers used for ordering as stable.

## Try it

**1.** Why use the second barrier in the demonstration?

<details><summary>Solution</summary>

Without it the first timeout could release its first lock early, letting the other worker succeed. The replay would depend on scheduling.

</details>

**2.** Transfer 30 from A to B and 20 back from equal 100 balances. Which invariant must hold?

<details><summary>Solution</summary>

A finishes at 90, B at 110, and their total remains 200.

</details>

[Master syllabus](../README.md) · [Next lesson](../04_condition_events_and_barriers/README.md)
