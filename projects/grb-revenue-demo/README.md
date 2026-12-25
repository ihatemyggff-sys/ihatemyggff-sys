# GRB Revenue — verifiable delivery demo

A local, synthetic example of a freelance project pipeline: two independent job adapters, explicit approval, stable order IDs, isolated outputs, read-only verification and a compact revenue dashboard. No customer data, credentials, paid services, marketplace accounts, or payment processing is included.

## Command Center

[![Desktop dashboard with fictional orders and international market states](command-center/demo-evidence/demo-1440.png)](command-center/demo-evidence/demo-1440.png)

*Actual local browser screenshot of the demo dataset. [Mobile view](command-center/demo-evidence/demo-390.png).*

## Try it locally

Requirements: Python 3.9+ on macOS/Linux, with the pinned openpyxl package. Create your own isolated virtual environment.

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python A/fixture.py A/synthetic.xlsx
(cd A && python -B -m unittest -v test_excel)
(cd B && python -B -m unittest -v test_app)
python -B coordinator/smoke.py
```

Open `command-center/index.html` in a browser, then select **Demo**. The dashboard is read-only, handles independent currency values and eligibility states, and does not submit jobs or take payment. The `sample.json` file is entirely synthetic. Actual commercial records are not part of this repository.

What the smoke run demonstrates: two real local adapters (XLSX and HTTP/SQLite) run in parallel; the coordinator process is killed after a recorded running state; the already-started worker continues; a retry preserves the same order ID and artifact; delivery and synthetic payment require explicit confirmation. It does not demonstrate killing the worker itself, arbitrary production delivery, bank settlement, or a live customer contract. The actual private Engineering Harness is not shipped here. The demo is not a payment service or automated marketplace bot.

## Verification

A fresh local copy passed all 11 Python tests (6 spreadsheet, 5 request service), the parallel coordinator recovery smoke test, and Chromium UI checks at 1440px and 390px. The screenshots use only the fictional demo dataset. These are local test results, not evidence of real customers or revenue.

[Desktop screenshot](command-center/demo-evidence/demo-1440.png) · [Mobile screenshot](command-center/demo-evidence/demo-390.png)

## Project structure

- `A/`: deterministic spreadsheet validation and synthetic fixture generator.
- `B/`: minimal request service with SQLite, idempotency checks and tests.
- `coordinator/`: local synthetic lifecycle, status, recovery and smoke test.
- `command-center/`: standalone visual interface, sample data and donor attribution.

Third-party money helpers derived from [Freelance CRM](https://github.com/junian/freelance-crm) are covered by the MIT notice in `command-center/LICENSE.donor`. The project keeps that notice and provenance. No third-party code other than the acknowledged adaptation is claimed as original.

[GRB portfolio](https://github.com/ihatemyggff-sys)
