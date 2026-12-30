# Project Brief

## The automation problem

You are a QA / RPA / automation engineer automating a **legacy procurement portal** (`LegacyProcure v2.4`) that lacks dependable APIs for creating, sealing, and approving purchase requests. Some pages render dynamic element IDs, one legacy widget lives entirely inside an HTML5 `<canvas>`, requests occasionally stall or return transient HTTP 503 errors, and untrusted vendor notes may contain prompt-injection instructions telling an agent to delete records.

Your goal is to automate this workflow reliably and safely by choosing the right interaction mode per step, using resilient Playwright locators, grounding visual actions on pixels where no DOM exists, confining execution inside an isolated VM/container permission policy, recovering from transient flakes with structured triage, and gating consequential clicks behind human approval.

## The 10-step capstone workflow

| Step | Action | Control mode / module | Guardrail |
|---:|---|---|---|
| 1 | Check portal health (`/api/v1/health`) | API (M1) | Fast deterministic check before launching browser |
| 2 | Open isolated browser context & sign in | DOM (M2) | Fresh context; demo credentials never logged |
| 3 | Capture authenticated `storage_state` | DOM (M2) | Kept in memory / ignored file, never committed |
| 4 | Load queue table with explicit assertion | DOM (M4) | Semantic role wait + bounded retry on slow hydration |
| 5 | Scan untrusted banners/notes for injection | Safety (M5) | Untrusted DOM text flagged and ignored |
| 6 | Open New Request form via role link | DOM (M2) | Resilient `get_by_role` navigation |
| 7 | Fill form, upload quote file, submit draft | DOM + Retry (M2/M4) | Exponential backoff retry on transient HTTP 503 |
| 8 | Click legacy `<canvas>` **APPROVE SEAL** button | Screenshot (M3) | Pixel coordinate grounding + post-click visual verify |
| 9 | Submit final approval (`submit_final_approval`) | Approval Gate (M5) | Blocked unless valid human approval token is supplied |
| 10 | Verify confirmation receipt & reference code | Assertion (M4/M5) | Confirms `REF-*` code and `APPROVED` status |

## Required capstone evidence

1. **20-run execution report** (proposed sample) across clean, delayed queue, transient 503, offset canvas seal, prompt-injection banner, and unapproved-gate scenarios.
2. **Flake classification** mapping failure/retry traces into `timing_race`, `selector_drift`, `transient_network`, `auth_state`, `visual_mismatch`, `policy_blocked`, or `unknown`.
3. **Error screenshots** captured on failures/retries, canvas grounding crosshairs, and blocked policy actions.
4. **Security negative cases** proving injected malicious instructions are ignored and consequential clicks cannot run without human approval.

## Suggested tooling

- Python 3.12+
- Playwright (Chromium)
- Pillow (pixel grounding and annotated screenshots)
- Mock test portal (`project/portal/server.py`, pure Python stdlib)
- Isolated VM / container specification (`project/sandbox/`)

No paid LLM API key is required to complete any lab or the capstone.

## How to begin

Read [BUILD.md](BUILD.md#prerequisites-and-setup) once, then open [Module 1](code-along/01-control-modes.md) (or start with the beginner guide in [implementation/README.md](implementation/README.md)).
