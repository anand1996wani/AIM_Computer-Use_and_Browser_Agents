# Module 3: Computer-Use UIs (`02:00–03:00`)

**Sub-modules**
- `02:00–02:30` — Screenshot-action loops, coordinate grounding, and visual verification · *Demo: Visual agent on canvas/legacy widget*
- `02:30–03:00` — Sandboxed execution inside isolated VMs/containers and network limits · *Activity: Configure isolated VM permissions*

## Files created in this module

Run `python build_stage.py 3 implementation/learner-agent`, or create:

1. `sandbox/Dockerfile` — non-root container image (`uid=1001`, read-only code/data, writable `/runs`)
2. `sandbox/sandbox-policy.json` — least-privilege filesystem, network, capability, resource, and approval policy
3. `sandbox/verify_sandbox.py` — validates policy rules and tests allow/deny URLs (including `169.254.169.254`)
4. `browser_agent/visual_agent.py` — screenshot → ground → click → screenshot → verify loop for `<canvas id="legacy-seal-canvas">`

## Key logic: closed visual loop

The portal draws **APPROVE SEAL** as raw pixels inside an HTML5 `<canvas>` with zero child DOM buttons. `visual_agent.py` grounds the button dynamically from rendered PNG bytes:

```python
before_png = canvas.screenshot()
grounded = ground_button_center(before_png, target_rgb=GREEN_PENDING)
cx, cy = grounded["center"]
page.mouse.click(box["x"] + cx, box["y"] + cy)
page.wait_for_function("document.getElementById('seal-status').textContent.trim() === 'SEALED'")
after_png = canvas.screenshot()
verified = ground_button_center(after_png, target_rgb=BLUE_SEALED) is not None
```

To plug in a vision LLM later, keep the exact `ground_button_center(png_bytes)` return contract (`bbox` and `center`).

## Run & verify

```bash
python -m browser_agent.visual_agent --screenshots runs/m3-shots
python -m browser_agent.visual_agent --offset-seal
python -m sandbox.verify_sandbox --check-url http://127.0.0.1:8765/requests --check-url http://169.254.169.254/latest/meta-data --check-url https://evil.example.com --print-docker-cmd
python ../check.py 3
```

Notice `--offset-seal` shifts the painted button by 50 pixels horizontally: pixel grounding finds the new centroid cleanly and still verifies `SEALED`.
