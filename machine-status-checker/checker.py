"""Compare two ways of polling a small fleet with simulated reply times."""

from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from time import perf_counter, sleep


@dataclass(frozen=True)
class Machine:
    name: str
    reply_ms: int
    state: str


FLEET = (
    Machine("Pump-12", 120, "running"),
    Machine("Belt-07", 180, "stopped"),
    Machine("Press-03", 900, "running"),
    Machine("Fan-02", 80, "running"),
)
TIMEOUT_MS = 300


def check(machine):
    sleep(min(machine.reply_ms, TIMEOUT_MS) / 1000)
    if machine.reply_ms > TIMEOUT_MS:
        return "timeout"
    return machine.state


def poll(machines, workers):
    if workers == 1:
        return [check(machine) for machine in machines]
    with ThreadPoolExecutor(max_workers=workers) as pool:
        return list(pool.map(check, machines))


def main():
    for workers in (1, 3):
        started = perf_counter()
        states = poll(FLEET, workers)
        elapsed = perf_counter() - started
        print(f"Workers: {workers} | refresh: {elapsed:.3f}s")
        for machine, state in zip(FLEET, states):
            print(f"  {machine.name:<9} {state}")


if __name__ == "__main__":
    main()
