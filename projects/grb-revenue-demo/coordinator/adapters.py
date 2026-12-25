"""Fixed synthetic jobs and verification against their persisted outputs."""
import hashlib
import http.client
import json
from pathlib import Path
import socket
import sqlite3
from types import SimpleNamespace
import threading

PILOT = Path(__file__).resolve().parents[1]


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def ticket_job(order_id):
    # Use the original HTTP handler over an unnamed Unix socket pair.
    # No listener, address, port, or external destination is created.
    from importlib.util import module_from_spec, spec_from_file_location
    spec = spec_from_file_location("pilot_b", PILOT / "B" / "app.py")
    app = module_from_spec(spec)
    spec.loader.exec_module(app)
    db = str(Path("tickets.sqlite").resolve())
    app.init(db)

    def exchange(method, path, payload):
        data = json.dumps(payload).encode()
        client, server = socket.socketpair()
        with client, server:
            client.settimeout(5)
            worker = threading.Thread(
                target=app.Handler, args=(server, ("local", 0), SimpleNamespace(db=db))
            )
            worker.start()
            try:
                client.sendall(
                    f"{method} {path} HTTP/1.0\r\nContent-Type: application/json\r\n"
                    f"Content-Length: {len(data)}\r\n\r\n".encode() + data
                )
                with http.client.HTTPResponse(client) as response:
                    response.begin()
                    return response.status, json.loads(response.read())
            finally:
                client.shutdown(socket.SHUT_WR)
                worker.join(5)

    title = "Synthetic " + order_id
    status, ticket = exchange("POST", "/api/tickets", {"title": title, "key": order_id})
    if status not in (200, 201):
        raise RuntimeError(f"POST {status}")
    updated, result = exchange("PATCH", f"/api/tickets/{ticket['id']}", {"status": "done"})
    if updated != 200:
        raise RuntimeError(f"PATCH {updated}")
    print(json.dumps({"post": status, "patch": updated, "ticket": result}))


def verify(kind, root, order_id):
    if kind == "A":
        from openpyxl import load_workbook
        path = root / "report.xlsx"
        workbook = load_workbook(path, read_only=True)
        try:
            names = workbook.sheetnames
            summary = dict(list(workbook["Summary"].values)[1:])
            details = {name: len(list(workbook[name].values)) - 1
                       for name in ("Accepted", "Issues")}
        finally:
            workbook.close()
        expected = dict(accepted_rows=2, rejected_rows=8, source_known_cents=6950,
                        accepted_cents=3250, excluded_known_cents=3700,
                        unknown_amount_rows=2, reconciliation_difference_cents=0)
        passed = (names == ["Accepted", "Issues", "Summary"]
                  and details == {"Accepted": 2, "Issues": 8}
                  and all(summary.get(key) == value for key, value in expected.items()))
        facts = {"summary": summary, "rows": details}
    else:
        path = root / "tickets.sqlite"
        with sqlite3.connect(path.as_uri() + "?mode=ro", uri=True) as conn:
            rows = conn.execute("SELECT id,key,title,status FROM tickets").fetchall()
        passed = rows == [(1, order_id, "Synthetic " + order_id, "done")]
        facts = {"rows": rows}
    return {"passed": passed, "facts": facts, "sha256": digest(path)}


if __name__ == "__main__":
    import sys
    ticket_job(sys.argv[1])
