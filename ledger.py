"""Local coin delivery demo. Use a persistent SQLite file for retries."""

import sqlite3
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory

MAX_COINS = 2**63 - 1  # SQLite signed integer limit


def initialize(path: Path) -> None:
    """Create the receipt ledger. Each receipt is itself a credit."""
    with closing(sqlite3.connect(path)) as db:
        db.executescript("""
            CREATE TABLE IF NOT EXISTS credits (
                delivery_id TEXT PRIMARY KEY NOT NULL CHECK (length(trim(delivery_id)) > 0),
                player TEXT NOT NULL CHECK (length(trim(player)) > 0),
                coins INTEGER NOT NULL CHECK (coins > 0)
            ) STRICT;
            CREATE INDEX IF NOT EXISTS credits_player ON credits(player);
        """)


def deliver(path: Path, delivery_id: str, player: str, coins: int) -> bool:
    """Return True for a new credit, False for a replay. Reject conflicts with ValueError."""
    if any(not isinstance(key, str) or not key.strip() for key in (delivery_id, player)):
        raise ValueError("Provide a delivery ID and player")
    if type(coins) is not int or not 1 <= coins <= MAX_COINS:
        raise ValueError("Coins must be a positive 64-bit integer")

    with closing(sqlite3.connect(path, autocommit=False)) as db, db:
        result = db.execute(
            "INSERT INTO credits (delivery_id, player, coins) VALUES (?, ?, ?) "
            "ON CONFLICT(delivery_id) DO NOTHING",
            (delivery_id, player, coins),
        )
        if result.rowcount:
            return True
        original = db.execute(
            "SELECT player, coins FROM credits WHERE delivery_id = ?", (delivery_id,)
        ).fetchone()
        if original != (player, coins):
            raise ValueError("Delivery ID already used for a different reward")
        return False


def balance(path: Path, player: str) -> int:
    """Sum in Python so a large credit history cannot overflow SQLite SUM."""
    with closing(sqlite3.connect(path)) as db:
        rows = db.execute("SELECT coins FROM credits WHERE player = ?", (player,))
        return sum(row[0] for row in rows)


if __name__ == "__main__":
    with TemporaryDirectory() as folder:
        ledger = Path(folder) / "demo.sqlite"
        initialize(ledger)
        for order in ("A17", "A17", "B42"):
            status = "credited" if deliver(ledger, order, "nova", 500) else "replayed"
            print(f"{order}  {status}  {balance(ledger, 'nova'):>4} coins")
