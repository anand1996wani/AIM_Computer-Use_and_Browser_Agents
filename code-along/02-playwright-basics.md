# Module 2: Playwright Basics (`01:00–02:00`)

**Sub-modules**
- `01:00–01:30` — Browser contexts, resilient selectors, roles, and locator chaining · *Activity: Write stable locators on mock portal*
- `01:30–02:00` — Multi-step browser workflows, form fills, uploads, and state capture · *Lab: Automate a 4-step login & form flow*

## Files created in this module

Run `python build_stage.py 2 implementation/learner-agent`, or create:

1. `data/sample_upload.txt` — benign supporting quote fixture uploaded during Step 3
2. `browser_agent/locators.py` — isolated context, role/label locator chaining, 4-step login/form/upload lab

## Key logic: resilient locator chaining

Every reload of `/requests` generates fresh row IDs (`id="row-<random-hex>"`), so CSS selectors like `#row-a1b2c3` break immediately. Chaining semantic locators stays rock solid:

```python
table = page.get_by_role("table", name="Procurement Requests")
table.wait_for()
row = table.get_by_role("row").filter(has_text=vendor_match)
req_link = row.get_by_role("link").first
```

The 4-step lab in `login_and_submit_draft`:
1. Launches a fresh isolated `browser.new_context()`, logs in with `demo_qa` / `portal-demo-pass`, and saves `storage_state.json`.
2. Verifies dynamic IDs mutated across reloads while the chained role locator returned the exact same request ID.
3. Clicks **Create Request**, fills vendor/category/amount/notes via `get_by_label(...)`, uploads `sample_upload.txt` via `set_input_files(...)`, and submits **Save Draft**.
4. Waits for `/requests/PR-<id>` and verifies status `DRAFT` and attachment `sample_upload.txt`.

## Run & verify

```bash
python -m browser_agent.locators --state-out runs/storage_state.json
python ../check.py 2
```

> Never commit `storage_state.json` — it contains session cookies and is excluded by `.gitignore`.
