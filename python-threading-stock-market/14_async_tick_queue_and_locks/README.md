# 14 · Async producers, consumers and thread locks

Two ticket handlers compete to spend INR 5,000. The feed hands off two HAL buys at INR 4,200 each. Only one fits.

## Run

From this folder, using Python 3.11 or newer:

```sh
python lesson.py
```

### Output from a verified run

```text
HAL tickets=2, filled=1, remaining cash=INR 800
```

## Walkthrough

1. A bounded `asyncio.Queue` connects the producer to two coroutine consumers. `await queue.put` applies backpressure when its single slot is occupied.
2. Each consumer awaits a ticket and hands the blocking ledger operation to a thread pool. The ledger uses one `threading.Lock` to check and debit cash together.
3. Each consumer calls `task_done()` in `finally`. Two stop markers let both exit. `TaskGroup` owns the worker lifetimes. `queue.join()` verifies all items were acknowledged.

![Async producers, consumers and thread locks diagram](assets/flow.svg)

<details><summary>Mermaid source</summary>

```mermaid
flowchart TD
    n0["Feed"]
    n1["One slot queue"]
    n2["Consumer A"]
    n3["Consumer B"]
    n4["Thread pool"]
    n5["Locked ledger"]
    n0 --> n1
    n1 --> n2
    n1 --> n3
    n2 --> n4
    n3 --> n4
    n4 --> n5
```

</details>

## Common pitfall

Use an `asyncio.Lock` for shared state accessed by cooperating tasks on one loop across await points. Use a thread lock for state shared by OS threads. Never hold a blocking thread lock across an `await` on the loop.

## Practice

1. Why send two stop markers?

   <details><summary>Solution</summary>

   Each consumer retrieves one and exits. Sending only one leaves the other waiting.

   </details>

2. Start with INR 8,400. What changes?

   <details><summary>Solution</summary>

   Both tickets can fill, leaving zero cash. Change the final expected tuple to `(2, 0)` when trying this variation.

   </details>

[Course syllabus](../README.md) · [Next lab](../15_python_exception_handling/README.md)
