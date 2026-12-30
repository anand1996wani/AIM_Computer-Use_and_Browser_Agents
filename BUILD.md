# Build the Computer-Use and Browser Agents Project From Scratch

Use the [code-along chapters](README.md) for complete walkthroughs of every file. This guide provides the shorter setup and verification checklist.

Each module adds files to the same learner folder (`implementation/learner-agent`). Its exit check verifies only the modules completed so far.

## Prerequisites and setup

Use Python 3.12+ on macOS, Linux, or Windows, a text editor (VS Code recommended), and Playwright Chromium. **No paid API key is required.**

| Task | macOS or Linux | Windows PowerShell |
|---|---|---|
| Create environment | `python3 -m venv .venv` | `py -3.12 -m venv .venv` |
| Activate | `source .venv/bin/activate` | `.\.venv\Scripts\Activate.ps1` |
| Install packages | `python -m pip install -r project/requirements.txt` | `python -m pip install -r project/requirements.txt` |
| Install browser | `python -m playwright install chromium` | `python -m playwright install chromium` |

Confirm your environment:

    python -c "import playwright, PIL; print('ready')"

To copy exact reference files for a module instead of typing them, run from the repository root:

    python build_stage.py <1-5> implementation/learner-agent

The helper refuses to overwrite files you have modified.

## Module 1. Control Modes (`00:00–01:00`)

**Deliverable** — Mock legacy portal, audit writer, workflow classifier, decision matrix, and live API vs. DOM comparison.

1. Run `python build_stage.py 1 implementation/learner-agent` (or create the files from [code-along/01-control-modes.md](code-along/01-control-modes.md)).
2. From `implementation/learner-agent`:

       python -m browser_agent.control_modes --classify
       python -m browser_agent.control_modes --matrix
       python -m browser_agent.control_modes --compare
       python ../check.py 1

   Expect 5/5 workflow classification accuracy (`WF-01` api, `WF-02` dom, `WF-03` dom, `WF-04` screenshot, `WF-05` screenshot) and matching counts between REST API and Playwright DOM with significantly lower API latency.

## Module 2. Playwright Basics (`01:00–02:00`)

**Deliverable** — Resilient role/label locators across dynamic IDs and 4-step login, form fill, upload, and state capture.

1. Copy/create `data/sample_upload.txt` and `browser_agent/locators.py`.
2. Run:

       python -m browser_agent.locators --state-out runs/storage_state.json
       python ../check.py 2

   Expect `"dynamic_id_changed": true`, `"stable_locator_matched_same_req": true`, `"attachment": "sample_upload.txt"`, and `"status": "DRAFT"`.

## Module 3. Computer-Use UIs (`02:00–03:00`)

**Deliverable** — Pixel-grounded screenshot-action loop on HTML5 `<canvas>` and validated isolated VM/container policy.

1. Copy/create `sandbox/Dockerfile`, `sandbox/sandbox-policy.json`, `sandbox/verify_sandbox.py`, and `browser_agent/visual_agent.py`.
2. Run:

       python -m browser_agent.visual_agent --screenshots runs/m3-shots
       python -m browser_agent.visual_agent --offset-seal
       python -m sandbox.verify_sandbox --check-url http://127.0.0.1:8765/requests --check-url http://169.254.169.254/latest/meta-data --print-docker-cmd
       python ../check.py 3

   Expect both standard and offset canvas runs to report `"visual_state_verified": "SEALED"` with different click x-coordinates, and the sandbox policy to allow `127.0.0.1:8765` while blocking `169.254.169.254`.

## Module 4. Reliability (`03:00–04:00`)

**Deliverable** — Explicit waits, bounded retries with exponential backoff, error screenshots, and trace-based flake triage.

1. Copy/create `data/flake_samples.json`, `browser_agent/reliability.py`, and `skills/triage-flake/SKILL.md`.
2. Run:

       python -m browser_agent.reliability --flaky --screenshots runs/m4-shots --trace runs/m4-flaky.jsonl
       python -m browser_agent.reliability --fixed --trace runs/m4-fixed.jsonl
       python -m browser_agent.reliability --triage
       python ../check.py 4

   Expect `--flaky` to exit 1 with a saved error screenshot, `--fixed` to exit 0 with 3 rows verified, and `--triage` to score 6/6.

## Module 5. Safety, Audit & Capstone (`04:00–05:00`)

**Deliverable** — Consequential-click approval gates, prompt-injection detection, redacted audit logs, 10-step workflow, 20-run sample report, and test suite.

1. Copy/create `data/security_cases.json`, `browser_agent/safety.py`, `browser_agent/capstone.py`, `AGENTS.md`, and `tests/test_agent.py`.
2. Run:

       python -m browser_agent.safety --suite --trace runs/m5-suite.jsonl
       python -m browser_agent.safety --live-injection --screenshots runs/m5-shots --trace runs/m5-live.jsonl
       python -m unittest discover -s tests -v
       python -m browser_agent.capstone --runs 20 --out runs/capstone-20
       python ../check.py all
       python ../compare.py

   Expect 5/5 security negative cases passed, `server_delete_called: false`, 12/12 unit & integration tests passing, 0 unintended failures in the 20-run report, and `MATCH: YES` from `compare.py`.

## Your submission

Provide your project files (never `.env` or `storage_state.json`), Python/Playwright version, your 20-run `report.json`, flake classification summary, representative error/grounding screenshots, and security negative case outcomes.
