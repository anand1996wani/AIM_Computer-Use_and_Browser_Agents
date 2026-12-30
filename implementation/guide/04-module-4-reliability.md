# Module 4: Reliability (`03:00–04:00`)

**Goal:** Replace fragile waits with explicit waits, smart retries, exponential backoff, step assertions, error screenshots, and trace-based flake classification.

## Files to create inside `implementation/learner-agent`

Copy with `python build_stage.py 4 implementation/learner-agent` or create:

- `data/flake_samples.json`
- `browser_agent/reliability.py`
- `skills/triage-flake/SKILL.md`

## Run

```bash
python -m browser_agent.reliability --flaky --screenshots runs/m4-shots --trace runs/m4-flaky.jsonl
python -m browser_agent.reliability --fixed --trace runs/m4-fixed.jsonl
python -m browser_agent.reliability --triage
```

Expected: `--flaky` exits `1` and writes `runs/m4-shots/m4-flaky-error.png`; `--fixed` exits `0` with `rows_verified: 3`; `--triage` scores `6/6`.

## Check

```bash
python ../check.py 4
```

Expect `RESULT: PASS`. Next: [Module 5: Safety, Audit & Capstone](05-module-5-safety-audit-capstone.md).
