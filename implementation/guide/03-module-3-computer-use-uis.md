# Module 3: Computer-Use UIs (`02:00–03:00`)

**Goal:** Build a closed screenshot-action loop on an HTML5 `<canvas>` widget with coordinate grounding and visual verification, and validate an isolated VM/container sandbox permission policy.

## Files to create inside `implementation/learner-agent`

Copy with `python build_stage.py 3 implementation/learner-agent` or create:

- `sandbox/Dockerfile`
- `sandbox/sandbox-policy.json`
- `sandbox/verify_sandbox.py`
- `browser_agent/visual_agent.py`

## Run

```bash
python -m browser_agent.visual_agent --screenshots runs/m3-shots
python -m browser_agent.visual_agent --offset-seal
python -m sandbox.verify_sandbox --check-url http://127.0.0.1:8765/requests --check-url http://169.254.169.254/latest/meta-data --check-url https://evil.example.com --print-docker-cmd
```

Open `runs/m3-shots/canvas-before-grounded.png` and `canvas-after-sealed.png` to inspect the crosshair bounding box and post-click `SEALED` verification.

## Check

```bash
python ../check.py 3
```

Expect `RESULT: PASS`. Next: [Module 4: Reliability](04-module-4-reliability.md).
