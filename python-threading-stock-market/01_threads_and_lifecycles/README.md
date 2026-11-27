# 01 · Threads and lifecycles

Think of a feed worker as a second clerk. The main desk opens the session, the worker prints a quote, and the desk waits for both workers before closing.

## Run

From this folder, use Python 3.11 or newer:

```sh
python lesson.py
```

Sample output from one verified run (timings and scheduling may vary):

```text
Started: True; daemon=False
feed-HAL: HAL 4200
Caught by hook: alert-preview: ValueError
```

## Follow the synchronization points

1. Constructing `Thread` creates a handle. `start()` schedules its target on another thread; calling `run()` directly executes on the caller.
2. The named feed blocks at `release.wait(2)`. Main reads `ident` after starting it, then calls `set()`.
3. `join(3)` waits for completion. Check `is_alive()` afterward because join does not return a timeout flag.
4. The failing daemon invokes `threading.excepthook`. The demo records a summary and restores the process-wide hook in `finally`.

### Timeline

![Threads and lifecycles: Timeline](assets/timeline.svg)

<details><summary>Native Mermaid diagram</summary>

```mermaid
sequenceDiagram
    autonumber
    Main->>Feed: start named worker
    Feed->>Main: ready to wait
    Main->>Feed: set market event
    Feed->>Main: join completes
    Alert->>Hook: report ValueError
```

</details>

### Synchronization

![Threads and lifecycles: Synchronization](assets/synchronization.svg)

<details><summary>Native Mermaid diagram</summary>

```mermaid
stateDiagram-v2
    state "Created" as S0
    state "Started" as S1
    state "Waiting" as S2
    state "Running" as S3
    state "Finished" as S4
    state "Joined" as S5
    [*] --> S0
    S0 --> S1
    S1 --> S2
    S2 --> S3
    S3 --> S4
    S4 --> S5
    S5 --> [*]
```

</details>

### Architecture

![Threads and lifecycles: Architecture](assets/architecture.svg)

<details><summary>Native Mermaid diagram</summary>

```mermaid
flowchart TD
    n0["Main"]
    n1["Feed"]
    n2["Alert"]
    n3["Hook"]
    n0 --> n1
    n0 --> n2
    n2 --> n3
```

</details>

## Common mistakes

A daemon may be abandoned when non-daemon threads exit. Keep settlement workers non-daemon, signal them and join them. `join()` does not propagate the target's exception. Thread IDs can be reused.

## Try it

**1.** What happens if you call `start()` twice on one thread?

<details><summary>Solution</summary>

Python raises `RuntimeError`. Construct a fresh thread for the next session.

</details>

**2.** Why is the intentionally failing worker joined even though it is a daemon?

<details><summary>Solution</summary>

Joining lets the demo verify its exception before shutdown. Daemon status alone promises no cleanup.

</details>

[Master syllabus](../README.md) · [Next lesson](../02_race_conditions_and_locks/README.md)
