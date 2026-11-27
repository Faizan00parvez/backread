"""Original order reader and baseline probe."""
import json
import os
from pathlib import Path
import sqlite3
import sys

with sqlite3.connect(Path(os.environ["BACKREAD_STATE"]) / "orders.db") as db:
    if sys.argv[1] == "baseline":
        db.execute("CREATE TABLE orders (id INTEGER PRIMARY KEY, payload TEXT NOT NULL)")
        db.execute("INSERT INTO orders VALUES (16, ?)", (json.dumps({"total_cents": 1200}),))
        order_id, expected = 16, 1200
    else:
        order_id, expected = 17, 2450
    row = db.execute("SELECT payload FROM orders WHERE id = ?", (order_id,)).fetchone()
    payload = json.loads(row[0])
    print(row[0])
    if payload.get("total_cents") != expected:
        sys.exit(f"Order {order_id}: expected total_cents={expected}, got {payload.get('total_cents')!r}")
    print(f"Order {order_id} opened at {expected} cents")
