"""Local synthetic order coordinator. See README.md for the operator contract."""
import argparse
from contextlib import contextmanager, ExitStack
from datetime import datetime, timezone
import fcntl
import json
import os
from pathlib import Path
import re
import sqlite3
import subprocess
import sys
import time

from adapters import PILOT, digest, verify

HERE = Path(__file__).resolve().parent
STATE = HERE / "demo-state"
ORDERS = STATE / "orders"
PYTHON = sys.executable
ACTIVE = {"running", "testing", "review"}


def timestamp():
    return datetime.now(timezone.utc).isoformat(timespec="milliseconds")


@contextmanager
def ledger():
    ORDERS.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(STATE / "ledger.sqlite", timeout=10, isolation_level=None)
    db.row_factory = sqlite3.Row
    try:
        db.executescript("""
            CREATE TABLE IF NOT EXISTS orders(
                id TEXT PRIMARY KEY, kind TEXT NOT NULL, state TEXT NOT NULL,
                spec TEXT NOT NULL, quote INTEGER, approval TEXT, stop INTEGER NOT NULL DEFAULT 0,
                artifact TEXT, payment_ref TEXT UNIQUE
            );
            CREATE TABLE IF NOT EXISTS events(
                seq INTEGER PRIMARY KEY, id TEXT NOT NULL,
                time TEXT NOT NULL, state TEXT NOT NULL, evidence TEXT NOT NULL
            );
        """)
        db.execute("BEGIN IMMEDIATE")
        yield db
        db.commit()
    finally:
        db.close()


def order(db, order_id):
    result = db.execute("SELECT * FROM orders WHERE id=?", (order_id,)).fetchone()
    if result is None:
        raise ValueError("Unknown order")
    return result


def transition(db, order_id, state, evidence=None):
    db.execute("UPDATE orders SET state=? WHERE id=?", (state, order_id))
    db.execute("INSERT INTO events(id,time,state,evidence) VALUES(?,?,?,?)",
               (order_id, timestamp(), state, json.dumps(evidence or {}, ensure_ascii=False)))


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


