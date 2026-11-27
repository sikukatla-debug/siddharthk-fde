# 06 · Producer and consumer queues

Use a queue as the handoff between desks. FIFO follows arrival order, LIFO serves the newest pending item, and priority serves urgent work first.

## Run

From this folder, use Python 3.11 or newer:

```sh
python lesson.py
```

Sample output from one verified run (timings and scheduling may vary):

```text
FIFO: HAL entry -> TCS risk alert -> INFY entry
LIFO: INFY entry -> TCS risk alert -> HAL entry
Priority: TCS risk alert -> HAL entry -> INFY entry
```

## Follow the synchronization points

1. Load three entries before starting the worker so discipline alone determines the printed order.
2. A lower numeric priority wins. A sequence number orders ties and avoids comparing arbitrary payloads.
3. After every successful `get`, call `task_done` in `finally`, including for the stop item.
4. Wait for the worker result to surface failures before `queue.join()` confirms no unfinished work remains.

### Timeline

![Producer and consumer queues: Timeline](assets/timeline.svg)

<details><summary>Native Mermaid diagram</summary>

```mermaid
sequenceDiagram
    autonumber
    Producer->>Queue: put items
    Consumer->>Queue: get next item
    Consumer->>Queue: task done
    Consumer->>Queue: acknowledge stop
    Main->>Queue: join
```

</details>

### Synchronization

![Producer and consumer queues: Synchronization](assets/synchronization.svg)

<details><summary>Native Mermaid diagram</summary>

```mermaid
stateDiagram-v2
    state "Pending" as S0
    state "Dequeued" as S1
    state "Handled" as S2
    state "Acknowledged" as S3
    state "Drained" as S4
    [*] --> S0
    S0 --> S1
    S1 --> S2
    S2 --> S3
    S3 --> S4
    S4 --> [*]
```

</details>

### Architecture

![Producer and consumer queues: Architecture](assets/architecture.svg)

<details><summary>Native Mermaid diagram</summary>

```mermaid
flowchart TD
    n0["Producer"]
    n1["Bounded queue"]
    n2["Consumer"]
    n3["Completion counter"]
    n4["Main"]
    n0 --> n1
    n1 --> n2
    n2 --> n3
    n3 --> n4
```

</details>

## Common mistakes

A queued stop can overtake real work in LIFO or priority queues. One sentinel is needed per consumer. Continuous urgent arrivals can starve ordinary tickets. LIFO belongs on disposable or reviewable tasks, not a FIFO execution book.

## Try it

**1.** Why is the stop item inserted first for the LIFO example?

<details><summary>Solution</summary>

It must sit at the bottom so the newest real items are processed before shutdown.

</details>

**2.** Which two tickets tie in priority?

<details><summary>Solution</summary>

HAL and INFY both have priority 2. HAL's smaller sequence makes it first among them.

</details>

[Master syllabus](../README.md) · [Next lesson](../07_thread_local_and_context/README.md)
