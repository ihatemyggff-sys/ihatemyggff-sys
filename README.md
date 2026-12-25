# Valeriy Gareev · GRB

**Applied AI & Automation Engineer**  
I design AI-assisted systems that turn a task into a verifiable result: explicit requirements, agent coordination, controlled execution, recovery and independent checks.

Open to remote work and relocation worldwide.

[Flagship: Engineering Harness](#engineering-harness-v4) · [Revenue](#grb-revenue) · [AI Company](#grb-ai-company) · [Public code & experiments](#public-code--experiments)

---

## Engineering Harness V4

**An engineering control system for AI-assisted software development.**

The aim is to keep a long-running engineering task under control from planning to delivery, not merely to generate code or check a final answer. Agent City is the visual layer: it shows the state of work, the assigned role and the evidence available to a reviewer.

[![Agent City — actual laboratory render of the visual control center](cases/media/agent-city.png)](cases/engineering-harness.md)

*Actual local laboratory screenshot, with synthetic QA states; not live production telemetry.*

[**Run the extracted Harness V4 Guard →**](https://github.com/ihatemyggff-sys/agent-output-verification/tree/main/harness-guard) · [**Architecture & engineering case →**](cases/engineering-harness.md) · [**Watch the visual demo (63 s) →**](cases/media/harness-verification-demo.webm) · [**Open real-agent benchmark →**](https://github.com/ihatemyggff-sys/agent-output-verification/tree/main/benchmark)

### How the system fits together

| Layer | Responsibility |
|---|---|
| Requirements & engineering standards | Define scope, constraints, task contracts and acceptance evidence. |
| Agent routing & resources | Assign work to appropriate executors and track resource constraints. |
| Security & recovery | Preserve authorization boundaries, version-linked receipts and controlled retries. |
| Verification & release decisions | Check artifacts independently; distinguish completed execution from an accepted result. |
| Observability & handoff | Show agent, task and gate states in Agent City and preserve context for continuation. |

```mermaid
flowchart LR
  A["Requirements / contracts"] --> B["Routing & resource policy"]
  B --> C["Agent execution"]
  C --> D["Independent checks"]
  D --> E{"Quality gate"}
  E -->|PASS| F["Accepted result"]
  E -->|FAIL / blocked| G["Review or bounded retry"]
  G --> B
  C -. "events" .-> H["Agent City / Command Center"]
  D -. "receipts" .-> H
  E -. "status" .-> H
```

*Conceptual architecture of the private system; the diagram is not a promise that every pathway has been certified.*

**Evidence:** 46 local regression tests and 12 synthetic browser states in the December lab record. The paired pilot below includes six real model starts and two forced-stop recoveries. The public execution guard now includes actual V4 source and nine original tests. Full live acceptance and public end-to-end reproducibility of the private system remain open.

Python · JavaScript · HTML/CSS · Codex · versioned evidence

---

## GRB Revenue

**A freelance project delivery and control workflow.**

The runnable public demo takes two independent jobs through a local coordinator, isolated outputs, tests, recovery and explicit delivery/payment confirmation. The dashboard separates international currencies, work states and marketplace eligibility.

[![GRB Revenue Command Center — desktop dashboard using fictional data](projects/grb-revenue-demo/command-center/demo-evidence/demo-1440.png)](projects/grb-revenue-demo)

*Actual browser screenshot from the public demo. Figures and orders shown are fictional.*

[**Run the demo and inspect the source →**](projects/grb-revenue-demo) · [Desktop screenshot](projects/grb-revenue-demo/command-center/demo-evidence/demo-1440.png) · [Mobile screenshot](projects/grb-revenue-demo/command-center/demo-evidence/demo-390.png)

- XLSX validation and an HTTP/SQLite request service execute in parallel.
- A coordinator interruption and same-ID retry were exercised without duplicating the recorded result.
- 11 Python tests and the local recovery smoke test passed; browser checks covered desktop and mobile sizes.

Python · SQLite · openpyxl · JavaScript

No real customer records, marketplace credentials or payment processing are published. The demo is not evidence of actual sales or fully autonomous delivery.

---

## GRB AI Company

**An AI-assisted operations workspace.**

A local application connecting sales, inventory and production with explicit state-transition rules. Owner approval gates proposed actions; invalid transitions cannot be accepted simply because an assistant requests them.

The static verification enumerated nine workflows and 133 transitions. Version v1.0.0-rc1 remains pending final owner acceptance. Private source.

FastAPI · Pydantic · SQLAlchemy · Alembic · React · TypeScript

[**Technical case & workflow examples →**](cases/grb-ai-company.md)

---

## Public code & experiments

### [Harness V4 Execution Guard — actual source](https://github.com/ihatemyggff-sys/agent-output-verification/tree/main/harness-guard)

The original execution boundary extracted from V4: strict tool-result validation, host-owned authorization, durable reservations, independent effect checks and controlled recovery. Nine original regression tests passed from a fresh public clone; malformed responses were blocked and abrupt interruption followed by recovery produced one recorded effect. No model or credentials required. [Source, test receipt and provenance](https://github.com/ihatemyggff-sys/agent-output-verification/tree/main/harness-guard).

### [Agent Output Verification](https://github.com/ihatemyggff-sys/agent-output-verification)

A deliberately small, dependency-free quality gate illustrating **one** Harness principle: independent verification against source data. A report can have the correct total yet be wrong per SKU; the verifier rejects it and reports the discrepancies.

[![Verification](https://github.com/ihatemyggff-sys/agent-output-verification/actions/workflows/verify.yml/badge.svg?branch=main)](https://github.com/ihatemyggff-sys/agent-output-verification/actions/workflows/verify.yml)

11 test methods passed in a fresh clone and on GitHub Actions. No API key or model required.

```sh
git clone https://github.com/ihatemyggff-sys/agent-output-verification.git
cd agent-output-verification
python3 verify.py examples/order.json examples/wrong.json
python3 -m unittest discover -s tests -v
```

[Source](https://github.com/ihatemyggff-sys/agent-output-verification/blob/main/verify.py) · [Tests](https://github.com/ihatemyggff-sys/agent-output-verification/blob/main/tests/test_verify.py) · [CI logs](https://github.com/ihatemyggff-sys/agent-output-verification/actions/runs/51789365673) · [Case](cases/agent-output-verification.md)

### [Real-agent reliability benchmark](https://github.com/ihatemyggff-sys/agent-output-verification/tree/main/benchmark)

Three pinned upstream bugs, six real model starts, two forced stops followed by same-session recovery, and an evaluator outside the worker's read/write area. The Harness receipt recorded a false-success claim as FAIL. Both arms achieved 2/3 passing frozen patches; this small pilot does not establish a performance or success-rate advantage.

[All outcomes & patches](https://github.com/ihatemyggff-sys/agent-output-verification/tree/main/benchmark) · [19-second event-log replay](https://github.com/ihatemyggff-sys/agent-output-verification/blob/main/benchmark/PAIR-A-replay.mp4)

---

## How I work

I define engineering requirements, product behavior, failure cases and acceptance criteria, then direct AI coding tools and use reproducible verification to assess their output. My role combines product design, orchestration and engineering review. Code is AI-assisted; the public tests, explicit limitations and evidence are provided so readers can form their own assessment.

Interested in applied AI, agent infrastructure, business automation and product engineering.
