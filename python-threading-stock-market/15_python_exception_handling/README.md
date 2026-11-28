# 15 · Python exceptions, timeouts and cancellation

A malformed quantity, an unknown symbol and a deadline need different responses. Label the failure where it occurs and release resources on every exit path.

## Run

From this folder, using Python 3.11 or newer:

```sh
python lesson.py
```

### Output from a verified run

```text
Paper estimate: INR 8400
Rejected quantity: two
Unavailable: UNKNOWN
Quote expired; connection released
Caller confirmed cancellation
```

## Walkthrough

1. `try` parses and validates a quantity, then reads its price. Two narrow `except` handlers distinguish input errors from missing data. `else` prints an estimate only after both operations succeed.
2. `raise FeedUnavailable(symbol) from cause` gives the caller a domain-specific error and preserves the original `KeyError` for debugging.
3. `asyncio.timeout` bounds the feed wait. The feed runs its `finally` block; outside the timeout block the caller catches `TimeoutError`.
4. In the final example an event confirms the worker has started. The caller requests cancellation, awaits the task and observes `CancelledError`.

![Python exceptions, timeouts and cancellation diagram](assets/flow.svg)

<details><summary>Mermaid source</summary>

```mermaid
flowchart TD
    n0["Read ticket"]
    n1["Valid estimate"]
    n2["Input error"]
    n3["Feed unavailable"]
    n4["Feed wait"]
    n5["Deadline"]
    n6["Caller cancels"]
    n7["Release resource"]
    n0 --> n1
    n0 --> n2
    n0 --> n3
    n4 --> n5
    n4 --> n6
    n5 --> n7
    n6 --> n7
```

</details>

## Common pitfall

Keep `try` blocks small. Catch only failures you can handle. A worker that catches `CancelledError` for cleanup should generally re-raise it so the caller sees the cancellation.

## Practice

1. What is the difference between `else` and `finally` here?

   <details><summary>Solution</summary>

   `else` runs when the try block succeeds. `finally` also runs when the operation raises or is cancelled.

   </details>

2. How can you tell the unavailable feed began with a missing dictionary key?

   <details><summary>Solution</summary>

   Inspect `error.__cause__` or the chained traceback. The lesson asserts that the cause is a `KeyError`.

   </details>

[Course syllabus](../README.md)
