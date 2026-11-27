import json
import os
from pathlib import Path
import sqlite3
import sys

payload = {"amount": {"minor": 2450, "currency": "USD"}}
if sys.argv[1] == "dual":
    payload["total_cents"] = payload["amount"]["minor"]
with sqlite3.connect(Path(os.environ["BACKREAD_STATE"]) / "orders.db") as db:
    db.execute("INSERT INTO orders VALUES (17, ?)", (json.dumps(payload),))
print(json.dumps(payload))
