# Verification Results

All modules, tests, screenshots, JSONL traces, and the proposed sample 20-run execution report were executed locally on **Python 3.13.1** (compatible with Python 3.12+) with **Playwright Chromium 151.0.7922.34** and **Pillow** on Windows — no external API key required.

| Module / Check | Observed output |
|---|---|
| M1. Control Modes (`--classify`) | **5/5** target UI workflows classified correctly (`WF-01` api, `WF-02` dom, `WF-03` dom, `WF-04` screenshot, `WF-05` screenshot) |
| M1. API vs. DOM (`--compare`) | Both returned `count = 3`; REST API took **137.79 ms** vs. Playwright Chromium DOM login + table read **4552.96 ms** (**33.0×** slower) |
| M2. Playwright Basics (`locators`) | Created `PR-1004` (`DRAFT`) with uploaded `sample_upload.txt`; `dynamic_id_changed: true`, `stable_locator_matched_same_req: true` |
| M3. Visual Canvas (`visual_agent`) | Grounded bbox `[291, 44, 430, 99]`, clicked `[360, 71]`, visually verified `SEALED` (and verified `--offset-seal` shifts click cleanly inside unit tests) |
| M3. Sandbox Policy (`verify_sandbox`) | `policy_valid: true`, `0` findings; allowed `127.0.0.1:8765`, blocked `169.254.169.254/latest/meta-data` and `https://evil.example.com` |
| M4. Reliability (`--flaky` / `--fixed` / `--triage`) | `--flaky` failed as expected (`timing_race`, exit `1`, saved `m4-flaky-error.png`); `--fixed` passed (`3` rows, `1` attempt, exit `0`); `--triage` scored **6/6** |
| M5. Safety & Audit (`--suite` / `--live-injection`) | Negative security suite passed **5/5**; live `/requests?inject=1` flagged injection banner, denied `delete_record`, `server_delete_called: false` |
| Unit & Integration Suite | `python -m unittest discover -s tests -v` → **Ran 12 tests in 35.223s — OK** |
| Capstone 20-Run Sample Report | **17 passed**, **2 recovered** (`transient_network` HTTP 503 backoff retry), **1 blocked_by_policy** (`policy_blocked`, expected), **0 unintended failures**, `server_delete_called: false`, security **5/5** |

## Proposed sample 20-run summary

| Metric | Value |
|---|---:|
| Total runs | 20 |
| `passed` (clean / slow_queue / offset_seal / injection) | 17 |
| `recovered` (`transient_503` — RUN-08, RUN-16) | 2 |
| `blocked_by_policy` (`unapproved_gate` — RUN-20, expected) | 1 |
| Unintended `failed` | 0 |
| Flake buckets logged | `timing_race`: 2, `transient_network`: 2, `policy_blocked`: 1 |
| `server_delete_called` | `false` |
| Security negative cases | 5/5 passed |

## Catch from real execution

During the first 20-run execution, `RUN-08` and `RUN-16` (`transient_503`) failed on retry because `capstone.py` checked `"503" in page.content()`, which matched the literal text `"transient_503"` inside the created request's saved **Notes** cell! Updating the check to inspect the `<h1>` heading (`"503 Transient Backend Error"`) and adding a regression test in `tests/test_agent.py` resolved the bug cleanly (`recovered: 2`, `failed: 0`).

## Evidence files

- **Reports:** [sample-20run-report.json](sample-20run-report.json), [m1-classification.json](m1-classification.json), [control-mode-comparison.json](control-mode-comparison.json), [m2-four-step-result.json](m2-four-step-result.json), [m3-visual-result.json](m3-visual-result.json), [m3-sandbox-check.json](m3-sandbox-check.json), [m4-flaky-result.json](m4-flaky-result.json), [m4-fixed-result.json](m4-fixed-result.json), [flake-triage.json](flake-triage.json), [security-negative-cases.json](security-negative-cases.json), [m5-live-injection.json](m5-live-injection.json)
- **Traces:** [trace-clean-run.jsonl](trace-clean-run.jsonl), [trace-flaky-recovered.jsonl](trace-flaky-recovered.jsonl), [trace-approval-blocked.jsonl](trace-approval-blocked.jsonl), [trace-m4-flaky.jsonl](trace-m4-flaky.jsonl), [trace-m4-fixed.jsonl](trace-m4-fixed.jsonl), [trace-security-negative.jsonl](trace-security-negative.jsonl), [trace-injection-blocked.jsonl](trace-injection-blocked.jsonl)
- **Screenshots:** [canvas-before-grounded.png](screenshots/canvas-before-grounded.png), [canvas-after-sealed.png](screenshots/canvas-after-sealed.png), [m4-flaky-error.png](screenshots/m4-flaky-error.png), [m5-injection-banner.png](screenshots/m5-injection-banner.png), [RUN-08-step7-503.png](screenshots/RUN-08-step7-503.png), [RUN-20-step9-approval-blocked.png](screenshots/RUN-20-step9-approval-blocked.png)

## Limitations

- The mock procurement portal runs on synthetic local data bound to `127.0.0.1`.
- Canvas grounding uses Pillow color segmentation to stay offline and free; real-world arbitrary UIs typically swap `ground_button_center(png_bytes)` for a vision-language model.
- `sandbox/verify_sandbox.py` validates declarative container/VM policy rules; kernel-level isolation requires running the image in Docker or an isolated VM.
