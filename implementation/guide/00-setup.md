# Step 0: Install tools and set up your workspace

**Time:** 15–20 minutes. **Cost:** \$0 (no API key required).

## 0.1 Prerequisites

- Python 3.12 or newer
- VS Code (recommended) with the Microsoft **Python** extension
- Internet once to install `playwright`, `Pillow`, and Chromium (all labs run offline afterwards)

## 0.2 Create your workspace and virtual environment

Open a terminal at the repository root (`AIM_Computer-Use_and_Browser_Agents`).

### macOS / Linux

```bash
mkdir -p implementation/learner-agent
cd implementation/learner-agent
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r ../../project/requirements.txt
python -m playwright install chromium
```

### Windows (PowerShell)

```powershell
New-Item -ItemType Directory -Force implementation\learner-agent
cd implementation\learner-agent
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r ..\..\project\requirements.txt
python -m playwright install chromium
```

> If Windows blocks activation, run `Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser` once in PowerShell.

## 0.3 Verify Playwright and Chromium

```bash
python -c "from playwright.sync_api import sync_playwright; from PIL import Image; p = sync_playwright().start(); b = p.chromium.launch(); print('ready', b.version); b.close(); p.stop()"
```

You should see `ready <chromium-version>`. Next, continue to [Module 1: Control Modes](01-module-1-control-modes.md).