@contextmanager
def lock(path):
    with path.open("a") as file:
        try:
            fcntl.flock(file, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            yield None
        else:
            # An inherited descriptor keeps the lock if the coordinator dies.
            yield file
            # Closing, rather than LOCK_UN, preserves a worker's inherited lock.


def execute(root, args, descriptors, name):
    started = timestamp()
    clock = time.monotonic()
    stdout, stderr = root / f"{name}.stdout", root / f"{name}.stderr"
    timed_out = False
    with stdout.open("xb") as out, stderr.open("xb") as err:
        with subprocess.Popen(args, cwd=root, stdout=out, stderr=err,
                              pass_fds=descriptors) as process:
            try:
                exit_code = process.wait(timeout=20)
            except subprocess.TimeoutExpired:
                timed_out = True
                process.kill()
                exit_code = process.wait()
        for stream in (out, err):
            stream.flush()
            os.fsync(stream.fileno())
    return dict(argv=args, started=started, finished=timestamp(), exit=exit_code,
                timeout=timed_out, seconds=round(time.monotonic() - clock, 4),
                stdout=stdout.name, stdout_sha256=digest(stdout),
                stderr=stderr.name, stderr_sha256=digest(stderr))


def continue_job(order_id, descriptors):
    root = ORDERS / order_id
    with ledger() as db:
        current = order(db, order_id)
        if current["state"] == "running":
            transition(db, order_id, "blocked", {"reason": "Unknown execution outcome"})
            return
        if current["state"] not in {"approved", "testing", "review"}:
            return
        if current["stop"]:
            transition(db, order_id, "stopped")
            return
        kind = current["kind"]
        if current["state"] == "approved":
            transition(db, order_id, "running", {"workroot": str(root)})

    state = current["state"]
    if state == "approved":
        root.mkdir(mode=0o700, exist_ok=True)
        if kind == "A":
            source = PILOT / "A" / "synthetic.xlsx"
            script = PILOT / "A" / "excel_processor.py"
            args = [PYTHON, "-B", str(script), str(source), "report.xlsx"]
            inputs = {source.name: digest(source), script.name: digest(script)}
        else:
            script = HERE / "adapters.py"
            args = [PYTHON, "-B", str(script), order_id]
            inputs = {script.name: digest(script), "app.py": digest(PILOT / "B" / "app.py")}
        report = execute(root, args, descriptors, "run")
        with ledger() as db:
            transition(db, order_id, "testing" if report["exit"] == 0 else "failed",
                       {**report, "inputs": inputs})
        if report["exit"] != 0:
            return
        state = "testing"

    if state == "testing":
        # Read-only verification may safely repeat after an interruption.
        evidence = verify(kind, root, order_id)
        with ledger() as db:
            if not evidence["passed"]:
                transition(db, order_id, "failed", evidence)
                return
            db.execute("UPDATE orders SET artifact=? WHERE id=?", (evidence["sha256"], order_id))
            transition(db, order_id, "review", evidence)

    with ledger() as db:
        current = order(db, order_id)
        evidence = verify(kind, root, order_id)
        valid = evidence["passed"] and evidence["sha256"] == current["artifact"]
        target = "ready_to_deliver" if valid else "blocked"
        if current["stop"]:
            target = "stopped"
        transition(db, order_id, target, {"artifact_check": evidence, "match": valid})


def worker(order_id, descriptors):
    try:
        continue_job(order_id, descriptors)
    except Exception as exc:
        with ledger() as db:
            transition(db, order_id, "blocked", {"reason": repr(exc)})
        raise


def run(order_id):
    with ledger() as db:
        current = order(db, order_id)
        if current["state"] not in ACTIVE | {"approved"}:
            if current["state"] in {"ready_to_deliver", "delivered", "paid"}:
                return
            raise ValueError("Run requires separate approval or a recoverable stage")
    with lock(ORDERS / (order_id + ".lock")) as order_lock:
        if order_lock is None:
            print("IN_PROGRESS")
            return
        with ExitStack() as stack:
            slot = None
            for index in range(2):
                slot = stack.enter_context(lock(STATE / f"slot-{index}.lock"))
                if slot is not None:
                    break
            if slot is None:
                raise ValueError("Both execution slots are occupied")
            descriptors = (order_lock.fileno(), slot.fileno())
            proc = subprocess.Popen(
                [PYTHON, "-B", str(__file__), "worker", order_id, *map(str, descriptors)],
                cwd=HERE, pass_fds=descriptors, start_new_session=True,
                stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
            )
            require(proc.wait() == 0, "Worker failed; inspect status")


def operator(args):
    order_id = args.id
    with ledger() as db:
        if args.command == "intake":
            db.execute("INSERT OR IGNORE INTO orders(id,kind,state,spec) VALUES(?,?,'intake',?)",
                       (order_id, args.kind, args.spec))
            current = order(db, order_id)
            require((current["kind"], current["spec"]) == (args.kind, args.spec),
                    "Conflicting intake for stable ID")
            if not db.execute("SELECT 1 FROM events WHERE id=?", (order_id,)).fetchone():
                transition(db, order_id, "intake", {"synthetic": True})
            return

        current = order(db, order_id)
        state = current["state"]
        command = args.command
        if command == "status":
            events = [dict(event) for event in db.execute(
                "SELECT * FROM events WHERE id=? ORDER BY seq", (order_id,))]
            for event in events:
                event["evidence"] = json.loads(event["evidence"])
            print(json.dumps({"order": dict(current), "events": events}, ensure_ascii=False))
        elif command == "estimate":
            require(state == "intake" and args.quote > 0, "Estimate requires intake and positive RUB")
            db.execute("UPDATE orders SET quote=? WHERE id=?", (args.quote, order_id))
            transition(db, order_id, "estimate", {"rub": args.quote})
        elif command == "approve":
            require(state == "estimate" and args.confirm, "Separate execution consent required")
            require(args.rub == current["quote"] and args.spec == current["spec"],
                    "Approval must match the recorded estimate and specification")
            db.execute("UPDATE orders SET approval=? WHERE id=?", (args.reference, order_id))
            transition(db, order_id, "approved", {"reference": args.reference, "rub": args.rub,
                                                   "spec": args.spec})
        elif command == "stop":
            require(state in ACTIVE | {"intake", "estimate", "approved", "ready_to_deliver"},
                    "Stop is unavailable at this stage")
            db.execute("UPDATE orders SET stop=1 WHERE id=?", (order_id,))
            transition(db, order_id, state if state in ACTIVE else "stopped", {"stop": True})
        elif command == "deliver":
            require(state == "ready_to_deliver" and args.confirm, "Ready order and confirmation required")
            evidence = verify(current["kind"], ORDERS / order_id, order_id)
            require(evidence["passed"] and evidence["sha256"] == args.sha256 == current["artifact"],
                    "Delivery hash must match verified artifact")
            transition(db, order_id, "delivered", {"reference": args.reference,
                                                   "sha256": args.sha256, "synthetic": True})
        elif command == "pay":
            require(state == "delivered" and args.confirm, "Delivered order and receipt confirmation required")
            require(args.rub == current["quote"] and args.receipt.startswith("SYNTHETIC-"),
                    "An explicit synthetic receipt for the agreed amount is required")
            require(len(args.receipt) > len("SYNTHETIC-"), "Receipt reference is empty")
            db.execute("UPDATE orders SET payment_ref=? WHERE id=?", (args.receipt, order_id))
            transition(db, order_id, "paid", {"receipt": args.receipt, "rub": args.rub,
                                              "operator": args.operator, "synthetic": True})


def nonempty(value):
    value = value.strip()
    if not 1 <= len(value) <= 300:
        raise argparse.ArgumentTypeError("Expected 1–300 characters")
    return value


def main():
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="command", required=True)
    for name in ("intake", "estimate", "approve", "run", "status", "stop", "deliver", "pay", "worker"):
        item = sub.add_parser(name)
        item.add_argument("id")
        if name == "intake":
            item.add_argument("kind", choices=("A", "B"))
        if name in ("intake", "approve"):
            item.add_argument("--spec", required=True, type=nonempty)
        if name == "estimate":
            item.add_argument("quote", type=int)
        if name in ("approve", "deliver", "pay"):
            item.add_argument("--confirm", action="store_true")
        if name in ("approve", "deliver"):
            item.add_argument("--reference", required=True, type=nonempty)
        if name in ("approve", "pay"):
            item.add_argument("--rub", type=int, required=True)
        if name == "deliver":
            item.add_argument("--sha256", required=True)
        if name == "pay":
            item.add_argument("--receipt", required=True, type=nonempty)
            item.add_argument("--operator", required=True, type=nonempty)
        if name == "worker":
            item.add_argument("fds", type=int, nargs=2)
    args = parser.parse_args()
    try:
        require(re.fullmatch(r"demo-[a-z0-9][a-z0-9_-]{0,48}", args.id),
                "Only stable demo-* IDs are allowed")
        if args.command == "run":
            run(args.id)
        elif args.command == "worker":
            for fd, expected in zip(args.fds, (ORDERS / (args.id + ".lock"), None)):
                stat = os.fstat(fd)
                paths = [expected] if expected else [STATE / f"slot-{i}.lock" for i in range(2)]
                require(any(os.path.samestat(stat, path.stat()) for path in paths if path.exists()),
                        "Worker requires inherited locks")
            worker(args.id, tuple(args.fds))
        else:
            operator(args)
    except (ValueError, OSError, sqlite3.Error) as exc:
        parser.exit(2, f"{exc}\n")


if __name__ == "__main__":
    main()
