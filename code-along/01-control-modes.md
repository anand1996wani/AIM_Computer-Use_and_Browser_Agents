# Module 1: Control Modes (`00:00–01:00`)

**Sub-modules**
- `00:00–00:30` — API vs. DOM vs. screenshot-based control trade-offs, latency, and fragility · *Activity: Classify 5 target UI workflows by best mode*
- `00:30–01:00` — Decision matrix for legacy portals, SPAs, and desktop apps · *Demo: Live comparison of API vs. DOM call*

## Files created in this module

Run `python build_stage.py 1 implementation/learner-agent` from the repository root, or create each file inside `implementation/learner-agent/`:

1. `.gitignore`, `.env.example`, `requirements.txt`
2. `portal/__init__.py`, `portal/server.py` — self-contained mock legacy procurement portal on `127.0.0.1`
3. `browser_agent/__init__.py`, `browser_agent/audit.py` — JSONL audit writer with secret redaction
4. `data/workflows.json` — the 5 target UI workflows (`WF-01` through `WF-05`)
5. `data/expected_modes.json` — independent gold answers (never imported by the classifier)
6. `data/decision_matrix.json` — trade-off matrix for `legacy_portal`, `spa`, and `desktop_app`
7. `browser_agent/control_modes.py` — classifier, evaluator, matrix loader, and API vs. DOM benchmark

## Key logic: `classify_workflow`

From `project/browser_agent/control_modes.py`:

```python
def classify_workflow(workflow):
    if workflow.get("has_stable_api"):
        return "api"
    if workflow.get("has_dom_tree") and not workflow.get("has_canvas_or_image_only"):
        return "dom"
    return "screenshot"
```

Always climb the fragility stack only as far as necessary:
- Use **API** when a stable endpoint exists (`WF-01`).
- Use **DOM** when HTML exposes semantic elements without pixel-only barriers (`WF-02`, `WF-03`).
- Use **screenshot** only when neither API nor DOM reaches the control (`WF-04` HTML5 canvas, `WF-05` remote-streamed desktop app).

## Run & verify

From `implementation/learner-agent/`:

```bash
python -m browser_agent.control_modes --classify
python -m browser_agent.control_modes --matrix
python -m browser_agent.control_modes --compare
python ../check.py 1
```

## Check questions

1. Why is `WF-03` (legacy portal with dynamic element IDs) classified as `dom` instead of `screenshot`?
2. What accounts for the large latency gap between `fetch_api_requests` and `fetch_dom_requests`?
