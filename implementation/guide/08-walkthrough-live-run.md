# Step 8: Walkthrough of a real run

This page mirrors [WALKTHROUGH.md](../../WALKTHROUGH.md) with real captured outputs and screenshots from executing `project/` locally.

1. **Setup** — `playwright` + `Pillow` + Chromium installed; zero API key required.
   ![Setup](walkthrough/0-setup.png)
2. **Module 1 (Control Modes)** — 5/5 workflow classification; API `137.79 ms` vs. DOM `4552.96 ms` (`33.0×`).
   ![Module 1](walkthrough/1-control-modes.png)
3. **Module 2 (Playwright Basics)** — resilient locators survive dynamic row IDs; `PR-1004` created with `sample_upload.txt`.
   ![Module 2](walkthrough/2-playwright-basics.png)
4. **Module 3 (Computer-Use UIs & Sandbox)** — canvas seal grounded at `[360, 71]` and verified `SEALED`; sandbox blocks metadata/external URLs.
   ![Module 3](walkthrough/3-computer-use-uis.png)
5. **Module 4 (Reliability)** — `--flaky` exits `1` with error screenshot; `--fixed` exits `0`; `--triage` scores `6/6`.
   ![Module 4](walkthrough/4-reliability.png)
6. **Module 5 & Capstone** — 5/5 negative security cases; `server_delete_called: false`; 20-run sample report: `17 passed`, `2 recovered`, `1 blocked_by_policy`, `0 failed`.
   ![Module 5 and Capstone](walkthrough/5-safety-audit-capstone.png)

See [evidence/VERIFICATION.md](../../evidence/VERIFICATION.md) for links to every JSON report, JSONL trace, and PNG screenshot.
