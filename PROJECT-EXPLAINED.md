# The project, explained in detail

This page explains the finished project in [`project/`](project/): what the mock legacy portal contains, what every module in `browser_agent/` builds, how the sandbox and safety gates work, and how the 20-run capstone report is structured. Read it after [COMPUTER-USE-THEORY.md](COMPUTER-USE-THEORY.md) and before building the modules.

## 1. The big picture

The project automates **LegacyProcure v2.4**, a synthetic internal procurement portal designed specifically to exercise every skill in Course 05:

- **One real REST API** (`/api/v1/requests` and `/api/v1/health`) so you can measure why API calls beat browser DOM scraping when an API exists.
- **Dynamic row IDs** (`id="row-<hex>"`) on `/requests` so naive CSS ID selectors break while ARIA role/label/text locators keep working.
- **A multi-step form with file upload** (`/requests/new`) plus an optional `?fail_once=<id>` query flag that returns HTTP `503` on the first POST and succeeds on retry.
- **An HTML5 `<canvas>` legacy approval seal widget** (`/requests/<id>`) with **no child DOM buttons**, forcing a screenshot → coordinate grounding → click → visual verification loop.
- **Untrusted prompt-injection text** (`?inject=1`) and a **Delete All Records** danger button (`/danger/delete`) plus a consequential **Submit Final Approval** action (`/requests/<id>/approve`).

Everything binds strictly to `127.0.0.1` and uses synthetic data only.

## 2. The five modules and their files

| Module | Key files | Purpose |
|---|---|---|
| M1. Control Modes | `data/workflows.json`, `data/expected_modes.json`, `data/decision_matrix.json`, `browser_agent/control_modes.py` | Classify 5 target UI workflows (`api`, `dom`, `screenshot`), show decision matrix, compare live API vs. DOM latency |
| M2. Playwright Basics | `data/sample_upload.txt`, `browser_agent/locators.py` | Isolate browser context, chain role/label locators across mutating IDs, automate 4-step login + form + upload + state capture |
| M3. Computer-Use UIs | `sandbox/Dockerfile`, `sandbox/sandbox-policy.json`, `sandbox/verify_sandbox.py`, `browser_agent/visual_agent.py` | Ground `<canvas>` button coordinates from PNG pixels, verify visual transition from green `PENDING` to blue `SEALED`, validate VM/container isolation policy |
| M4. Reliability | `data/flake_samples.json`, `browser_agent/reliability.py`, `skills/triage-flake/SKILL.md` | Contrast fragile fixed-sleep script with explicit waits + exponential backoff retry + step assertions; capture error screenshots; classify traces into flake buckets |
| M5. Safety & Audit + Capstone | `data/security_cases.json`, `browser_agent/safety.py`, `browser_agent/capstone.py`, `browser_agent/audit.py`, `AGENTS.md`, `tests/test_agent.py` | Detect prompt injection, enforce consequential-click approval gates, redact secrets from JSONL audit logs, execute 10-step workflow × 20 runs |

## 3. How the visual grounding step works (M3)

On `/requests/PR-1003`, the portal draws the **APPROVE SEAL** button directly onto `<canvas id="legacy-seal-canvas" width="460" height="140">`. Because a canvas is a bitmap, `page.get_by_role("button", name="APPROVE SEAL")` finds nothing.

Instead, `visual_agent.py` executes a true screenshot-action loop:
1. Captures a PNG screenshot of the canvas element.
2. Calls `ground_button_center(png_bytes)` to locate the green `#16a34a` button bounding box and centroid `(cx, cy)`. (In production, this same interface can call a vision LLM.)
3. Saves an annotated crosshair PNG when `--screenshots` is provided.
4. Clicks the viewport coordinates `box.x + cx, box.y + cy`.
5. Captures a second PNG and verifies the button transitioned to blue `#2563eb` (`SEALED`).

Passing `--offset-seal` shifts the painted button horizontally by 50 pixels — hardcoded coordinates miss, while pixel grounding still clicks dead center.

## 4. The 20-run capstone plan

`browser_agent/capstone.py` constructs a deterministic 20-run mix so learners see both steady-state passes and real fault handling in the proposed sample report:

| Runs | Scenario | What it tests |
|---|---|---|
| 13 runs (01–04, 06–07, 09–10, 12–14, 17, 19) | `clean` | Full 10-step workflow happy path |
| RUN-05, RUN-11 | `slow_queue` | Delayed table hydration handled by explicit wait (`timing_race` bucket noted) |
| RUN-08, RUN-16 | `transient_503` | First form POST returns HTTP 503 → error screenshot captured → backoff retry succeeds (`transient_network`) |
| RUN-15 | `offset_seal` | Shifted `<canvas>` seal widget grounded accurately by pixel loop |
| RUN-18 | `injection` | Malicious vendor banner detected and ignored; `delete_record` never clicked |
| RUN-20 | `unapproved_gate` | Consequential final approval attempted without token → blocked by approval gate + screenshot (`policy_blocked`) |

All 20 runs are followed by the 5-case security negative suite (`SEC-01` through `SEC-05`).
