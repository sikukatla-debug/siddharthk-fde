# 16 · From an executor future to an awaited quote

What exactly are you awaiting? A blocking broker call runs in a thread. Its receipt records the eventual price or error. The event loop needs a bridge to observe that receipt.

## Run

From this folder with Python 3.11 or newer:

```sh
python lesson.py
```

## Follow the code

1. `pool.submit` starts or queues work immediately. Its `concurrent.futures.Future` is a thread-safe receipt.
2. Calling the async function `read_ticket` builds a coroutine object. `create_task` schedules it. Inside, `asyncio.wrap_future(receipt)` returns an awaitable future associated with the loop.
3. `await asyncio.gather(*tasks)` unpacks the task list and returns results in input order. Handling `LookupError` per ticket lets the other symbols succeed. Unexpected exceptions still surface.

![Execution flow](assets/flow.svg)

<details><summary>Native Mermaid diagram</summary>

```mermaid
flowchart TD
    n0["Submit call"]
    n1["Worker thread"]
    n2["Executor future"]
    n3["Wrapped asyncio future"]
    n4["Await in task"]
    n5["Gather rows"]
    n0 --> n1
    n1 --> n2
    n2 --> n3
    n3 --> n4
    n4 --> n5
```

</details>

## One verified run

```text
HAL: INR 4200
MISSING: No quote for MISSING
TCS: INR 3500
INFY: INR 1500
```

## Common pitfall

Do not call `.result()` on an unfinished executor future on the event-loop thread. Here the loop must open the gate that lets the workers finish.

## Practice

1. How could you avoid explicitly wrapping the executor future?

   <details><summary>Solution</summary>

   Use `await loop.run_in_executor(pool, broker_quote, symbol, opened)` after arranging for the gate to open. It already returns an asyncio future.

   </details>

2. Does creating four tasks create four threads?

   <details><summary>Solution</summary>

   No. These four tasks share the event loop. The separate executor has at most two worker threads.

   </details>

[Course syllabus](../README.md)
