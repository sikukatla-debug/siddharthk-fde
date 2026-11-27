"""Observe a named feed worker and an intentionally failing alert worker."""

import threading as th


def main() -> None:
    release = th.Event()
    failures: list[str] = []

    def feed() -> None:
        if not release.wait(2):
            raise TimeoutError("Market-open signal missing")
        print(f"{th.current_thread().name}: HAL 4200")

    def broken_alert() -> None:
        raise ValueError("Invalid paper alert")

    def capture(args: th.ExceptHookArgs) -> None:
        # Keep only a summary; saving the exception object can retain a traceback.
        failures.append(f"{args.thread.name}: {args.exc_type.__name__}")

    previous = th.excepthook
    try:
        th.excepthook = capture
        worker = th.Thread(target=feed, name="feed-HAL", daemon=False)
        alert = th.Thread(target=broken_alert, name="alert-preview", daemon=True)
        worker.start()
        print(f"Started: {worker.ident is not None}; daemon={worker.daemon}")
        release.set()
        worker.join(3)
        alert.start()
        alert.join(3)
        assert not worker.is_alive() and not alert.is_alive()
        assert failures == ["alert-preview: ValueError"]
        print("Caught by hook:", failures[0])
    finally:
        release.set()
        th.excepthook = previous


if __name__ == "__main__":
    main()
