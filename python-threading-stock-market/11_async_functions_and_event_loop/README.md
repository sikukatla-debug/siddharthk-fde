# 11 · Async functions and the event loop

Think of one dealer checking two feeds. While one feed is waiting for a reply, the dealer can work on the other.

## Run

From this folder, using Python 3.11 or newer:

```sh
python lesson.py
```

### Output from a verified run

```text
HAL quote: INR 4200
Overlapping requests: TCS started -> HAL started -> TCS returned -> HAL returned
```

Ready-task ordering can vary; the example checks that both feeds start before either returns.

## Walkthrough

1. `async def` defines a coroutine function. Calling it creates a coroutine object. The empty event list proves its body has not run yet.
2. `await request` drives the coroutine and gives its integer result back to the caller. Two consecutive awaits by themselves are sequential.
3. `create_task` schedules HAL on the running loop. The caller then awaits TCS. Each `asyncio.sleep` yields so both requests can start before either finishes. `asyncio.run` manages the loop at the script boundary.

![Async functions and the event loop diagram](assets/flow.svg)

<details><summary>Mermaid source</summary>

```mermaid
flowchart TD
    n0["Loop starts"]
    n1["Schedule HAL"]
    n2["Await TCS"]
    n3["Yield for feed"]
    n4["Resume ready tasks"]
    n0 --> n1
    n0 --> n2
    n1 --> n3
    n2 --> n3
    n3 --> n4
```

</details>

## Common pitfall

Using `time.sleep` inside an async function blocks the event-loop thread. A long CPU loop without an await has the same problem.

## Practice

1. What if you remove `await` from `price = await request`?

   <details><summary>Solution</summary>

   You store a coroutine object instead of the price. If it is never consumed, Python can warn that it was never awaited.

   </details>

2. How would you run the two feeds sequentially?

   <details><summary>Solution</summary>

   Await `fetch_quote("HAL", events)` first and then await TCS. HAL must finish before TCS starts.

   </details>

[Course syllabus](../README.md) · [Next lab](../12_tasks_gather_and_exceptions/README.md)
