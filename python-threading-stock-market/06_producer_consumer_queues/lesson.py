"""Queue policy changes who receives service next."""

from concurrent.futures import ThreadPoolExecutor
from queue import LifoQueue, PriorityQueue, Queue


def drain(work: Queue[tuple[int, int, str]], stop: tuple[int, int, str]) -> list[str]:
    seen: list[str] = []

    def consume() -> None:
        while True:
            item = work.get(timeout=2)
            try:
                if item == stop:
                    return
                seen.append(item[2])
            finally:
                work.task_done()  # The sentinel counts as an enqueued item too.

    with ThreadPoolExecutor(1) as pool:
        worker = pool.submit(consume)
        worker.result(timeout=3)
        work.join()
    return seen


def main() -> None:
    tasks = [(2, 0, "HAL entry"), (0, 1, "TCS risk alert"), (2, 2, "INFY entry")]
    stop = (99, 3, "STOP")
    for queue, name, expected in (
        (Queue(maxsize=4), "FIFO", [0, 1, 2]),
        (LifoQueue(maxsize=4), "LIFO", [2, 1, 0]),
        (PriorityQueue(maxsize=4), "Priority", [1, 0, 2]),
    ):
        # Preload to make service order observable. LIFO needs the sentinel at the bottom.
        items = [stop, *tasks] if name == "LIFO" else [*tasks, stop]
        for item in items:
            queue.put(item, timeout=1)
        seen = drain(queue, stop)
        print(f"{name}: " + " -> ".join(seen))
        assert seen == [tasks[i][2] for i in expected]


if __name__ == "__main__":
    main()
