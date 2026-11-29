# Python threads at a paper trading desk

Build a desk that receives stock ticks, approves orders, respects a broker's request budget and shuts down with every rupee accounted for. Each lesson runs independently with fictional quotes and standard-library Python. No network, credentials or broker account is needed to run the course.

## Setup

```sh
git clone https://github.com/sikukatla-debug/siddharthk-fde.git
cd siddharthk-fde/python-threading-stock-market
python 01_threads_and_lifecycles/lesson.py
```

Use Python 3.11 or newer. On Windows, substitute `py -3.11` for `python`. Read the timeline and predict an outcome before running each demo. Worker schedules and benchmark timings can change; checks use financial or synchronization invariants instead of a single preferred schedule.

## Syllabus

| Lesson | Question to answer |
|---|---|
| [01 · Threads and lifecycles](01_threads_and_lifecycles/README.md) | Who starts a feed, catches its failures and waits for it to finish? |
| [02 · Race conditions and locks](02_race_conditions_and_locks/README.md) | How can two orders be accepted when cash covers one? |
| [03 · RLock and deadlocks](03_rlock_and_deadlocks/README.md) | Why do opposite-direction transfers freeze? |
| [04 · Events, conditions and barriers](04_condition_events_and_barriers/README.md) | When are all feeds ready, and when should an alert wake? |
| [05 · Semaphores and rate limits](05_semaphores_and_rate_limiting/README.md) | How do we cap simultaneous requests and their start rate? |
| [06 · Producer and consumer queues](06_producer_consumer_queues/README.md) | Which ticket is served next, and how do we prove the queue drained? |
| [07 · Thread-local context](07_thread_local_and_context/README.md) | How can a request label survive nested work without leaking to the next task? |
| [08 · ThreadPoolExecutor](08_thread_pool_executor/README.md) | Which requests can still be cancelled after a timeout? |
| [09 · GIL, I/O, CPUs and asyncio](09_gil_io_vs_cpu_and_async/README.md) | Which model helps a price poll versus a CPU-heavy indicator? |
| [10 · Real-time paper trading engine](10_capstone_realtime_trading_engine/README.md) | Can every ticket and every reservation be reconciled after shutdown? |

## Async extension labs

Continue here after the ten core threading labs. The first two introduce async syntax; the remaining labs apply it to workers, shared cash and failures.

| Lab | Learning checkpoint |
|---|---|
| [11 · Async functions and the event loop](11_async_functions_and_event_loop/README.md) | Trace a coroutine from creation to completion. |
| [12 · Tasks, gather and partial failures](12_tasks_gather_and_exceptions/README.md) | Keep good quotes when one feed fails. |
| [13 · Thread and process executors from asyncio](13_thread_and_process_executors/README.md) | Run blocking calls and CPU work outside the loop. |
| [14 · Async producers, consumers and thread locks](14_async_tick_queue_and_locks/README.md) | Protect cash across two concurrent consumers. |
| [15 · Python exceptions, timeouts and cancellation](15_python_exception_handling/README.md) | Handle invalid input, timeouts and cancellation. |

## Applied concurrency labs

- [16 · From an executor future to an awaited quote](16_executor_futures_to_await/README.md)
- [17 · Concurrency versus parallelism on the same price windows](17_concurrency_and_parallelism/README.md)
- [18 · File I/O and memory on a tick replay](18_async_file_io_and_memory/README.md)

## Choose a primitive

| Need | Use | Check |
|---|---|---|
| Start or stop a worker cooperatively | Thread + Event + join | Thread has exited; join timeout alone proves nothing |
| Protect cash and shares together | Lock | Check and mutate under one lock |
| Same thread enters a protected operation twice | RLock | A consistent order is still needed across accounts |
| Wake only when market data satisfies a predicate | Condition.wait_for | Read, write and notify under the same condition lock |
| Wait for every feed to warm up | Barrier | Party count, pool size and timeout agree |
| Cap simultaneous broker requests | BoundedSemaphore | A permit is released exactly once |
| Allow adjustable permits | Semaphore | Over-release can raise capacity silently |
| Pace average request starts | Token bucket + monotonic clock | Set an explicit burst capacity |
| Hand work to another thread | Queue, LifoQueue, PriorityQueue | Bound backlog; acknowledge each retrieved item |
| Attach metadata to a worker | threading.local | Restore or clear when returning it to a pool |
| Collect independent I/O tasks | ThreadPoolExecutor + futures | Bound I/O and collect worker exceptions |
| Compute pure-Python indicators | ProcessPoolExecutor | Measure startup, serialization and CPU availability |
| Overlap many cooperative waits | asyncio | Avoid blocking the event loop |

## Final architecture

![Paper trading engine](assets/architecture.svg)

```mermaid
flowchart TD
    n0["HAL and TCS feed"]
    n1["Tick queue"]
    n2["INFY and RELIANCE feed"]
    n3["Risk worker"]
    n4["Priority queue"]
    n5["Dispatcher"]
    n6["Review desk"]
    n7["Ledger"]
    n0 --> n1
    n2 --> n1
    n1 --> n3
    n3 --> n4
    n4 --> n5
    n5 --> n6
    n5 --> n7
    n3 --> n7
```

```sh
python 10_capstone_realtime_trading_engine/lesson.py
python 10_capstone_realtime_trading_engine/test_engine.py
```

The final scenario buys one HAL at INR 4,200 and one INFY at INR 1,500. Risk rejects TCS and the simulated reviewer declines RELIANCE. From INR 10,000, the ledger must finish at INR 4,300 with no outstanding reservation. These short replays teach concurrency design; they do not benchmark exchange latency or model an actual broker's trading rules.
