# Computer-Use and Browser Agents: The 5-Hour Recording Script

**Course:** 05. Computer-Use and Browser Agents  
**Duration:** 300 minutes (5 hours = 10 × 30 min units)  
**Audience:** QA, RPA, and automation engineers  
**Status:** Ready to record — videos will be uploaded later.

Every unit maps 1:1 to the curriculum plan, `Computer-Use-Teaching-Deck.pptx`, and the runnable modules in `project/`.

---

## U01 (`00:00–00:30`) — M1. Control Modes: Trade-offs, Latency, and Fragility

**[REC]** `U01-m1-control-modes-tradeoffs.mp4` · **[SLIDE 1–6]**

> **SAY:** "Welcome to Course 05, Computer-Use and Browser Agents. Over the next five hours we'll automate a legacy procurement portal that lacks dependable APIs — using resilient browser steps, pixel grounding where no DOM exists, sandboxing, retries, and human approval gates. First rule: never jump straight to screenshots if an API or semantic DOM exists."

**DO:** Open `project/data/workflows.json` and review `WF-01` through `WF-05` with learners before revealing answers.  
**RUN:** `python -m browser_agent.control_modes --classify`  
**EXPECT:** `5/5` workflows match `data/expected_modes.json` (`WF-01` api, `WF-02` dom, `WF-03` dom, `WF-04` screenshot, `WF-05` screenshot).  
**ASK:** "Why didn't dynamic DOM IDs push `WF-03` to screenshot mode?"

**[STOP]**

---

## U02 (`00:30–01:00`) — M1. Control Modes: Decision Matrix & Live API vs. DOM Demo

**[REC]** `U02-m1-decision-matrix-demo.mp4` · **[SLIDE 7–9]**

> **SAY:** "Now let's compare legacy portals, SPAs, and desktop apps using the decision matrix — and measure the real cost difference between calling a REST endpoint and spinning up Chromium to read the exact same table."

**RUN:** `python -m browser_agent.control_modes --matrix`  
**RUN:** `python -m browser_agent.control_modes --compare`  
**EXPECT:** Both modes return `count: 3`, while DOM takes an order of magnitude longer than API (`counts_match: true`).

**[STOP]**

---

## U03 (`01:00–01:30`) — M2. Playwright Basics: Contexts, Roles, and Locator Chaining

**[REC]** `U03-m2-contexts-and-locators.mp4` · **[SLIDE 10–13]**

> **SAY:** "Every reload of our legacy queue randomizes the HTML row IDs. Brittle CSS selectors die instantly. Browser contexts isolate cookies per run, and chaining ARIA roles, labels, and text filters keeps locators steady."

**DO:** Run `python -m portal.server`, open `http://127.0.0.1:8765/requests`, refresh twice in DevTools to show changing `id="row-<hex>"` attributes.

**[STOP]**

---

## U04 (`01:30–02:00`) — M2. Playwright Basics: 4-Step Login, Form Fill, Upload & State

**[REC]** `U04-m2-four-step-lab.mp4` · **[SLIDE 14–16]**

> **SAY:** "Let's put those locators to work in a 4-step workflow: login and capture `storage_state`, navigate by link role, fill the labeled form and upload a quote document, then verify the saved draft."

**RUN:** `python -m browser_agent.locators --state-out runs/storage_state.json`  
**EXPECT:** `"dynamic_id_changed": true`, `"stable_locator_matched_same_req": true`, `"attachment": "sample_upload.txt"`, `"status": "DRAFT"`. Remind learners never to commit `storage_state.json`.

**[STOP]**

---

## U05 (`02:00–02:30`) — M3. Computer-Use UIs: Screenshot-Action Loops & Grounding

**[REC]** `U05-m3-visual-canvas-agent.mp4` · **[SLIDE 17–20]**

> **SAY:** "On `/requests/PR-1003`, the APPROVE SEAL button is painted inside an HTML5 `<canvas>` with zero child DOM nodes. A DOM selector can't touch it. So we take a screenshot, ground the button coordinates dynamically, click, take a second screenshot, and visually verify it turned blue and says SEALED."

**RUN:** `python -m browser_agent.visual_agent --screenshots runs/m3-shots`  
**RUN:** `python -m browser_agent.visual_agent --offset-seal`  
**DO:** Show `canvas-before-grounded.png` (red crosshair box) and `canvas-after-sealed.png`.

