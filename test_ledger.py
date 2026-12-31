"""Run with python -m unittest -v."""

import sqlite3
import unittest
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Barrier

from ledger import MAX_COINS, balance, deliver, initialize


class DeliveryTests(unittest.TestCase):
    def setUp(self) -> None:
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / "test.sqlite"
        initialize(self.path)

    def test_retry_after_reopening(self) -> None:
        self.assertTrue(deliver(self.path, "A", "nova", 500))
        initialize(self.path)
        self.assertFalse(deliver(self.path, "A", "nova", 500))
        self.assertEqual(balance(self.path, "nova"), 500)

    def test_simultaneous_deliveries(self) -> None:
        start = Barrier(2, timeout=5)

        def credit() -> bool:
            start.wait()
            return deliver(self.path, "A", "nova", 500)

        with ThreadPoolExecutor(max_workers=2) as pool:
            futures = [pool.submit(credit) for _ in range(2)]
            self.assertCountEqual([f.result() for f in futures], [True, False])
        self.assertEqual(balance(self.path, "nova"), 500)

    def test_same_pack_twice(self) -> None:
        for order in ("A", "B"):
            deliver(self.path, order, "nova", 500)
        self.assertEqual(balance(self.path, "nova"), 1000)

    def test_conflicting_replays(self) -> None:
        deliver(self.path, "A", "nova", 500)
        for player, amount in (("nova", 501), ("ash", 500)):
            with self.subTest(player=player), self.assertRaisesRegex(ValueError, "already used"):
                deliver(self.path, "A", player, amount)
        self.assertEqual(balance(self.path, "nova"), 500)
        self.assertEqual(balance(self.path, "ash"), 0)

    def test_failed_insert_can_be_retried(self) -> None:
        with closing(sqlite3.connect(self.path)) as db:
            db.execute("CREATE TRIGGER fail AFTER INSERT ON credits "
                       "BEGIN SELECT RAISE(FAIL, 'simulated failure'); END")
            with self.assertRaisesRegex(sqlite3.IntegrityError, "simulated failure"):
                deliver(self.path, "A", "nova", 500)
            self.assertEqual(balance(self.path, "nova"), 0)
            db.execute("DROP TRIGGER fail")
        self.assertTrue(deliver(self.path, "A", "nova", 500))

    def test_invalid_input_leaves_no_credit(self) -> None:
        for amount in (0, -1, True, MAX_COINS + 1):
            with self.subTest(amount=amount), self.assertRaises(ValueError):
                deliver(self.path, "A", "nova", amount)
        for key, player in ((" ", "nova"), ("A", "")):
            with self.subTest(key=key), self.assertRaises(ValueError):
                deliver(self.path, key, player, 1)
        self.assertEqual(balance(self.path, "nova"), 0)
