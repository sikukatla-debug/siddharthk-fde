# Machine status checker

A stopped belt and a silent press need different responses. The belt can report that it stopped. For the press, all the dashboard knows is that its reply missed the deadline.

## Run it

From this folder, with Python 3.8 or newer:

```sh
python checker.py
python -m unittest -v
```

The program uses only the Python standard library. Each run shows the elapsed time followed by the machine statuses. Expected status rows:

```text
  Pump-12   running
  Belt-07   stopped
  Press-03  timeout
  Fan-02    running
```

## Where the time goes

The simulated waits are 120, 180, 300 and 80 milliseconds. The press would reply after 900 ms, but the checker gives it only 300 ms. One worker waits about 680 ms in total. With three workers, the fan starts when the pump finishes, so the whole refresh can finish in about 300 ms. Actual times depend on scheduling.

Change the press delay in `FLEET` from 900 to 250 and rerun. Its reported status should change from `timeout` to `running`. This is a local timing simulation with no network or hardware dependencies.
