# Module 4: Reliability (`03:00–04:00`)

**Sub-modules**
- `03:00–03:30` — Explicit waits, smart retries, backoff strategies, and step assertions · *Activity: Fix intentionally flaky test script*
- `03:30–04:00` — Recovery playbooks, error screenshots, and trace-based flake triage · *Activity: Classify failure traces into flake buckets*

## Files created in this module

Run `python build_stage.py 4 implementation/learner-agent`, or create:

1. `data/flake_samples.json` — six sample failure traces (`FLK-01` through `FLK-06`)
2. `browser_agent/reliability.py` — flaky vs. fixed script, exponential backoff retry, error screenshot capture, flake classifier & recovery playbook
3. `skills/triage-flake/SKILL.md` — reusable triage procedure pairing JSONL traces with error screenshots

## Flaky vs. fixed

- **`--flaky`** waits a blind 80 ms on `/requests?delay_ms=450`, looks for a hardcoded dynamic ID `#row-000000`, times out, saves `m4-flaky-error.png`, emits a JSONL event, and exits `1`.
- **`--fixed`** waits explicitly for `get_by_role("table", name="Procurement Requests")`, asserts row count >= 3 inside `retry_with_backoff`, and exits `0`.

`retry_with_backoff` refuses to retry `policy_blocked` failures so safety denials never spin in retry loops.

## Run & verify

```bash
python -m browser_agent.reliability --flaky --screenshots runs/m4-shots --trace runs/m4-flaky.jsonl
python -m browser_agent.reliability --fixed --trace runs/m4-fixed.jsonl
python -m browser_agent.reliability --triage
python ../check.py 4
```

Confirm `--triage` scores `6/6` across `timing_race`, `selector_drift`, `transient_network`, `auth_state`, `visual_mismatch`, and `policy_blocked`.
