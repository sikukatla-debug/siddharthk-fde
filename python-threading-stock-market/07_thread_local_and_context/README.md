# 07 · Thread-local context

A correlation label ties logs to a single paper order. A pool reuses its workers, so yesterday's label must be cleared before the next request.

## Run

From this folder, use Python 3.11 or newer:

```sh
python lesson.py
```

Sample output from one verified run (timings and scheduling may vary):

```text
Independent traces: replay-HAL, replay-INFY
Reused worker starts clean
```

## Follow the synchronization points

1. `local()` supplies a separate attribute dictionary for each thread.
2. `request` saves the previous label before setting the new one. Nested risk checks can temporarily override it.
3. Two tasks meet at a barrier while their different labels are active. Each task then sees its own original label.
4. `finally` restores or deletes the label. The single-worker replay proves the next task starts clean.

### Timeline

![Thread-local context: Timeline](assets/timeline.svg)

<details><summary>Native Mermaid diagram</summary>

```mermaid
sequenceDiagram
    autonumber
    WorkerA->>LocalA: set HAL label
    WorkerB->>LocalB: set INFY label
    WorkerA->>LocalA: override for risk
    WorkerA->>LocalA: restore then clear
```

</details>

### Synchronization

![Thread-local context: Synchronization](assets/synchronization.svg)

<details><summary>Native Mermaid diagram</summary>

```mermaid
stateDiagram-v2
    state "Empty" as S0
    state "Request label" as S1
    state "Nested label" as S2
    state "Restored" as S3
    state "Cleared" as S4
    [*] --> S0
    S0 --> S1
    S1 --> S2
    S2 --> S3
    S3 --> S4
    S4 --> [*]
```

</details>

### Architecture

![Thread-local context: Architecture](assets/architecture.svg)

<details><summary>Native Mermaid diagram</summary>

```mermaid
flowchart TD
    n0["Pool"]
    n1["Worker A"]
    n2["Worker B"]
    n3["Local A"]
    n4["Local B"]
    n0 --> n1
    n0 --> n2
    n1 --> n3
    n2 --> n4
```

</details>

## Common mistakes

Thread-local means worker-local, not task-local. Pass context explicitly when queuing work on another thread. For coroutines sharing a thread, consider `contextvars`.

## Try it

**1.** Raise `ValueError` inside `with request('demo')`. Does the label leak?

<details><summary>Solution</summary>

The context manager's finally block still restores the outer label or removes the attribute.

</details>

**2.** Does starting a new thread automatically copy the current label?

<details><summary>Solution</summary>

No. Put the label in the work item, and install it in the receiving worker's context.

</details>

[Master syllabus](../README.md) · [Next lesson](../08_thread_pool_executor/README.md)
