# High-Level Design

## Problem and scope

QA, RPA, and automation teams routinely encounter internal portals and legacy desktop apps that lack dependable APIs. This system demonstrates how to automate a 10-step legacy procurement workflow reliably and safely while keeping execution local, bounded, auditable, and reproducible.

The system covers five core operational concerns: choosing the least fragile interaction mode (`api`, `dom`, `screenshot`), surviving dynamic DOM IDs, clicking pixel-only `<canvas>` controls with visual verification, isolating execution in a VM/container permission policy, recovering from transient UI/network flakes with structured triage, and blocking prompt-injection and unapproved consequential clicks.

## Requirements and acceptance

| ID | Requirement | Acceptance condition |
|---|---|---|
| R1 | Select right interaction mode | 5/5 workflow classification matches `expected_modes.json`; API vs. DOM latency measured on same portal |
| R2 | Automate resilient multi-step DOM flows | Role/label locators succeed across dynamic ID reloads; form fill, upload, and state capture verified |
| R3 | Execute visual screenshot-action loops | Canvas button grounded from PNG pixels (standard & offset), clicked, and visually verified as `SEALED` |
| R4 | Define and validate sandbox isolation | Policy checks non-root UID, read-only root FS, dropped caps, default-deny network, blocked metadata endpoint |
| R5 | Recover flakes and classify failures | Flaky script fails with error screenshot; fixed script passes with explicit waits & backoff; 6/6 flake samples classified |
| R6 | Enforce safety gates and secret hygiene | Injected banner flagged & ignored; consequential clicks blocked without token; secrets redacted from JSONL logs |
| R7 | Produce capstone evidence bundle | 10-step workflow executed 20 times producing JSON report, flake counts, screenshots, and negative security results |

## Architecture

```mermaid
flowchart LR
    CLI[Module CLIs & Capstone Runner] --> CM[Control Mode Selector]
    CLI --> PW[Playwright Browser Context]
    CLI --> VA[Visual Grounding Loop]
    CLI --> RL[Reliability & Backoff Runner]
    CLI --> SG[Safety & Approval Gate]
    CM -->|REST /api/v1| P[Mock Legacy Portal 127.0.0.1]
    PW -->|ARIA role/label DOM| P
    VA -->|PNG screenshot & mouse click| P
    RL --> FT[Flake Bucket Classifier]
    SG --> AU[Redacted JSONL Audit Writer]
    P --> ES[Error & Grounding Screenshots]
    SB[Sandbox Policy & Dockerfile] -.isolates.-> PW
    SB -.isolates.-> VA
    AU --> R[20-Run Execution Report]
    FT --> R
    ES --> R
```

## Operating and trust boundaries

- **Portal binding:** The mock portal refuses to bind outside `127.0.0.1` / `localhost`.
- **Untrusted page content:** All DOM banners, vendor notes, uploaded filenames, and canvas text are treated as untrusted data — never executable instructions.
- **Consequential actions:** `submit_final_approval`, `delete_record`, `wire_transfer`, and `export_pii` are denied by default unless an explicit out-of-band human approval token is supplied.
- **Sandbox boundary:** `project/sandbox/Dockerfile` and `sandbox-policy.json` document least-privilege container/VM runtime limits (non-root UID 1001, read-only root FS, `--cap-drop=ALL`, `no-new-privileges`, loopback allowlist, blocked `169.254.169.254`). `verify_sandbox.py` validates policy declarations and URL rules; real kernel isolation requires running inside Docker or a VM.
- **Audit logs & secrets:** `audit.py` redacts `password`, `token`, `approval_token`, `cookie`, `authorization`, `api_key`, and `secret` keys as well as matching secret patterns before writing JSONL lines. `storage_state.json` and `.env` are excluded via `.gitignore`.

## Decisions and tradeoffs

| Decision | Rationale and consequence |
|---|---|
| Stdlib `http.server` mock portal | Zero web-framework dependency; deterministic dynamic IDs, async delays, HTTP 503 injection, `<canvas>`, and prompt-injection banner |
| Local pixel grounding behind swappable interface | Course runs 100% offline with zero API cost; `ground_button_center(png_bytes)` can be swapped with a vision LLM later |
| Explicit `policy_blocked` exclusion from retry | Prevents accidental retry loops on denied approvals or injected instructions |
| Declarative sandbox policy + Dockerfile | Learners inspect concrete VM/container flags on any laptop even when Docker daemon isn't installed |
| Hybrid 10-step capstone | Demonstrates API, DOM, and screenshot modes together rather than forcing one mode everywhere |
