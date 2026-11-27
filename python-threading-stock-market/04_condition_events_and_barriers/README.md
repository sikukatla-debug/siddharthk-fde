# 04 · Events, conditions and barriers

Warm both feeds before the session opens. Then wake an alert desk only when its price condition becomes true.

## Run

From this folder, use Python 3.11 or newer:

```sh
python lesson.py
```

Sample output from one verified run (timings and scheduling may vary):

```text
Two feeds warm; HAL crossed 4200; kill switch suppresses further alerts
```

## Follow the synchronization points

1. Two producers and main rendezvous at `Barrier(3)`. The session cannot open early.
2. After the barrier, `opened.set()` lets both producers through their waits. The flag stays set for later waiters.
3. Under the condition lock, a producer writes the quote then calls `notify_all()`. `wait_for` rechecks the HAL threshold under that same lock.
4. Main sets the kill flag and notifies condition waiters. A set event alone does not wake a thread waiting on another condition.

### Timeline

![Events, conditions and barriers: Timeline](assets/timeline.svg)

<details><summary>Native Mermaid diagram</summary>

```mermaid
sequenceDiagram
    autonumber
    FeedHAL->>Gate: warm
    FeedTCS->>Gate: warm
    Main->>Gate: third arrival
    Main->>FeedHAL: open event
    FeedHAL->>Alert: notify after writing quote
```

</details>

### Synchronization

![Events, conditions and barriers: Synchronization](assets/synchronization.svg)

<details><summary>Native Mermaid diagram</summary>

```mermaid
stateDiagram-v2
    state "Cold" as S0
    state "Warm rendezvous" as S1
    state "Open" as S2
    state "Threshold reached" as S3
    state "Killed" as S4
    [*] --> S0
    S0 --> S1
    S1 --> S2
    S2 --> S3
    S3 --> S4
    S4 --> [*]
```

</details>

### Architecture

![Events, conditions and barriers: Architecture](assets/architecture.svg)

<details><summary>Native Mermaid diagram</summary>

```mermaid
flowchart TD
    n0["HAL feed"]
    n1["Quote map"]
    n2["TCS feed"]
    n3["Alert desk"]
    n4["Main"]
    n5["Kill switch"]
    n0 --> n1
    n2 --> n1
    n1 --> n3
    n4 --> n5
```

</details>

## Common mistakes

Notifications can precede a waiter or wake it when another symbol changed. Store the data and check a predicate. Missing barrier participants can break the barrier at timeout.

## Try it

**1.** What if TCS publishes first?

<details><summary>Solution</summary>

The waiter may wake and check the predicate, then wait again because HAL is still below the threshold or absent.

</details>

**2.** How many barrier parties are needed after adding a third feed?

<details><summary>Solution</summary>

Four, including main. Ensure enough executor workers exist for every feed and any already-blocked listener.

</details>

[Master syllabus](../README.md) · [Next lesson](../05_semaphores_and_rate_limiting/README.md)