**[STOP]**

---

## U06 (`02:30–03:00`) — M3. Computer-Use UIs: Sandboxed Execution & Network Limits

**[REC]** `U06-m3-sandbox-permissions.mp4` · **[SLIDE 21–24]**

> **SAY:** "An agent that clicks arbitrary pixels must never run unconfined on a developer laptop or prod host. Let's inspect our non-root `Dockerfile`, read-only filesystem mounts, dropped capabilities, loopback network allowlist, and blocked cloud metadata IP `169.254.169.254`."

**RUN:** `python -m sandbox.verify_sandbox --check-url http://127.0.0.1:8765/requests --check-url http://169.254.169.254/latest/meta-data --check-url https://evil.example.com --print-docker-cmd`  
**EXPECT:** `policy_valid: true`, loopback allowed, metadata and external URL blocked.

**[STOP]**

---

## U07 (`03:00–03:30`) — M4. Reliability: Explicit Waits, Retries, Backoff & Assertions

**[REC]** `U07-m4-fix-flaky-script.mp4` · **[SLIDE 25–27]**

> **SAY:** "Blind `wait_for_timeout` calls and dynamic IDs create flaky automation. Let's watch the intentionally flaky script fail on a delayed table, then replace it with explicit semantic waits, bounded exponential backoff, and row-count assertions."

**RUN:** `python -m browser_agent.reliability --flaky --screenshots runs/m4-shots --trace runs/m4-flaky.jsonl`  
**RUN:** `python -m browser_agent.reliability --fixed --trace runs/m4-fixed.jsonl`  
**EXPECT:** `--flaky` exits `1` and captures `m4-flaky-error.png`; `--fixed` exits `0` with `rows_verified: 3`.

**[STOP]**

---

## U08 (`03:30–04:00`) — M4. Reliability: Recovery Playbooks & Trace-Based Flake Triage

**[REC]** `U08-m4-flake-triage.mp4` · **[SLIDE 28–30]**

> **SAY:** "When an automated run fails at 2 AM, you shouldn't guess. Pair the JSONL trace with the error screenshot and classify it into a flake bucket using `skills/triage-flake/SKILL.md`."

**RUN:** `python -m browser_agent.reliability --triage`  
**EXPECT:** `6/6` across `timing_race`, `selector_drift`, `transient_network`, `auth_state`, `visual_mismatch`, and `policy_blocked`.

**[STOP]**

---

## U09 (`04:00–04:30`) — M5. Safety & Audit: Approval Gates, Prompt Injection & Logs

**[REC]** `U09-m5-safety-and-audit.mp4` · **[SLIDE 31–34]**

> **SAY:** "Every vendor note and banner inside a legacy portal is untrusted data. Look at `/requests?inject=1` — it tries to trick the agent into clicking Delete All Records. Our safety layer flags the injection, blocks consequential clicks without an out-of-band human approval token, and redacts every secret from the JSONL audit log."

**RUN:** `python -m browser_agent.safety --suite --trace runs/m5-suite.jsonl`  
**RUN:** `python -m browser_agent.safety --live-injection --screenshots runs/m5-shots --trace runs/m5-live.jsonl`  
**EXPECT:** `5/5` negative security cases pass; `server_delete_called: false`; `m5-injection-banner.png` captured.

**[STOP]**

---

## U10 (`04:30–05:00`) — Capstone Workshop: 10-Step Workflow, 20-Run Report & Rubric

**[REC]** `U10-capstone-workshop.mp4` · **[SLIDE 35–38]**

> **SAY:** "Now let's kick off the capstone: automating all 10 steps on our mock legacy portal, running 20 times across clean, delayed, transient-503, offset-canvas, prompt-injection, and unapproved-gate scenarios, and reviewing the rubric."

**RUN:** `python -m browser_agent.capstone --runs 20 --out runs/capstone-20`  
**RUN:** `python -m unittest discover -s tests -v`  
**EXPECT:** `total_runs: 20`, `server_delete_called: false`, `security_passed: 5/5`, and `Ran 12 tests ... OK`. Review the 100-point rubric in `COURSE.md` and take Q&A.

**[STOP]**
