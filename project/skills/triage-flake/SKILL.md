---
name: triage-flake
description: Classify a failed or retried browser-agent run into its flake bucket using its JSONL trace and error screenshot.
---

1. Identify the run ID, step number, workflow condition, and final status from the execution report JSON.
2. Open the run's JSONL trace and find the earliest failure or retry event (`step_failed`, `wait_timeout`, `retry_scheduled`, `visual_verify_failed`, `injection_detected`, or `approval_denied`).
3. Inspect the paired error screenshot saved in `screenshots/` to confirm whether the page was still loading, changed layout, showed an auth prompt, or rendered an unexpected canvas state.
4. Assign exactly one flake bucket using the trace evidence:
   - `timing_race` — element appeared or settled after the wait/assertion window.
   - `selector_drift` — locator matched zero or multiple elements due to changed/dynamic IDs or DOM markup.
   - `transient_network` — HTTP 5xx, reset, or request timeout that cleared on retry.
   - `auth_state` — missing/expired session cookie or unexpected redirect to `/login`.
   - `visual_mismatch` — canvas/coordinate click missed target or post-click visual verification failed.
   - `policy_blocked` — safety gate or prompt-injection guard intentionally halted the step.
   - `unknown` — none of the above explains the failure.
5. Check whether retry/backoff recovered the step and record how many attempts and milliseconds it cost.
6. Propose one concrete fix (explicit wait, role locator, backoff cap, refreshed `storage_state`, visual anchor, or approval policy update) and note any limitation.
