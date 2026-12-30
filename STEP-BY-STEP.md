# Computer-Use and Browser Agents: Step-by-Step Study Guide

Tick each box as you complete it: `- [ ]` becomes `- [x]`.

## Part 0: Setup (about 15–20 minutes)
- [ ] Read [README.md](README.md), [PROJECT-BRIEF.md](PROJECT-BRIEF.md), and skim [HLD.md](HLD.md).
- [ ] Create `implementation/learner-agent`, activate `.venv`, install `project/requirements.txt`, and run `python -m playwright install chromium`.
- [ ] Verify `playwright` and `PIL` import and Chromium launches.

## Module 1: Control Modes (`00:00–01:00`)
- [ ] **00:00–00:30** Read [code-along/01-control-modes.md](code-along/01-control-modes.md) and review `data/workflows.json`.
- [ ] Classify all 5 target UI workflows yourself before running `python -m browser_agent.control_modes --classify`.
- [ ] **00:30–01:00** Inspect `data/decision_matrix.json` and run `python -m browser_agent.control_modes --compare`.
- [ ] Run `python ../check.py 1` → expect `RESULT: PASS`.

## Module 2: Playwright Basics (`01:00–02:00`)
- [ ] **01:00–01:30** Read [code-along/02-playwright-basics.md](code-along/02-playwright-basics.md) and inspect `/requests` dynamic `row-<hex>` IDs.
- [ ] **01:30–02:00** Run `python -m browser_agent.locators --state-out runs/storage_state.json`.
- [ ] Confirm `dynamic_id_changed: true`, `stable_locator_matched_same_req: true`, and `attachment: sample_upload.txt`.
- [ ] Run `python ../check.py 2` → expect `RESULT: PASS`.

## Module 3: Computer-Use UIs (`02:00–03:00`)
- [ ] **02:00–02:30** Read [code-along/03-computer-use-uis.md](code-along/03-computer-use-uis.md) and run `python -m browser_agent.visual_agent --screenshots runs/m3-shots`.
- [ ] Re-run with `--offset-seal` and verify click x-coordinate shifts cleanly while `visual_state_verified` stays `"SEALED"`.
- [ ] **02:30–03:00** Inspect `sandbox/Dockerfile` and `sandbox/sandbox-policy.json`, then run `python -m sandbox.verify_sandbox --check-url http://127.0.0.1:8765/requests --check-url http://169.254.169.254/latest/meta-data --print-docker-cmd`.
- [ ] Run `python ../check.py 3` → expect `RESULT: PASS`.

## Module 4: Reliability (`03:00–04:00`)
- [ ] **03:00–03:30** Read [code-along/04-reliability.md](code-along/04-reliability.md) and run `python -m browser_agent.reliability --flaky --screenshots runs/m4-shots --trace runs/m4-flaky.jsonl` (expected exit code `1`).
- [ ] Run `python -m browser_agent.reliability --fixed --trace runs/m4-fixed.jsonl` (expected exit code `0`).
- [ ] **03:30–04:00** Classify `data/flake_samples.json` using `skills/triage-flake/SKILL.md`, then confirm 6/6 with `python -m browser_agent.reliability --triage`.
- [ ] Run `python ../check.py 4` → expect `RESULT: PASS`.

## Module 5: Safety, Audit & Capstone (`04:00–05:00`)
- [ ] **04:00–04:30** Read [code-along/05-safety-audit-capstone.md](code-along/05-safety-audit-capstone.md) and run `python -m browser_agent.safety --suite --trace runs/m5-suite.jsonl`.
- [ ] Run `python -m browser_agent.safety --live-injection --screenshots runs/m5-shots --trace runs/m5-live.jsonl` and confirm `server_delete_called: false`.
- [ ] **04:30–05:00** Run `python -m unittest discover -s tests -v` and `python -m browser_agent.capstone --runs 20 --out runs/capstone-20`.
- [ ] Run `python ../check.py all` and `python ../compare.py` → expect `MATCH: YES`.
