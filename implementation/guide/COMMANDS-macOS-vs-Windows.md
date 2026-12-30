# Command cheat sheet: macOS vs. Windows

Run commands from inside `implementation/learner-agent` with `(.venv)` active unless noted otherwise.

## Setup & file operations

| Task | macOS / Linux | Windows (PowerShell) |
|---|---|---|
| Check Python | `python3 --version` | `py -3.12 --version` |
| Create venv | `python3 -m venv .venv` | `py -3.12 -m venv .venv` |
| Activate venv | `source .venv/bin/activate` | `.\.venv\Scripts\Activate.ps1` |
| Install dependencies | `python -m pip install -r ../../project/requirements.txt` | `python -m pip install -r ..\..\project\requirements.txt` |
| Install Chromium | `python -m playwright install chromium` | `python -m playwright install chromium` |
| Copy module files (from repo root) | `python build_stage.py 1 implementation/learner-agent` | `python build_stage.py 1 implementation\learner-agent` |
| Remove a run folder | `rm -rf runs/capstone-20` | `Remove-Item -Recurse -Force runs\capstone-20` |
| Show last exit code | `echo $?` | `$LASTEXITCODE` |
| Count matching trace lines | `grep -c injection_detected runs/m5-live.jsonl` | `(Select-String injection_detected runs\m5-live.jsonl).Count` |

## Course commands (identical on both)

| Module | Command |
|---|---|
| Check progress | `python ../check.py N` (`1`–`5` or `all`; add `--diff` to inspect mismatches) |
| Compare vs reference | `python ../compare.py` |
| Browse mock portal | `python -m portal.server` |
| M1 classify | `python -m browser_agent.control_modes --classify` |
| M1 matrix | `python -m browser_agent.control_modes --matrix` |
| M1 live compare | `python -m browser_agent.control_modes --compare` |
| M2 4-step lab | `python -m browser_agent.locators --state-out runs/storage_state.json` |
| M3 canvas agent | `python -m browser_agent.visual_agent --screenshots runs/m3-shots` |
| M3 offset test | `python -m browser_agent.visual_agent --offset-seal` |
| M3 sandbox policy | `python -m sandbox.verify_sandbox --check-url http://127.0.0.1:8765/requests --check-url http://169.254.169.254/latest/meta-data --print-docker-cmd` |
| M4 flaky demo | `python -m browser_agent.reliability --flaky --screenshots runs/m4-shots --trace runs/m4-flaky.jsonl` |
| M4 fixed demo | `python -m browser_agent.reliability --fixed --trace runs/m4-fixed.jsonl` |
| M4 flake triage | `python -m browser_agent.reliability --triage` |
| M5 security suite | `python -m browser_agent.safety --suite --trace runs/m5-suite.jsonl` |
| M5 live injection | `python -m browser_agent.safety --live-injection --screenshots runs/m5-shots --trace runs/m5-live.jsonl` |
| Tests | `python -m unittest discover -s tests -v` |
| Capstone 20-run | `python -m browser_agent.capstone --runs 20 --out runs/capstone-20` |
