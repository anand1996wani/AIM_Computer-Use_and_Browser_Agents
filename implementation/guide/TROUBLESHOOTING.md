# Troubleshooting

| What you see | Why | Fix |
|---|---|---|
| `ModuleNotFoundError: No module named 'playwright'` | Wrong Python interpreter or venv not active | Activate `.venv` and run `python -m pip install -r ../../project/requirements.txt` |
| `Executable doesn't exist at ...chromium` | Playwright browser binary not installed | Run `python -m playwright install chromium` inside `.venv` |
| `ModuleNotFoundError: No module named 'browser_agent'` | Terminal is not inside `project/` or `implementation/learner-agent/` | `cd` back to the folder containing `browser_agent/` and `portal/` |
| `Refusing to bind mock portal outside loopback` | Passed a non-loopback `--host` | Use `--host 127.0.0.1` (default) |
| `Address already in use` on port `8765` | Another mock portal instance is still running | Stop it (`Ctrl+C`) or pass `--port 8766` |
| `running scripts is disabled on this system` (Windows) | PowerShell execution policy | Run `Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser` once |
| `[FAIL] ... first difference at line N` | Typo or formatting mismatch vs. `project/` | Run `python ../check.py N --diff` and compare line-by-line |
| `visual_agent` returns `pending_seal_button_not_found` | Request is already `SEALED` on a persistent portal server | Restart `portal.server` or `POST /api/v1/reset`, or run `visual_agent` with no `--base-url` |
| `reliability --flaky` exits with code `1` | **Expected!** It intentionally fails to demonstrate flakiness | Confirm the error screenshot was saved, then run `--fixed` (exits `0`) |
| `file differs` from `build_stage.py` | You edited a file and the helper won't overwrite it | Back up your draft separately before replacing it |
