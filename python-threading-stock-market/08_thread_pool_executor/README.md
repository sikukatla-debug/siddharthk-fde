# 08 · ThreadPoolExecutor

A watchlist desk sends several independent quote requests. Futures represent their eventual results and let the desk decide how long it will wait.

## Run

From this folder, use Python 3.11 or newer:

```sh
python lesson.py
```

Sample output from one verified run (timings and scheduling may vary):

```text
Map order: [('HAL', 4200), ('INFY', 1500), ('TCS', 3500)]
All completion-order results collected: 3
Caller timed out; pending request cancelled
stopped at checkpoint
```

## Follow the synchronization points

1. `map` returns results in input order. `submit` returns one future per request.
2. `as_completed` yields finished futures, allowing early results through even if the first request is slow.
3. A one-worker pool parks one running task behind an event and leaves the next future pending.
4. `result(timeout=…)` expires the caller's wait. Cancel the pending future, signal the running task to finish, then let the executor join its workers.

### Timeline

![ThreadPoolExecutor: Timeline](assets/timeline.svg)

<details><summary>Native Mermaid diagram</summary>

```mermaid
sequenceDiagram
    autonumber
    Main->>Pool: submit tasks
    Pool->>Worker: start first
    Main->>Future: result times out
    Main->>Future: cancel pending
    Main->>Worker: signal release
```

</details>

### Synchronization

![ThreadPoolExecutor: Synchronization](assets/synchronization.svg)

<details><summary>Native Mermaid diagram</summary>

```mermaid
stateDiagram-v2
    state "Submitted" as S0
    state "Pending" as S1
    state "Running" as S2
    state "Completed" as S3
    state "Collected" as S4
    [*] --> S0
    S0 --> S1
    S1 --> S2
    S2 --> S3
    S3 --> S4
    S4 --> [*]
```

</details>

### Architecture

![ThreadPoolExecutor: Architecture](assets/architecture.svg)

<details><summary>Native Mermaid diagram</summary>

```mermaid
flowchart TD
    n0["Watchlist"]
    n1["Executor"]
    n2["Running worker"]
    n3["Pending future"]
    n4["Result collector"]
    n0 --> n1
    n1 --> n2
    n1 --> n3
    n2 --> n4
```

</details>

## Common mistakes

A future timeout does not stop network I/O. Give actual broker calls transport deadlines. Waiting on another future in the same saturated pool can deadlock.

## Try it

**1.** Which API lets you process the fastest quote immediately?

<details><summary>Solution</summary>

Iterate over `as_completed` and call `result()` on the yielded future.

</details>

**2.** What does `cancel()` return for the task that already set `started`?

<details><summary>Solution</summary>

False. It is running; the demo releases it through a cooperative event.

</details>

[Master syllabus](../README.md) · [Next lesson](../09_gil_io_vs_cpu_and_async/README.md)
