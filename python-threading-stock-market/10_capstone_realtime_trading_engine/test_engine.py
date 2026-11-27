"""Regression cases for the paper engine. No broker or network is used."""

import unittest
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier

from lesson import Ledger, Tick, simulate


class EngineTests(unittest.TestCase):
    def test_competing_orders_cannot_double_spend(self) -> None:
        book = Ledger(5000)
        gate = Barrier(2, timeout=3)

        def reserve(number: int) -> bool:
            gate.wait()
            return book.reserve(Tick(number, "HAL", 4200, 1, 1))

        with ThreadPoolExecutor(2) as pool:
            self.assertEqual(sum(pool.map(reserve, (1, 2))), 1)
        self.assertEqual(sum(book.reserved.values()), 4200)

    def test_decline_releases_cash_and_fill_cannot_repeat(self) -> None:
        book = Ledger(4200)
        first = Tick(1, "HAL", 4200, 1, 1)
        self.assertTrue(book.reserve(first))
        self.assertFalse(book.reserve(first))
        book.settle(first, False)
        self.assertEqual(book.cash, 4200)
        second = Tick(2, "TCS", 3500, 1, 1)
        self.assertTrue(book.reserve(second))
        book.settle(second, True)
        self.assertFalse(book.reserve(second))
        self.assertEqual(book.cash, 700)

    def test_multiple_replays_reconcile(self) -> None:
        for _ in range(5):
            book, events, times = simulate()
            self.assertEqual(len(events), 4)
            self.assertEqual(book.cash, 4300)
            self.assertEqual(book.reserved, {})
            self.assertEqual(len(times), 2)


if __name__ == "__main__":
    unittest.main(verbosity=2)
