# 02 · Race conditions and locks

Two dealers see INR 5,000 and each approves a HAL buy for INR 4,200. The final balance can look sensible even though two tickets were accepted.

## Run

From this folder, use Python 3.11 or newer:

```sh
python lesson.py
```

Sample output from one verified run (timings and scheduling may vary):

```text
Lock=False: accepted=2, cash=800, shares=1
Lock=True: accepted=1, cash=800, shares=1
```

## Follow the synchronization points

1. Run the unlocked case. Both workers copy the same balance and position before meeting at `Barrier.wait()`.
2. Each writes the same result. Compare accepted tickets with shares recorded to spot the lost update.
3. In the fixed case the barrier sits before `with ledger.lock`. Reading cash, deciding, debiting and adding shares now form one transaction.

### Timeline

![Race conditions and locks: Timeline](assets/timeline.svg)

<details><summary>Native Mermaid diagram</summary>

```mermaid
sequenceDiagram
    autonumber
    DeskA->>Ledger: read 5000
    DeskB->>Ledger: read 5000
    DeskA->>Gate: wait for both snapshots
    DeskB->>Gate: arrive
    DeskA->>Ledger: write 800 and one share
    DeskB->>Ledger: overwrite with same values
```

</details>

### Synchronization

![Race conditions and locks: Synchronization](assets/synchronization.svg)

<details><summary>Native Mermaid diagram</summary>

```mermaid
stateDiagram-v2
    state "Waiting" as S0
    state "Acquire lock" as S1
    state "Check cash" as S2
    state "Update both fields" as S3
    state "Release" as S4
    [*] --> S0
    S0 --> S1
    S1 --> S2
    S2 --> S3
    S3 --> S4
    S4 --> [*]
```

</details>

### Architecture

![Race conditions and locks: Architecture](assets/architecture.svg)

<details><summary>Native Mermaid diagram</summary>

```mermaid
flowchart TD
    n0["DeskA"]
    n1["Ledger"]
    n2["DeskB"]
    n3["Cash"]
    n4["Holdings"]
    n0 --> n1
    n2 --> n1
    n1 --> n3
    n1 --> n4
```

</details>

## Common mistakes

Locking only the assignment leaves the affordability check exposed. Putting the two-party barrier inside the lock prevents the second participant from reaching it.

## Try it

**1.** Why is a final cash balance of 800 insufficient evidence of correctness?

<details><summary>Solution</summary>

Both runs finish at 800. Only the accepted-ticket count exposes the unrecorded second purchase.

</details>

**2.** Start with INR 8,400. What should the locked run produce?

<details><summary>Solution</summary>

Two accepted buys, zero cash and two shares. Update the expected tuple before running.

</details>

[Master syllabus](../README.md) · [Next lesson](../03_rlock_and_deadlocks/README.md)
