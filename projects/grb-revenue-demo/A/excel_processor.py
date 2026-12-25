"""Small deterministic Excel reconciliation processor. Monetary units: integer cents."""
from collections import Counter
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from hashlib import sha256
from pathlib import Path
import argparse
import os
import sys
from openpyxl import Workbook, load_workbook

FIELDS = ("id", "quantity", "unit_price", "amount")
CENT = Decimal("0.01")

def numeric(value, quantity=False):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError("missing or nonnumeric")
    try:
        n = Decimal(str(value))
        if not n.is_finite() or n < 0:
            raise ValueError("negative or nonfinite")
        if quantity and (n <= 0 or n != n.to_integral_value()):
            raise ValueError("quantity must be positive integer")
        if not quantity and n != n.quantize(CENT, rounding=ROUND_HALF_UP):
            raise ValueError("money must be exact cents")
        return int(n) if quantity else int(n * 100)
    except InvalidOperation as exc:
        raise ValueError("invalid numeric") from exc

def id_value(value):
    return value.strip() if isinstance(value, str) and value.strip() and not value.strip().startswith("=") else None

def analyze(source):
    book = load_workbook(source, read_only=True, data_only=False)
    try:
        if "Orders" not in book.sheetnames:
            raise ValueError("Orders sheet required")
        rows = list(book["Orders"].values)
    finally:
        book.close()
    if not rows or tuple(rows[0]) != FIELDS:
        raise ValueError("invalid Orders header")
    rows = [(i, row) for i, row in enumerate(rows[1:], 2) if any(v is not None for v in row)]
    ids = Counter(id_value(row[0]) for _, row in rows)
    accepted, problems = [], []
    source_known, accepted_sum, excluded_sum, unknown_amount = 0, 0, 0, 0
    for line, row in rows:
        ident = id_value(row[0])
        errors = []
        if ident is None:
            errors.append("invalid ID")
        if ident is not None and ids[ident] > 1:
            errors.append("duplicate ID")
        values = {}
        for k, v in zip(FIELDS[1:], row[1:]):
            try:
                values[k] = numeric(v, k == "quantity")
            except ValueError as exc:
                errors.append(k + ": " + str(exc))
        amount = values.get("amount")
        if amount is not None:
            source_known += amount
        if len(values) == 3 and values["quantity"] * values["unit_price"] != amount:
            errors.append("amount mismatch")
        if errors:
            problems.append((line, ident, "; ".join(errors), amount))
            if amount is None:
                unknown_amount += 1
            else:
                excluded_sum += amount
        else:
            accepted.append((line, ident, values["quantity"], values["unit_price"], amount))
            accepted_sum += amount
    assert source_known == accepted_sum + excluded_sum
    summary = [
        ("input_sha256", sha256(Path(source).read_bytes()).hexdigest()),
        ("rows", len(rows)), ("accepted_rows", len(accepted)), ("rejected_rows", len(problems)),
        ("source_known_cents", source_known), ("accepted_cents", accepted_sum),
        ("excluded_known_cents", excluded_sum), ("unknown_amount_rows", unknown_amount),
        ("reconciliation_difference_cents", source_known - accepted_sum - excluded_sum),
    ]
    return {"Accepted":[("line","id","quantity","unit_price_cents","amount_cents"), *accepted],
            "Issues":[("line","id","issues","reported_amount_cents"), *problems],
            "Summary":[("metric","value"), *summary]}

def identical(path, data):
    try:
        book = load_workbook(path, read_only=True, data_only=False)
        try:
            return book.sheetnames == list(data) and all(list(book[name].values) == values for name, values in data.items())
        finally:
            book.close()
    except Exception:
        return False

def process(source, output, stop=False):
    source, output = Path(source).resolve(), Path(output).resolve()
    if source == output:
        raise ValueError("input and output must differ")
    data = analyze(source)
    pending = output.with_name("." + output.name + ".pending.xlsx")
    if output.exists() and identical(output, data):
        if pending.exists():
            pending.unlink()
        return "ALREADY_CURRENT"
    book = Workbook()
    book.remove(book.active)
    for name, values in data.items():
        sheet = book.create_sheet(name)
        for row in values:
            sheet.append(row)
        sheet.freeze_panes = "A2"
    book.save(pending)
    book.close()
    with pending.open("rb") as f:
        os.fsync(f.fileno())
    if stop:
        return "INTERRUPTED_BEFORE_PUBLISH"
    os.replace(pending, output)
    return "PUBLISHED"

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source")
    parser.add_argument("output")
    parser.add_argument("--simulate-interruption", action="store_true")
    args = parser.parse_args()
    try:
        status = process(args.source, args.output, args.simulate_interruption)
        print(status)
        sys.exit(75 if status == "INTERRUPTED_BEFORE_PUBLISH" else 0)
    except (ValueError, OSError) as exc:
        print("ERROR:", exc, file=sys.stderr)
        sys.exit(2)
