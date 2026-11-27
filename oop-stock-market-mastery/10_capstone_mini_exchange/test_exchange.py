"""Offline regression scenarios for price, time, reservations and ownership."""

import unittest

from lesson import Exchange, Portfolio, RiskEngine, TradeTape


class BookTests(unittest.TestCase):
    def setUp(self) -> None:
        self.wallets = {
            "A": Portfolio(1000, 5),
            "B": Portfolio(1000, 5),
            "C": Portfolio(1000, 5),
        }
        self.book = Exchange("HAL", self.wallets, RiskEngine())
        self.tape = TradeTape()
        self.book.subscribe(self.tape)

    def tearDown(self) -> None:
        self.assertEqual(sum(w.cash for w in self.wallets.values()), 3000)
        self.assertEqual(sum(w.shares for w in self.wallets.values()), 15)
        for wallet in self.wallets.values():
            self.assertTrue(0 <= wallet.reserved_cash <= wallet.cash)
            self.assertTrue(0 <= wallet.reserved_shares <= wallet.shares)

    def test_price_then_time(self) -> None:
        self.book.submit("A", "sell", 110, 1)
        self.book.submit("B", "sell", 100, 1)
        self.book.submit("A", "sell", 100, 1)
        self.book.submit("C", "buy", 110, 2)
        self.assertEqual(
            [(f.seller, f.price) for f in self.tape.trades], [("B", 100), ("A", 100)]
        )
        self.assertEqual(self.wallets["C"].available_cash, 800)

    def test_sell_hits_best_bid_and_remainder_cancels(self) -> None:
        self.book.submit("A", "buy", 90, 2)
        best = self.book.submit("B", "buy", 100, 3)
        self.book.submit("C", "sell", 85, 1)
        self.assertEqual(self.tape.trades[0].buyer, "B")
        self.assertEqual(self.wallets["B"].reserved_cash, 200)
        self.book.cancel("B", best)
        self.assertEqual(self.wallets["B"].available_cash, 900)

    def test_prevent_double_reservation(self) -> None:
        self.book.submit("A", "buy", 500, 2)
        with self.assertRaises(ValueError):
            self.book.submit("A", "buy", 1, 1)
        self.assertEqual(len(self.book), 1)
        with self.assertRaises(ValueError):
            self.book.submit("B", "sell", 1000, 6)

    def test_self_cross_is_atomic(self) -> None:
        self.book.submit("A", "sell", 100, 1)
        self.book.submit("B", "sell", 110, 1)
        with self.assertRaises(ValueError):
            self.book.submit("B", "buy", 110, 2)
        self.assertFalse(self.tape.trades)
        self.assertEqual(len(self.book), 2)
        self.assertEqual(self.wallets["B"].reserved_cash, 0)

    def test_uncrossed_and_cancel_ownership(self) -> None:
        resting = self.book.submit("A", "sell", 100, 2)
        self.book.submit("B", "buy", 99, 1)
        with self.assertRaises(ValueError):
            self.book.cancel("B", resting)
        self.assertFalse(self.tape.trades)
        self.book.cancel("A", resting)
        self.assertEqual(self.wallets["A"].reserved_shares, 0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
