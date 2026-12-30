# Module 1: Control Modes (`00:00–01:00`)

**Goal:** Build the mock legacy procurement portal, the redacted audit logger, the 5-workflow classifier, and the live API vs. DOM latency comparison.

## Files to create inside `implementation/learner-agent`

Copy with `python build_stage.py 1 implementation/learner-agent` (from repo root) or create each file matching `project/`:

- `.gitignore`, `.env.example`, `requirements.txt`
- `portal/__init__.py`, `portal/server.py`
- `browser_agent/__init__.py`, `browser_agent/audit.py`
- `data/workflows.json`, `data/expected_modes.json`, `data/decision_matrix.json`
- `browser_agent/control_modes.py`

## Exercise: classify before running

Read `data/workflows.json` and label `WF-01` through `WF-05` as `api`, `dom`, or `screenshot`. Then run:

```bash
python -m browser_agent.control_modes --classify
python -m browser_agent.control_modes --matrix
python -m browser_agent.control_modes --compare
```

## Check

```bash
python ../check.py 1
```

Expect `5/5` workflow accuracy, matching API/DOM request counts (`3`), and `RESULT: PASS`.

Next: [Module 2: Playwright Basics](02-module-2-playwright-basics.md).
