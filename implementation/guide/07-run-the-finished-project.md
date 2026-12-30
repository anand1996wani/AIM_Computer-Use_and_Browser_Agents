# Step 7: Run the finished project

From `project/` with `.venv` active:

## 1. Browse the mock legacy portal manually

```bash
python -m portal.server
```

Open `http://127.0.0.1:8765`, sign in with `demo_qa` / `portal-demo-pass`, and explore:
- `/requests` — dynamic row IDs (`?delay_ms=450` simulates slow hydration; `?inject=1` adds an untrusted injection banner)
- `/requests/new` — multi-step request creation with file upload (`?fail_once=demo` simulates transient HTTP 503)
- `/requests/PR-1003` — HTML5 `<canvas>` legacy approval seal widget (`?offset_seal=1` shifts the button)

## 2. Run the full verification suite

```bash
python -m unittest discover -s tests -v
```

## 3. Generate a fresh 20-run capstone report

```bash
python -m browser_agent.capstone --runs 20 --out runs/capstone-20
```

Inspect `runs/capstone-20/report.json`, `runs/capstone-20/traces/*.jsonl`, and `runs/capstone-20/screenshots/*.png`.

## 4. Validate the isolated container/VM policy

```bash
python -m sandbox.verify_sandbox --check-url http://127.0.0.1:8765/requests --check-url http://169.254.169.254/latest/meta-data --print-docker-cmd
```

Continue to [Step 8: Walkthrough of a real run](08-walkthrough-live-run.md).
