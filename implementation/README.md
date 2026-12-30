# Implementation: build the whole project yourself, step by step

**Start here.** This folder is where you build the Computer-Use and Browser Agents project from an empty folder, one module at a time. When you finish, `implementation/learner-agent` matches the finished reference in `project/`, and the checker proves it.

Every terminal command is given for **macOS** and **Windows (PowerShell)**. **No paid API key is required.**

## What's in this folder

```text
AIM_Computer-Use_and_Browser_Agents/
├── project/                          the finished reference project (read it, never edit it)
├── build_stage.py                    helper: copies one module's reference files
└── implementation/                   ← you are here
    ├── README.md                     this page
    ├── check.py                      progress checker (run after every module)
    ├── compare.py                    comparator: your build vs. project/
    ├── guide/
    │   ├── 00-setup.md
    │   ├── 01-module-1-control-modes.md
    │   ├── 02-module-2-playwright-basics.md
    │   ├── 03-module-3-computer-use-uis.md
    │   ├── 04-module-4-reliability.md
    │   ├── 05-module-5-safety-audit-capstone.md
    │   ├── 06-finish-and-compare.md
    │   ├── 07-run-the-finished-project.md
    │   ├── 08-walkthrough-live-run.md
    │   ├── COMMANDS-macOS-vs-Windows.md
    │   └── TROUBLESHOOTING.md
    └── learner-agent/                ← YOUR CODE goes here (created in Step 0)
```

## The route

| # | Guide | Time | You create | At the end you can… |
|---|---|---|---|---|
| 0 | [Setup](guide/00-setup.md) | 15–20 min | workspace, `.venv`, Playwright Chromium | launch Chromium locally |
| 1 | [Control modes](guide/01-module-1-control-modes.md) | 60 min | mock portal, audit writer, workflow data, `control_modes.py` | classify 5 workflows & compare API vs. DOM latency |
| 2 | [Playwright basics](guide/02-module-2-playwright-basics.md) | 60 min | `sample_upload.txt`, `locators.py` | survive dynamic IDs & automate 4-step login/form/upload |
| 3 | [Computer-use UIs](guide/03-module-3-computer-use-uis.md) | 60 min | `sandbox/*`, `visual_agent.py` | click canvas pixels with visual verify & validate sandbox policy |
| 4 | [Reliability](guide/04-module-4-reliability.md) | 60 min | `flake_samples.json`, `reliability.py`, `skills/triage-flake/SKILL.md` | fix flaky script with waits/backoff & triage 6 traces |
| 5 | [Safety, audit & capstone](guide/05-module-5-safety-audit-capstone.md) | 60 min | `security_cases.json`, `safety.py`, `capstone.py`, `AGENTS.md`, `tests/test_agent.py` | block injections/unapproved clicks & generate 20-run report |
| 6 | [Finish and compare](guide/06-finish-and-compare.md) | 10 min | nothing | prove your build matches `project/` |
| 7 | [Run the finished project](guide/07-run-the-finished-project.md) | 15 min | nothing | browse portal & run full test/capstone suite |
| 8 | [Walkthrough: a live run](guide/08-walkthrough-live-run.md) | 10 min | nothing | inspect real captured outputs & screenshots |

## Checking each module

From inside `implementation/learner-agent`:

```bash
python ../check.py 1
```

Use `--diff` to inspect line differences, or `python ../check.py all` when done.

## The three rules

1. Write your code only inside `implementation/learner-agent`. Never edit `project/`.
2. Run every command from inside `implementation/learner-agent` with `(.venv)` active.
3. Never commit `.env` or `storage_state.json`.

**Begin with [Step 0: Setup](guide/00-setup.md).**
