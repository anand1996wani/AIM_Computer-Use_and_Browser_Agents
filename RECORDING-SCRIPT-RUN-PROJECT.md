# Recording Script: Running the Finished Project

**Course:** 05. Computer-Use and Browser Agents  
**Duration:** ~25 minutes (companion walkthrough — videos will be uploaded later)  
**Working folder:** `project/`

1. **[REC] `R0-overview.mp4` (3 min):** Tour `README.md`, `PROJECT-BRIEF.md`, and the 10-step legacy portal diagram in `HLD.md`.
2. **[REC] `R1-setup-and-tests.mp4` (4 min):** Activate `.venv`, verify Playwright Chromium, run `python -m unittest discover -s tests -v` (12/12 pass).
3. **[REC] `R2-portal-tour.mp4` (4 min):** Start `python -m portal.server`, open `http://127.0.0.1:8765`, show dynamic IDs on `/requests`, `?delay_ms=450`, `?inject=1`, and the `<canvas>` seal widget on `/requests/PR-1003`.
4. **[REC] `R3-modules-demo.mp4` (8 min):** Run M1 `--classify` & `--compare`, M2 `locators`, M3 `visual_agent --offset-seal` & `verify_sandbox`, M4 `--flaky` vs `--fixed` & `--triage`, and M5 `--live-injection`.
5. **[REC] `R4-capstone-20run.mp4` (6 min):** Run `python -m browser_agent.capstone --runs 20 --out runs/capstone-20`, inspect `report.json`, trace files, error screenshots, and confirm `server_delete_called: false`.
