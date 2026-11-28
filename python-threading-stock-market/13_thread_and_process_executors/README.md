# 13 · Thread and process executors from asyncio

A blocking quote client and a CPU-heavy backtest can both sit behind an async interface. Their workers do different jobs.

## Run

From this folder, using Python 3.11 or newer:

```sh
python lesson.py
```

### Output from a verified run

```text
Thread pool quotes: [4200, 1500]
Process pool squared tick moves: [5, 9]
```

## Walkthrough

1. Get the current event loop inside `main`. `run_in_executor` submits a regular callable and returns an awaitable future.
2. The thread pool runs two simulated blocking broker calls. `gather` collects their prices while the event loop remains available.
3. The process pool runs a pure-Python score in separate interpreters. The module-level function, serializable tuple and main guard support the `spawn` start method.

![Thread and process executors from asyncio diagram](assets/flow.svg)

<details><summary>Mermaid source</summary>

```mermaid
flowchart TD
    n0["Event loop"]
    n1["Thread pool"]
    n2["Process pool"]
    n3["Blocking quotes"]
    n4["CPU scores"]
    n5["Await futures"]
    n0 --> n1
    n0 --> n2
    n1 --> n3
    n2 --> n4
    n3 --> n5
    n4 --> n5
```

</details>

## Common pitfall

For a single blocking I/O call, `await asyncio.to_thread(blocking_quote, "HAL")` is a shorter option. Process startup can outweigh this tiny calculation; see module 09 for measured comparisons.

## Practice

1. Why pass `blocking_quote, symbol` instead of `blocking_quote(symbol)`?

   <details><summary>Solution</summary>

   The former lets the worker call it. The latter calls it immediately on the event-loop thread.

   </details>

2. What gives HAL a score of five?

   <details><summary>Solution</summary>

   The two changes are +2 and −1. The example sums their squares, 4 + 1.

   </details>

[Course syllabus](../README.md) · [Next lab](../14_async_tick_queue_and_locks/README.md)
