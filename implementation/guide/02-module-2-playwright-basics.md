# Module 2: Playwright Basics (`01:00–02:00`)

**Goal:** Use isolated browser contexts, resilient ARIA role/label locators, chained filters across dynamic row IDs, multi-step form fills, file upload, and session state capture.

## Files to create inside `implementation/learner-agent`

Copy with `python build_stage.py 2 implementation/learner-agent` or create:

- `data/sample_upload.txt`
- `browser_agent/locators.py`

## Run

```bash
python -m browser_agent.locators --state-out runs/storage_state.json
```

Verify the JSON output shows:
- `"dynamic_id_changed": true`
- `"stable_locator_matched_same_req": true`
- `"attachment": "sample_upload.txt"`
- `"status": "DRAFT"`
- `"storage_state_saved": true`

## Check

```bash
python ../check.py 2
```

Expect `RESULT: PASS`. Next: [Module 3: Computer-Use UIs](03-module-3-computer-use-uis.md).
