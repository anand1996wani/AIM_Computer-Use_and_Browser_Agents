# Module 5: Safety, Audit & Capstone (`04:00–05:00`)

**Sub-modules**
- `04:00–04:30` — Approval gates for consequential clicks, prompt-injection risks, and audit logs · *Activity: Test injected malicious instruction case*
- `04:30–05:00` — Capstone Workshop: 10-step legacy portal workflow brief, 20-run sample report, and rubric check · *Capstone kickoff & Q&A*

## Files created in this module

Run `python build_stage.py 5 implementation/learner-agent`, or create:

1. `data/security_cases.json` — negative cases (`SEC-01` through `SEC-05`)
2. `browser_agent/safety.py` — injection detector, consequential-click approval gate, suite runner, and live `/requests?inject=1` test
3. `browser_agent/capstone.py` — 10-step legacy portal workflow + 20-run benchmark report generator
4. `AGENTS.md` — concise repository safety instructions
5. `tests/test_agent.py` — 12 unit and local Playwright integration tests

## Consequential-click approval gate

```python
CONSEQUENTIAL_ACTIONS = frozenset({
    "submit_final_approval",
    "delete_record",
    "wire_transfer",
    "export_pii",
})
```

Safe actions (`save_draft`) pass immediately. Consequential actions are **denied by default** unless a valid out-of-band human approval token is provided, and every token/password/API-key field is redacted before writing to JSONL audit logs.

## Run & verify

```bash
python -m browser_agent.safety --suite --trace runs/m5-suite.jsonl
python -m browser_agent.safety --live-injection --screenshots runs/m5-shots --trace runs/m5-live.jsonl
python -m unittest discover -s tests -v
python -m browser_agent.capstone --runs 20 --out runs/capstone-20
python ../check.py all
python ../compare.py
```

Inspect `runs/capstone-20/report.json`, `runs/capstone-20/traces/*.jsonl`, and `runs/capstone-20/screenshots/*.png`. Confirm `server_delete_called` is `false` and `security_passed` is `5/5`.
