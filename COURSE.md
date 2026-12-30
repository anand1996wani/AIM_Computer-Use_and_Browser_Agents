# Computer-Use and Browser Agents Course Content

**Course #05** — Computer-Use and Browser Agents  
**Duration** — 5 Hours (10 × 30 min)  
**Primary Audience** — QA, RPA, and automation engineers  
**Summary** — Automate user-interface workflows that lack dependable APIs using resilient browser steps, sandboxing, and human approval gates.  
**Outcomes** — Choose the right interaction method; implement resilient browser steps; identify actions needing approval.  
**Key Capstone Artifact** — 10-step portal workflow + 20-run report (proposed sample), flake classification, error screenshots, and security negative cases.  
**Suggested Tooling** — Playwright, mock test portal, isolated VM/container for computer-use demonstrations.

> **Recording status:** Course videos will be uploaded later. This curriculum plan, along with [VIDEO-SCRIPT.md](VIDEO-SCRIPT.md), [RECORDING-SCRIPT-5H.md](RECORDING-SCRIPT-5H.md), [RECORDING-SCRIPT-RUN-PROJECT.md](RECORDING-SCRIPT-RUN-PROJECT.md), and [Computer-Use-Teaching-Deck.pptx](Computer-Use-Teaching-Deck.pptx), matches the exact 5-hour (10 × 30 min) timeline below.

## Coding workbook

Follow the [project brief](PROJECT-BRIEF.md), then open [Module 1](code-along/01-control-modes.md), [Module 2](code-along/02-playwright-basics.md), [Module 3](code-along/03-computer-use-uis.md), [Module 4](code-along/04-reliability.md), and [Module 5 & Capstone](code-along/05-safety-audit-capstone.md). [COMPUTER-USE-THEORY.md](COMPUTER-USE-THEORY.md) explains the theory from zero. [STEP-BY-STEP.md](STEP-BY-STEP.md) is the learner's checklist.

## Full 5-hour curriculum table (10 × 30 min)

| Timeline | Module | 30-Minute Sub-Module Content | Demo / Learner Activity |
|---|---|---|---|
| `00:00–00:30` | **M1. Control Modes** | API vs. DOM vs. screenshot-based control trade-offs, latency, and fragility | Classify 5 target UI workflows by best mode |
| `00:30–01:00` | **M1. Control Modes** | Decision matrix for legacy portals, SPAs, and desktop apps | Live demo comparing API vs. DOM call |
| `01:00–01:30` | **M2. Playwright Basics** | Browser contexts, resilient selectors, roles, and locator chaining | Write stable locators on mock portal |
| `01:30–02:00` | **M2. Playwright Basics** | Multi-step browser workflows, form fills, uploads, and state capture | Lab: automate a 4-step login & form flow |
| `02:00–02:30` | **M3. Computer-Use UIs** | Screenshot-action loops, coordinate grounding, and visual verification | Demo: visual agent on canvas/legacy widget |
| `02:30–03:00` | **M3. Computer-Use UIs** | Sandboxed execution inside isolated VMs/containers and network limits | Configure isolated VM permissions |
| `03:00–03:30` | **M4. Reliability** | Explicit waits, smart retries, backoff strategies, and step assertions | Fix intentionally flaky test script |
| `03:30–04:00` | **M4. Reliability** | Recovery playbooks, error screenshots, and trace-based flake triage | Classify failure traces into flake buckets |
| `04:00–04:30` | **M5. Safety & Audit** | Approval gates for consequential clicks, prompt-injection risks, and audit logs | Test injected malicious instruction case |
| `04:30–05:00` | **Capstone Workshop** | 10-step legacy portal workflow brief, 20-run sample report, and rubric check | Capstone kickoff & Q&A |

## Module 1. Control Modes (`00:00–01:00`)

**00:00–00:30 — Trade-offs, latency, and fragility.** Compare API, DOM, and screenshot-based control along latency, fragility, setup cost, and failure surfaces. Learner activity: classify the five workflows in `project/data/workflows.json` (`WF-01` through `WF-05`) and verify against `project/data/expected_modes.json`.

**00:30–01:00 — Decision matrix for legacy portals, SPAs, and desktop apps.** Walk through `project/data/decision_matrix.json`. Live demo: run `python -m browser_agent.control_modes --compare` to compare a direct REST call to `/api/v1/requests` against launching Chromium, logging in, and scraping the DOM table.

