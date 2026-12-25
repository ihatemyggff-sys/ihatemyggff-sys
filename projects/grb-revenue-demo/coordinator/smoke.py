"""Two synthetic orders, real process kill, negative approval and payment checks."""
import hashlib
import json
from pathlib import Path
import signal
import sqlite3
import subprocess
import sys
import time
import uuid

HERE = Path(__file__).resolve().parent
CLI = [sys.executable, "-B", str(HERE / "coordinator.py")]
suffix = uuid.uuid4().hex[:8]
a, b = ("demo-" + kind + "-" + suffix for kind in ("a", "b"))


def call(*args, ok=True):
    result = subprocess.run(CLI + list(args), capture_output=True, text=True, timeout=25)
    if (result.returncode == 0) != ok:
        raise AssertionError((args, result.returncode, result.stdout, result.stderr))
    return result.stdout


def status(order_id):
    return json.loads(call("status", order_id))


def prepare(order_id, kind):
    call("intake", order_id, kind, "--spec", "Fixed synthetic fixture")
    call("run", order_id, ok=False)
    call("intake", order_id, kind, "--spec", "Fixed synthetic fixture")
    call("intake", order_id, kind, "--spec", "Changed fixture", ok=False)
    call("estimate", order_id, "12000")
    call("approve", order_id, "--spec", "Changed fixture", "--rub", "12000",
         "--reference", "test approval", "--confirm", ok=False)
    call("approve", order_id, "--spec", "Fixed synthetic fixture", "--rub", "12000",
         "--reference", "test approval", "--confirm")


def wait():
    path = HERE / "demo-state" / "ledger.sqlite"
    deadline = time.monotonic() + 8
    with sqlite3.connect(path, isolation_level=None) as db:
        while time.monotonic() < deadline:
            value = db.execute("SELECT state FROM orders WHERE id=?", (a,)).fetchone()[0]
            if value == "running":
                return
            if value not in ("approved", "running"):
                raise AssertionError(value)
            time.sleep(.003)
    raise TimeoutError("running was never observed")


def completed(order_id):
    deadline = time.monotonic() + 15
    while time.monotonic() < deadline:
        result = status(order_id)
        if result["order"]["state"] == "ready_to_deliver":
            return result
        if result["order"]["state"] in ("failed", "blocked", "stopped"):
            raise AssertionError(result)
        time.sleep(.04)
    raise TimeoutError(order_id)


start = time.monotonic()
prepare(a, "A")
prepare(b, "B")
with subprocess.Popen(CLI + ["run", a]) as parent, subprocess.Popen(CLI + ["run", b]) as other:
    wait()
    parent.kill()
    assert parent.wait(timeout=5) == -signal.SIGKILL
    call("run", a)
    assert other.wait(timeout=25) == 0
first, second = completed(a), completed(b)
for value in (first, second):
    order_id = value["order"]["id"]
    call("run", order_id)
    assert status(order_id) == value
    assert [ev["state"] for ev in value["events"]] == [
        "intake", "estimate", "approved", "running", "testing", "review", "ready_to_deliver"]
    receipt = value["events"][4]["evidence"]
    root = HERE / "demo-state" / "orders" / order_id
    assert receipt["exit"] == 0 and value["events"][5]["evidence"]["passed"]
    assert hashlib.sha256((root / receipt["stdout"]).read_bytes()).hexdigest() == receipt["stdout_sha256"]
    print(json.dumps({"id": order_id, "state": value["order"]["state"],
                      "execution": receipt, "review": value["events"][5]["evidence"]}))
call("stop", b)
call("run", b, ok=False)
assert status(b)["order"]["state"] == "stopped"
payment = ("pay", a, "--receipt", "SYNTHETIC-" + suffix, "--rub", "12000",
           "--operator", "smoke operator")
call(*payment, "--confirm", ok=False)
call("deliver", a, "--sha256", first["order"]["artifact"], "--reference", "synthetic handoff", "--confirm")
call(*payment, ok=False)
call(*payment, "--confirm")
call(*payment, "--confirm", ok=False)
assert status(a)["order"]["state"] == "paid"
print(json.dumps({"coordinator_exit": -signal.SIGKILL, "retry": "same event history and artifact",
                  "stop": "stopped and run refused", "false_payment": "refused",
                  "positive_payment": "explicit synthetic receipt", "seconds": round(time.monotonic()-start, 3)}))
