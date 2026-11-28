# 12 · Tasks, gather and partial failures

A watchlist containing one missing ticker can still produce two useful prices. Decide whether a missing quote belongs in a result row or should interrupt the caller.

## Run

From this folder, using Python 3.11 or newer:

```sh
python lesson.py
```

### Output from a verified run

```text
HAL: INR 4200
UNKNOWN: unavailable (LookupError)
TCS: INR 3500
Batch raised: No replay data for UNKNOWN
```

## Walkthrough

1. Start one named task per symbol. Keep the references so the caller can collect their outcomes.
2. `await asyncio.gather(*tasks, return_exceptions=True)` returns a list aligned with the original symbols. Successful items are prices; failed items are exception objects.
3. In the second batch the default `gather` propagates `LookupError`. Its sibling is still waiting on an event. The `finally` block opens the gate and awaits that sibling.

![Tasks, gather and partial failures diagram](assets/flow.svg)

<details><summary>Mermaid source</summary>

```mermaid
flowchart TD
    n0["Watchlist"]
    n1["HAL task"]
    n2["Missing ticker task"]
    n3["TCS task"]
    n4["Gather results"]
    n0 --> n1
    n0 --> n2
    n0 --> n3
    n1 --> n4
    n2 --> n4
    n3 --> n4
```

</details>

## Common pitfall

The argument is `return_exceptions=True` (plural). A price of zero would hide the difference between missing data and a valid numeric result.

## Practice

1. What happens if TCS finishes before HAL?

   <details><summary>Solution</summary>

   The returned list still puts HAL first. Completion order and result order are different.

   </details>

2. When would you choose `TaskGroup` instead?

   <details><summary>Solution</summary>

   Use it when the tasks form one operation and a non-cancellation failure should cancel remaining siblings and surface the errors at group exit.

   </details>

[Course syllabus](../README.md) · [Next lab](../13_thread_and_process_executors/README.md)
