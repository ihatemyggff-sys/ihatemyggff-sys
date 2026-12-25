# Valeriy Gareev · GRB

**Applied AI & Automation Engineer**

I build AI-assisted workflows with explicit state, independent verification, authorization boundaries and recoverable execution.

Open to remote work and relocation worldwide.

## Start here: runnable code

### [Agent Output Verification](https://github.com/ihatemyggff-sys/agent-output-verification)

A dependency-free Python quality gate for a structured agent report. The report's total is correct, but it contains the wrong quantities per SKU. The verifier rejects it and returns both discrepancies.

`Python 3.9+` · `JSON` · `unittest` · `CLI`

[![Verification](https://github.com/ihatemyggff-sys/agent-output-verification/actions/workflows/verify.yml/badge.svg?branch=main)](https://github.com/ihatemyggff-sys/agent-output-verification/actions/workflows/verify.yml)

**11 test methods passed in a fresh clone and on GitHub Actions**. Of nine same-total allocations, only one is accepted. No API keys or model needed.

```sh
git clone https://github.com/ihatemyggff-sys/agent-output-verification.git
cd agent-output-verification
python3 verify.py examples/order.json examples/wrong.json
python3 -m unittest discover -s tests -v
```

[Source code](https://github.com/ihatemyggff-sys/agent-output-verification/blob/main/verify.py) · [Tests](https://github.com/ihatemyggff-sys/agent-output-verification/blob/main/tests/test_verify.py) · [CI logs](https://github.com/ihatemyggff-sys/agent-output-verification/actions/runs/51789365673) · [Actual terminal output](https://github.com/ihatemyggff-sys/agent-output-verification/blob/main/demo.txt) · [Case study](cases/agent-output-verification.md)

### [Real agent benchmark](https://github.com/ihatemyggff-sys/agent-output-verification/tree/main/benchmark)

Six actual model starts on three pinned upstream issues, two forced-stop and same-session recoveries, and independent protected tests. Both arms earned 2/3 patch passes; the Harness receipt recorded a real false-success claim as FAIL. This pilot does not establish a performance advantage. [Results, event-log replay and reproduction](https://github.com/ihatemyggff-sys/agent-output-verification/tree/main/benchmark).

### [GRB Revenue — runnable demo](projects/grb-revenue-demo)

Two parallel synthetic delivery jobs (XLSX and HTTP/SQLite), coordinator recovery, stable job IDs and a read-only dashboard with international currency and eligibility states. 11 Python tests and local recovery smoke passed. No real customer data or transactions are included.

[Run the code](projects/grb-revenue-demo) · [Desktop demo](projects/grb-revenue-demo/command-center/demo-evidence/demo-1440.png)

## Selected engineering projects

### Engineering Harness V4 & Agent City

**Engineering infrastructure for AI-assisted development.**

Python contract and gate checks; JavaScript/HTML/CSS observability interface. A worker's completion is separate from acceptance. Version-linked receipts prevent stale checks from appearing current; malformed results, interrupted runs and concurrency are covered by regression scenarios.

December lab record: 46 regression tests and 12 synthetic browser states. Live acceptance remains open. The source of the full system is private.

[Watch the 63-second verification demo →](https://github.com/ihatemyggff-sys/ihatemyggff-sys/blob/main/cases/media/harness-verification-demo.webm) · [Architecture, failure mode and evidence →](cases/engineering-harness.md)

### GRB AI Company

**An AI-assisted operations workspace.**

FastAPI, Pydantic, SQLAlchemy, Alembic, React and TypeScript. Explicit state-transition rules connect orders, inventory and production; owner approval gates proposed actions. Static verification checked nine workflows and 133 transitions, including invalid order-state jumps.

Current documented version: v1.0.0-rc1, pending final owner acceptance. Private source.

[Technical case study →](cases/grb-ai-company.md)

## Engineering approach

- Specify outcomes and failure cases before implementation.
- Use AI coding tools to implement, then verify behavior with reproducible tests.
- Validate structured output against independent source data.
- Preserve authorization boundaries, versioned evidence, safe retries and handoffs.

Interested in applied AI engineering, workflow automation, agent infrastructure and product engineering.
