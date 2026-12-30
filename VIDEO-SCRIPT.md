# Video Recording Script: Computer-Use and Browser Agents

> **Status:** Videos will be uploaded later. Use this script alongside [Computer-Use-Teaching-Deck.pptx](Computer-Use-Teaching-Deck.pptx) and [Computer-Use-Theory-Deck.pptx](Computer-Use-Theory-Deck.pptx) when recording the 5-hour series.

## 1. Recommended IDE setup

Use **Visual Studio Code (VS Code)** with the Microsoft **Python** extension and font size `18` (`terminal.integrated.fontSize: 16`), minimap off, inline AI completions off, and `**/.env` plus `**/storage_state.json` hidden from the Explorer.

## 2. Series at a glance (5 Hours / 10 × 30 min)

| Unit | Clock | Module | Focus | Demo / Learner Activity |
|---|---|---|---|---|
| U01 | `00:00–00:30` | M1. Control Modes | API vs. DOM vs. screenshot trade-offs, latency, fragility | Classify 5 target UI workflows by best mode |
| U02 | `00:30–01:00` | M1. Control Modes | Decision matrix for legacy portals, SPAs, desktop apps | Live demo comparing API vs. DOM call |
| U03 | `01:00–01:30` | M2. Playwright Basics | Browser contexts, resilient selectors, roles, chaining | Write stable locators on mock portal |
| U04 | `01:30–02:00` | M2. Playwright Basics | Multi-step workflows, form fills, uploads, state capture | Lab: automate a 4-step login & form flow |
| U05 | `02:00–02:30` | M3. Computer-Use UIs | Screenshot-action loops, coordinate grounding, visual verify | Demo: visual agent on canvas/legacy widget |
| U06 | `02:30–03:00` | M3. Computer-Use UIs | Sandboxed execution in isolated VMs/containers & net limits | Configure isolated VM permissions |
| U07 | `03:00–03:30` | M4. Reliability | Explicit waits, smart retries, backoff, step assertions | Fix intentionally flaky test script |
| U08 | `03:30–04:00` | M4. Reliability | Recovery playbooks, error screenshots, trace flake triage | Classify failure traces into flake buckets |
| U09 | `04:00–04:30` | M5. Safety & Audit | Approval gates, prompt-injection risks, audit logs | Test injected malicious instruction case |
| U10 | `04:30–05:00` | Capstone Workshop | 10-step portal brief, 20-run sample report, rubric check | Capstone kickoff & Q&A |

## 3. How to read the talk tracks

- **SLIDE:** Slide number in `Computer-Use-Teaching-Deck.pptx` (or `Computer-Use-Theory-Deck.pptx`).
- **SAY:** Talk track (deliver naturally in your own words).
- **RUN:** Exact command executed inside `implementation/learner-agent/` (or `project/`).
- **EXPECT:** Output to pause on and highlight.
- **ASK:** Prompt for learners; pause 3 seconds before answering.

See [RECORDING-SCRIPT-5H.md](RECORDING-SCRIPT-5H.md) for the unit-by-unit 5-hour script and [RECORDING-SCRIPT-RUN-PROJECT.md](RECORDING-SCRIPT-RUN-PROJECT.md) for a quick finished-project walkthrough recording.
