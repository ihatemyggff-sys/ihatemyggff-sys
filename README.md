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

[Other work: GRB Digital Archive](cases/grb-digital-archive.md) · visual web prototype, not a production claim.

Interested in applied AI engineering, workflow automation, agent infrastructure and product engineering.
