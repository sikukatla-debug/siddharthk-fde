# 18 · File I/O and memory on a tick replay

A replay needs a count and traded value. Keeping every CSV row alive until the end costs memory even though each row contributes to the totals only once.

## Run

From this folder with Python 3.11 or newer:

```sh
python lesson.py
```

## Follow the code

1. Create an isolated temporary CSV in a worker with `asyncio.to_thread`. The writer emits one row at a time.
2. In the first pass the reader materializes every row. In the second it reads at most 256 rows per batch and updates the same two totals.
3. `run_in_executor` keeps blocking file operations away from the event loop. One worker owns the file until the context manager closes it.
4. `tracemalloc` measures peak traced Python allocations per pass. Check equality of totals; timings and memory figures vary by machine.

![Execution flow](assets/flow.svg)

<details><summary>Native Mermaid diagram</summary>

```mermaid
flowchart TD
    n0["Temporary tick file"]
    n1["Reader worker"]
    n2["All rows"]
    n3["Fixed batches"]
    n4["Reconcile totals"]
    n0 --> n1
    n1 --> n2
    n1 --> n3
    n2 --> n4
    n3 --> n4
```

</details>

## One verified run

```text
All rows: 24000 ticks, traced peak 4376 KiB
Batches of 256: 24000 ticks, traced peak 97 KiB
Same traded value: INR 92,400,000
```

## Common pitfall

Offloading a whole-file read to a thread keeps the loop responsive but still allocates the whole file. Traced Python memory excludes some native memory and the OS file cache. `gc.collect()` here separates measurements; batching provides the memory bound.

## Practice

1. What happens if you raise the batch size to 2,048?

   <details><summary>Solution</summary>

   Expect a larger traced peak in the streaming pass; the row count and traded value must stay identical.

   </details>

2. Why avoid creating a task for each of the 24,000 rows?

   <details><summary>Solution</summary>

   Tasks and their inputs would remain allocated while waiting. A fixed-size batch bounds pending data and amortizes I/O overhead.

   </details>

[Course syllabus](../README.md)
