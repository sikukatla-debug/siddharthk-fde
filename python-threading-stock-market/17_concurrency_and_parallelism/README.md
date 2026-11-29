# 17 · Concurrency versus parallelism on the same price windows

A single dealer can overlap two feed waits. Two separate interpreters can calculate different windows at the same time when CPU cores are available. This example measures both and verifies identical results.

## Run

From this folder with Python 3.11 or newer:

```sh
python lesson.py
```

## Follow the code

1. Compare a sequential await loop with tasks collected by `gather`. Each fake feed yields for 30 milliseconds.
2. Calculate squared price changes in ordinary Python. HAL contributes 5 per repetition and TCS contributes 10.
3. Submit the same windows to two spawned processes. Only serializable data crosses the boundary. The comparison includes startup and shutdown.

![Execution flow](assets/flow.svg)

<details><summary>Native Mermaid diagram</summary>

```mermaid
flowchart TD
    n0["Price windows"]
    n1["Async feed waits"]
    n2["Serial scoring"]
    n3["Process scoring"]
    n4["Compare checksums"]
    n0 --> n1
    n1 --> n2
    n1 --> n3
    n2 --> n4
    n3 --> n4
```

</details>

## One verified run

```text
Feed waits: serial 0.060s, overlapping 0.030s
CPU: serial 0.021s, process pool 0.089s
Matching scores: {'HAL': 200000, 'TCS': 400000}
```

## Common pitfall

A shorter runtime is not guaranteed. Tiny windows can cost more to dispatch than to calculate. Increasing task count alone does not make CPU work parallel on the event loop.

## Practice

1. Why do both feed requests complete in about one wait in the concurrent case?

   <details><summary>Solution</summary>

   Both coroutines suspend during the simulated wait, so the event loop can start the second before the first resumes.

   </details>

2. How would you investigate the crossover point for processes?

   <details><summary>Solution</summary>

   Increase repetitions, update the checksums, repeat on the same machine and compare several trials. Time a reused pool separately to isolate startup.

   </details>

[Course syllabus](../README.md)
