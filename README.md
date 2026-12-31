![whiteteachi under a moonlit mountain sky](./night.svg)

## Web development for gaming communities

I've worked with [Tebex by Overwolf](https://www.tebex.io/community). I’m especially interested in the gap between a player clicking **Buy** and their reward showing up in-game.

### [Coin Ledger](./ledger.py) · Python & SQLite

What happens if the server credits a player 500 coins, then disconnects before it can confirm delivery?

In this local demo, the receipt **is** the credit. Each delivery ID gets one row in SQLite, so a retry can’t increase the balance. Buying the same pack again still works.

```text
A17  credited   500 coins
A17  replayed   500 coins
B42  credited  1000 coins
```

[Read the code](./ledger.py) · [Explore the six tests](./test_ledger.py)

<details>
<summary>Run the demo locally</summary>

Use Python 3.12+ with SQLite 3.37+ from the repository root. The demo uses a temporary database and runs offline.

```sh
python ledger.py
python -m unittest -v
```

</details>
