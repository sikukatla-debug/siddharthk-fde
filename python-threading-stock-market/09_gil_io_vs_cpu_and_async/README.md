# 09 · GIL, I/O, CPUs and asyncio

One price poll spends most of its life waiting. A pure-Python indicator loop spends its life computing. Benchmark both before choosing an execution model.

## Run

From this folder, use Python 3.11 or newer:

```sh
python lesson.py
```

Sample output from one verified run (timings and scheduling may vary):

```text
I/O wait
serial     0.201s  checksum=28
threads    0.051s  checksum=28
processes  0.182s  checksum=28
asyncio    0.051s  checksum=28
CPU loop
serial     0.051s  checksum=2634275
threads    0.040s  checksum=2634275
processes  0.134s  checksum=2634275
asyncio    0.037s  checksum=2634275
```

## Follow the synchronization points

1. Run eight identical jobs through serial, four threads, four spawned processes and four async slots. Every mode must match the serial results.
2. During blocking I/O on standard GIL-enabled CPython, another thread can run. Threads share one process and simple data structures.
3. For pure-Python bytecode, one thread at a time holds that interpreter's GIL. Separate processes can run on separate cores but pay startup and data-transfer costs.
4. `asyncio.sleep` yields control. A CPU loop with no `await` blocks the event loop. Elapsed times include pool startup and shutdown.

### Timeline

![GIL, I/O, CPUs and asyncio: Timeline](assets/timeline.svg)

<details><summary>Native Mermaid diagram</summary>

```mermaid
sequenceDiagram
    autonumber
    Driver->>Timer: start clock
    Driver->>Runner: run eight jobs
    Runner->>Driver: return results
    Driver->>Timer: record elapsed
    Driver->>Oracle: compare checksum
```

</details>

### Synchronization

![GIL, I/O, CPUs and asyncio: Synchronization](assets/synchronization.svg)

<details><summary>Native Mermaid diagram</summary>

```mermaid
stateDiagram-v2
    state "Prepare" as S0
    state "Measure" as S1
    state "Execute batch" as S2
    state "Check equality" as S3
    state "Report" as S4
    [*] --> S0
    S0 --> S1
    S1 --> S2
    S2 --> S3
    S3 --> S4
    S4 --> [*]
```

</details>

### Architecture

![GIL, I/O, CPUs and asyncio: Architecture](assets/architecture.svg)

<details><summary>Native Mermaid diagram</summary>

```mermaid
flowchart TD
    n0["Benchmark"]
    n1["Serial"]
    n2["Thread pool"]
    n3["Process pool"]
    n4["Event loop"]
    n0 --> n1
    n0 --> n2
    n0 --> n3
    n0 --> n4
```

</details>

## Common mistakes

These short synthetic timings are machine-dependent. Native libraries can release the GIL and free-threaded builds differ. Threads, process pools and asyncio offer no hard real-time latency guarantee.

## Try it

**1.** Why can processes lose the CPU benchmark even with multiple cores?

<details><summary>Solution</summary>

Spawning workers can cost more than eight short computations. Increase the loop count and repeat several times.

</details>

**2.** What if `asyncio.sleep` becomes `time.sleep` inside the coroutine?

<details><summary>Solution</summary>

The event-loop thread blocks, so the waits no longer overlap.

</details>

[Master syllabus](../README.md) · [Next lesson](../10_capstone_realtime_trading_engine/README.md)
