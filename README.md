# Computer-Use and Browser Agents

Automate user-interface workflows that lack dependable APIs using resilient browser steps, sandboxing, and human approval gates.

This course builds a working **10-step legacy procurement portal agent** locally using Python, Playwright (Chromium), Pillow visual grounding, an isolated container/VM permission policy, retry/backoff reliability tooling, and prompt-injection + consequential-click approval gates — with **no API key required**.

> **Videos:** Course videos will be uploaded later. This repository contains the complete runnable reference project, curriculum docs, code-along chapters, step-by-step learner guides, slide decks, recording scripts, and verified sample evidence for all 10 × 30-minute units (5 hours total).

**New to computer-use and browser agents?** Read [COMPUTER-USE-THEORY.md](COMPUTER-USE-THEORY.md) first: the theory from zero, with a glossary, common misunderstandings, check questions, and a 30-minute teaching plan. Present it with [Computer-Use-Theory-Deck.pptx](Computer-Use-Theory-Deck.pptx): each section of the page is marked with its slide number. Then read [PROJECT-EXPLAINED.md](PROJECT-EXPLAINED.md): what the mock legacy portal contains, what every module builds, and how each safety/reliability control works.

**New to this? Start with [implementation/README.md](implementation/README.md):** a beginner, step-by-step guide that builds the whole project module by module in `implementation/learner-agent`, with macOS and Windows commands, a progress checker (`python ../check.py N`), and a final comparator (`python ../compare.py`).

Start with the [project brief](PROJECT-BRIEF.md) and the [setup instructions](BUILD.md#prerequisites-and-setup). Then follow the five code-along chapters in order, or work through [STEP-BY-STEP.md](STEP-BY-STEP.md), a checklist with every command and its expected result. [WALKTHROUGH.md](WALKTHROUGH.md) shows a complete run with screenshots.

| Module | Time (5 hrs total) | Code-along chapter | What you build |
|---|---|---|---|
| M1. Control Modes | 00:00–01:00 (2 × 30 min) | [01 Control modes](code-along/01-control-modes.md) | Mock portal, workflow classifier (5 target UIs), decision matrix, API vs. DOM comparison |
| M2. Playwright Basics | 01:00–02:00 (2 × 30 min) | [02 Playwright basics](code-along/02-playwright-basics.md) | Browser contexts, resilient role/label locators, 4-step login, form, upload, and state capture |
| M3. Computer-Use UIs | 02:00–03:00 (2 × 30 min) | [03 Computer-use UIs](code-along/03-computer-use-uis.md) | Screenshot-action loop on HTML5 `<canvas>` widget, coordinate grounding, isolated VM/container policy |
| M4. Reliability | 03:00–04:00 (2 × 30 min) | [04 Reliability](code-along/04-reliability.md) | Explicit waits, smart retries, backoff, error screenshots, trace-based flake triage & skill |
| M5. Safety & Audit + Capstone | 04:00–05:00 (2 × 30 min) | [05 Safety, audit & capstone](code-along/05-safety-audit-capstone.md) | Approval gates, prompt-injection tests, audit logs, 10-step workflow & 20-run sample report |

The [five-hour recording plan](COURSE.md) pairs each sub-module with its demo or learner activity. The [video recording script](VIDEO-SCRIPT.md) gives the talk track and IDE setup, paired with [RECORDING-SCRIPT-5H.md](RECORDING-SCRIPT-5H.md) and [RECORDING-SCRIPT-RUN-PROJECT.md](RECORDING-SCRIPT-RUN-PROJECT.md) for recording the videos later. The [high-level design](HLD.md) explains the architecture and trust boundaries, and the [low-level design](LLD.md) defines the interfaces. The [build guide](BUILD.md) gives a shorter checklist using the exact reference files. The finished project lives under `project/`. [Verified results](evidence/VERIFICATION.md) include the proposed sample 20-run report, flake classification, error screenshots, and security negative cases. A [teaching deck](Computer-Use-Teaching-Deck.pptx) covers the whole course.

## Run the finished reference

Use Python 3.12+ with Playwright and Pillow installed:

    cd project
    python -m pip install -r requirements.txt
    python -m playwright install chromium
    python -m unittest discover -s tests -v
    python -m browser_agent.capstone --runs 20 --out runs/capstone-20

You can also browse the mock legacy procurement portal directly:

    python -m portal.server

Then open `http://127.0.0.1:8765` (demo credentials: `demo_qa` / `portal-demo-pass`).
