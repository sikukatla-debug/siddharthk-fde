# 05 · Semaphores and rate limits

A broker may allow two open connections but only twenty request starts per second on average. Slots count concurrent work. Tokens budget starts over time.

## Run

From this folder, use Python 3.11 or newer:

```sh
python lesson.py
```

Sample output from one verified run (timings and scheduling may vary):

```text
Bounded semaphore caught an extra release
4 replies; peak active=2; configured rate=20/s, burst=1
```

## Follow the synchronization points

1. A bounded semaphore wraps each request, limiting workers in the protected region.
2. Inside the bucket lock, refill from elapsed monotonic time, clamp to capacity, and consume one token if available.
3. Release the bucket lock before sleeping. Waking workers recalculate because another worker may have consumed the token.
4. Capacity one prevents an initial burst. The demo checks the span of four admissions and separately counts simultaneous calls.

### Timeline

![Semaphores and rate limits: Timeline](assets/timeline.svg)

<details><summary>Native Mermaid diagram</summary>

```mermaid
sequenceDiagram
    autonumber
    Worker->>Slots: acquire permit
    Worker->>Bucket: refill and try token
    Bucket->>Worker: admit or timed sleep
    Worker->>Broker: paper request
    Worker->>Slots: release permit
```

</details>

### Synchronization

![Semaphores and rate limits: Synchronization](assets/synchronization.svg)

<details><summary>Native Mermaid diagram</summary>

```mermaid
stateDiagram-v2
    state "Queued" as S0
    state "Slot held" as S1
    state "Token granted" as S2
    state "Request active" as S3
    state "Slot released" as S4
    [*] --> S0
    S0 --> S1
    S1 --> S2
    S2 --> S3
    S3 --> S4
    S4 --> [*]
```

</details>

### Architecture

![Semaphores and rate limits: Architecture](assets/architecture.svg)

<details><summary>Native Mermaid diagram</summary>

```mermaid
flowchart TD
    n0["Watchlist"]
    n1["Connection slots"]
    n2["Token bucket"]
    n3["Paper API"]
    n0 --> n1
    n1 --> n2
    n2 --> n3
```

</details>

## Common mistakes

A semaphore cannot enforce a per-second budget. A bucket with capacity greater than one allows bursts. Holding a slot during a token wait is simple but can reduce utilization.

## Try it

**1.** At 20 requests/s and burst one, how far apart are the first and fourth admissions at minimum?

<details><summary>Solution</summary>

Roughly 150 milliseconds: three gaps of 50 ms.

</details>

**2.** What happens after releasing a full bounded semaphore?

<details><summary>Solution</summary>

It raises `ValueError`. Ordinary `Semaphore` permits over-release and can silently inflate capacity.

</details>

[Master syllabus](../README.md) · [Next lesson](../06_producer_consumer_queues/README.md)
