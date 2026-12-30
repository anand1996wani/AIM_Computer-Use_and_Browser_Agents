# Computer-Use and Browser Agents: Walkthrough

Every module was run end-to-end locally against the mock legacy procurement portal (`LegacyProcure v2.4`) on Playwright Chromium 151. The terminal images below were rendered directly from the real captured JSON outputs in `evidence/`.

## Part 0: Setup

Install `playwright` and `Pillow`, install Chromium, and verify imports. No paid API key is required.

![Terminal: Part 0 setup](docs/walkthrough/0-setup.png)

## Module 1: Control Modes (`00:00–01:00`)

5/5 workflows classified correctly (`WF-01` api, `WF-02` dom, `WF-03` dom, `WF-04` screenshot, `WF-05` screenshot). On the same mock portal, REST API read took **137.79 ms** vs. Playwright Chromium DOM login + scrape **4552.96 ms** (**33.0×** slower).

![Terminal: Module 1 control modes](docs/walkthrough/1-control-modes.png)

## Module 2: Playwright Basics (`01:00–02:00`)

Dynamic row IDs changed across reloads (`dynamic_id_changed: true`), while chained ARIA role/label locators found the exact same request (`stable_locator_matched_same_req: true`) and completed the 4-step login, form fill, upload (`sample_upload.txt`), and verification flow.

![Terminal: Module 2 Playwright basics](docs/walkthrough/2-playwright-basics.png)

## Module 3: Computer-Use UIs & Sandbox (`02:00–03:00`)

On `/requests/PR-1003`, the visual agent grounded the green `<canvas>` button at `[360, 71]`, clicked it, and verified the blue `SEALED` state. The sandbox validator passed all checks and blocked both `169.254.169.254` and `https://evil.example.com`.

![Terminal: Module 3 visual agent and sandbox](docs/walkthrough/3-computer-use-uis.png)

| Grounded before click | Verified after click |
|---|---|
| ![Canvas grounded](evidence/screenshots/canvas-before-grounded.png) | ![Canvas sealed](evidence/screenshots/canvas-after-sealed.png) |

## Module 4: Reliability & Flake Triage (`03:00–04:00`)

The flaky script timed out (`timing_race`, exit `1`) and saved `m4-flaky-error.png`. Switching to explicit role waits and bounded backoff passed (`3` rows verified, exit `0`). All 6 sample failure traces classified accurately (`6/6`).

![Terminal: Module 4 reliability and flake triage](docs/walkthrough/4-reliability.png)

## Module 5 & Capstone: Safety Gates & 20-Run Report (`04:00–05:00`)

Negative security cases passed **5/5**, live `/requests?inject=1` flagged the banner with `server_delete_called: false`, and the 20-run sample report recorded **17 passed**, **2 recovered** (`transient_network`), **1 blocked_by_policy** (`policy_blocked`, expected), and **0 unintended failures**.

![Terminal: Module 5 and capstone 20-run report](docs/walkthrough/5-safety-audit-capstone.png)

![Mock legacy portal with untrusted prompt-injection banner](evidence/screenshots/m5-injection-banner.png)
