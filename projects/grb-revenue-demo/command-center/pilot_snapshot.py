"""Read only synthetic order metadata; never read estimates or receipts."""
import json
from datetime import datetime, timezone
from pathlib import Path
import sqlite3

db = Path(__file__).resolve().parents[1] / "coordinator" / "demo-state" / "ledger.sqlite"
result = dict(schema="grb-pilot-slots", version=1, source="synthetic coordinator",
              as_of=datetime.now(timezone.utc).isoformat(), observed=[], coverage="missing")
if db.is_file():
    with sqlite3.connect(db.as_uri() + "?mode=ro", uri=True) as conn:
        conn.execute("PRAGMA query_only=ON")
        rows = conn.execute("""
            SELECT id,state FROM orders
            WHERE id GLOB 'demo-*' AND state IN ('running','testing','review')
            ORDER BY id LIMIT 3
        """).fetchall()
    result["coverage"] = "ambiguous" if len(rows) > 2 else "ledger only; worker liveness unknown"
    if len(rows) <= 2:
        result["observed"] = [dict(id=key, last_stage=state) for key,state in rows]
print(json.dumps(result, ensure_ascii=False))
