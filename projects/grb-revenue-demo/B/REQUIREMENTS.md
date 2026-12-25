# Synthetic intake pilot B · 2026-12-25
TASK GRB-REVENUE-B. Scope: local synthetic data only. No clients, external requests or production release.
- REQ-B1: HTTP create/list tickets, title 1–120 chars, status new/in_progress/done.
- REQ-B2: unique client request key; retries return same ticket, modified payload conflicts.
- REQ-B3: status update is idempotent; invalid state and nonexistent ID rejected.
- REQ-B4: database persists across an actual process termination and restart after write acknowledgement.
- REQ-B5: UI and HTTP API available on localhost only, no dependencies beyond Python 3.9.
- REQ-B6: independently runnable tests and handoff; report incidents and limits truthfully.
Acceptance is the real HTTP entrypoint exercised by test_app.py; independent review still required.
