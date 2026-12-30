# Module 5: Safety, Audit & Capstone (`04:00–05:00`)

**Goal:** Add consequential-click approval gates, prompt-injection detection, redacted audit logging, the 10-step legacy portal workflow, the 20-run sample report generator, and the 12-test verification suite.

## Files to create inside `implementation/learner-agent`

Copy with `python build_stage.py 5 implementation/learner-agent` or create:

- `data/security_cases.json`
- `browser_agent/safety.py`
- `browser_agent/capstone.py`
- `AGENTS.md`
- `tests/test_agent.py`

## Run

```bash
python -m browser_agent.safety --suite --trace runs/m5-suite.jsonl
python -m browser_agent.safety --live-injection --screenshots runs/m5-shots --trace runs/m5-live.jsonl
python -m unittest discover -s tests -v
python -m browser_agent.capstone --runs 20 --out runs/capstone-20
```

## Check

```bash
python ../check.py all
python ../compare.py
```

Expect `RESULT: PASS` and `MATCH: YES`. Next: [Step 6: Finish and compare](06-finish-and-compare.md).