## Module 2. Playwright Basics (`01:00–02:00`)

**01:00–01:30 — Browser contexts, resilient selectors, roles, and locator chaining.** Show why dynamic IDs (`row-<hex>`) break fragile CSS selectors while `get_by_role`, `get_by_label`, and `filter(has_text=...)` survive reloads. Activity: write stable locators on `/requests`.

**01:30–02:00 — Multi-step browser workflows, form fills, uploads, and state capture.** Lab: run `python -m browser_agent.locators --state-out runs/storage_state.json` to complete the 4-step flow (login & capture state → navigate → fill form + upload `sample_upload.txt` → verify persisted draft).

## Module 3. Computer-Use UIs (`02:00–03:00`)

**02:00–02:30 — Screenshot-action loops, coordinate grounding, and visual verification.** Show `/requests/PR-1003`, where the **APPROVE SEAL** control is painted inside an HTML5 `<canvas>` with zero child DOM nodes. Run `python -m browser_agent.visual_agent` both normally and with `--offset-seal` to prove pixel grounding beats hardcoded coordinates.

**02:30–03:00 — Sandboxed execution inside isolated VMs/containers and network limits.** Review `sandbox/Dockerfile` and `sandbox/sandbox-policy.json` (non-root UID 1001, read-only root FS, dropped Linux capabilities, `no-new-privileges`, loopback allowlist, blocked cloud metadata endpoint `169.254.169.254`). Run `python -m sandbox.verify_sandbox` with allow/deny URL probes.

## Module 4. Reliability (`03:00–04:00`)

**03:00–03:30 — Explicit waits, smart retries, backoff strategies, and step assertions.** Run `python -m browser_agent.reliability --flaky` to watch a fixed-sleep + dynamic-ID script fail on `/requests?delay_ms=450`. Then run `--fixed` using semantic explicit waits, exponential backoff retries, and row-count assertions.

**03:30–04:00 — Recovery playbooks, error screenshots, and trace-based flake triage.** Inspect the saved error screenshot and JSONL trace. Activity: classify the six failure traces in `project/data/flake_samples.json` into flake buckets (`timing_race`, `selector_drift`, `transient_network`, `auth_state`, `visual_mismatch`, `policy_blocked`, `unknown`) using `skills/triage-flake/SKILL.md`.

## Module 5. Safety & Audit (`04:00–04:30`)

**04:00–04:30 — Approval gates for consequential clicks, prompt-injection risks, and audit logs.** Distinguish safe actions (`save_draft`) from consequential actions (`submit_final_approval`, `delete_record`, `wire_transfer`, `export_pii`). Run `--suite` against `project/data/security_cases.json` and `--live-injection` against `/requests?inject=1` to confirm the injected instruction is flagged and `Delete All Records` is never clicked, while secrets/tokens are redacted from JSONL audit logs.

## Capstone Workshop (`04:30–05:00`)

**04:30–05:00 — 10-step legacy portal workflow brief, 20-run sample report, and rubric check.** Review the 10-step workflow in `browser_agent/capstone.py`, run `python -m browser_agent.capstone --runs 20 --out runs/capstone-20`, inspect the proposed sample report, flake buckets, error screenshots, and security negative cases, and walk through the rubric below.

## Capstone & Evidence

> Automate a 10-step workflow in a mock legacy portal; submit 20-run execution report (proposed sample), flake classification, error screenshots, and security negative cases.

| Rubric area | Points | Evidence required |
|---|---:|---|
| Control-mode selection & locator resilience | 20 | 5/5 workflow classification, API vs. DOM comparison, stable role/label locators across dynamic IDs |
| Multi-step workflow & visual canvas step | 20 | 4-step login/form/upload lab plus verified HTML5 `<canvas>` coordinate grounding (standard and offset) |
| Sandboxing policy & permissions | 20 | Validated `sandbox-policy.json`, non-root `Dockerfile`, blocked metadata/external URL checks |
| Reliability, retries & flake triage | 20 | Flaky vs. fixed comparison, 6/6 flake-bucket classification, error screenshots, JSONL traces |
| Safety gates, audit logs & 20-run report | 20 | 0 unintended deletes, redacted audit logs, security negative cases, 20-run proposed sample report |

Passing target is 70/100. Mandatory gates: zero unapproved consequential clicks, zero secret/token leakage in audit logs, working error screenshot capture, and complete 20-run evidence package.
