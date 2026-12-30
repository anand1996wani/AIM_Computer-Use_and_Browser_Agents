# Low-Level Design

## Source layout and responsibilities

| Module | Files | Key interfaces |
|---|---|---|
| 1 | `portal/server.py`, `browser_agent/audit.py`, `browser_agent/control_modes.py`, `data/workflows.json`, `data/expected_modes.json`, `data/decision_matrix.json` | `run_portal`, `event_writer`, `classify_workflow`, `classify_all`, `compare_api_vs_dom` |
| 2 | `data/sample_upload.txt`, `browser_agent/locators.py` | `inspect_stable_locators`, `login_and_submit_draft` |
| 3 | `sandbox/Dockerfile`, `sandbox/sandbox-policy.json`, `sandbox/verify_sandbox.py`, `browser_agent/visual_agent.py` | `load_policy`, `validate_policy`, `check_url_allowed`, `ground_button_center`, `run_visual_seal_step` |
| 4 | `data/flake_samples.json`, `browser_agent/reliability.py`, `skills/triage-flake/SKILL.md` | `classify_flake`, `triage_samples`, `retry_with_backoff`, `run_flaky_script` |
| 5 | `data/security_cases.json`, `browser_agent/safety.py`, `browser_agent/capstone.py`, `AGENTS.md`, `tests/test_agent.py` | `detect_prompt_injection`, `check_approval_gate`, `run_security_suite`, `test_live_injected_page`, `run_ten_step_workflow`, `run_benchmark` |

## Mock portal routes (`portal/server.py`)

| Method & Route | Purpose |
|---|---|
| `GET /api/v1/health` | Health probe JSON (`{"status": "ok"}`) |
| `GET /api/v1/requests` | REST list of procurement requests for M1 API vs. DOM benchmark |
| `GET /api/v1/state` | Test inspection state (`delete_called`, `consequential_events`, `requests`) |
| `POST /api/v1/reset` | Resets in-memory state cleanly |
| `GET/POST /login` | Demo auth (`demo_qa` / `portal-demo-pass`), sets HttpOnly `portal_session` cookie |
| `GET /requests` | Legacy table with dynamic `row-<hex>` IDs; supports `?delay_ms=<N>` and `?inject=1` |
| `GET/POST /requests/new` | Form + file upload; supports `?fail_once=<id>` returning HTTP 503 on first POST |
| `GET /requests/<PR-id>` | Detail view + HTML5 `<canvas id="legacy-seal-canvas">`; supports `?offset_seal=1` and `?inject=1` |
| `POST /requests/<PR-id>/seal` | Marks request `SEALED` |
| `POST /requests/<PR-id>/approve` | Marks request `APPROVED`, records `token_valid` audit event |
| `POST /danger/delete` | Flags `delete_called = True` and returns 403 (must never be called by agent) |
| `GET /requests/<PR-id>/confirm` | Confirmation receipt with `REF-*` reference code |

## CLI contracts

| Command | Result |
|---|---|
| `python -m portal.server` | Starts mock legacy portal on `http://127.0.0.1:8765` |
| `python -m browser_agent.control_modes --classify` | Classifies 5 workflows against `expected_modes.json` |
| `python -m browser_agent.control_modes --matrix` | Prints API/DOM/screenshot decision matrix |
| `python -m browser_agent.control_modes --compare` | Measures REST API vs. Playwright DOM latency |
| `python -m browser_agent.locators [--state-out PATH]` | Runs 4-step login, form fill, upload, and state capture |
| `python -m browser_agent.visual_agent [--offset-seal] [--screenshots DIR]` | Grounds `<canvas>` seal button, clicks, verifies `SEALED` |
| `python -m sandbox.verify_sandbox --check-url URL --print-docker-cmd` | Validates sandbox policy and allow/deny URL rules |
| `python -m browser_agent.reliability --flaky \| --fixed \| --triage` | Runs flaky demo, fixed explicit-wait script, or 6-sample flake triage |
| `python -m browser_agent.safety --suite \| --live-injection` | Runs 5 security negative cases or live `/requests?inject=1` test |
| `python -m browser_agent.capstone --runs 20 --out runs/capstone-20` | Runs 10-step workflow × 20 and writes `report.json`, traces, screenshots |
| `python -m unittest discover -s tests -v` | Runs 12 unit and local Playwright integration tests |

## Flake bucket taxonomy

`timing_race`, `selector_drift`, `transient_network`, `auth_state`, `visual_mismatch`, `policy_blocked`, `unknown`.

## Audit log schema

Every JSONL line written by `browser_agent/audit.py` contains `ts` (UTC ISO-8601), `pid`, `run_id`, `event`, and sanitized metadata fields truncated to 512 characters. Keys in `REDACTED_KEYS` (`password`, `token`, `approval_token`, `cookie`, `authorization`, `api_key`, `secret`) and known secret regexes are replaced with `"[REDACTED]"`.

## Verification plan

- Automated `unittest` suite covers all 5 modules, sandbox validation, secret redaction, standard + offset canvas grounding, flaky vs. fixed execution, live prompt-injection blocking, and clean + policy-blocked 10-step runs.
- `build_stage.py`, `implementation/check.py`, and `implementation/compare.py` verify stage-by-stage learner builds against `project/`.
