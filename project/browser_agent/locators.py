"""Module 2: Playwright Basics — contexts, resilient locators, 4-step form & upload flow."""
import argparse
import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_UPLOAD = ROOT / "data" / "sample_upload.txt"


def inspect_stable_locators(page, base_url, vendor_match="Contoso Logistics"):
    """Demonstrate role, label, and chained locator resolution despite dynamic row IDs."""
    page.goto(f"{base_url}/requests", wait_until="domcontentloaded")
    table = page.get_by_role("table", name="Procurement Requests")
    table.wait_for()
    row = table.get_by_role("row").filter(has_text=vendor_match)
    req_link = row.get_by_role("link").first
    req_id = req_link.inner_text().strip()
    dynamic_id = row.get_attribute("id") or ""
    return {
        "req_id": req_id,
        "dynamic_dom_id": dynamic_id,
        "matched_vendor": vendor_match,
        "total_rows": table.locator("tbody tr").count(),
    }


def login_and_submit_draft(
    base_url,
    vendor="Northwind Industrial Supplies",
    category="QA Hardware",
    amount="1250.00",
    notes="Automated M2 4-step workflow submission",
    upload_path=DEFAULT_UPLOAD,
    storage_state_path=None,
    headless=True,
):
    """4-step lab: (1) login & capture state, (2) open form, (3) fill + upload, (4) verify draft."""
    from playwright.sync_api import sync_playwright
    from portal.server import DEMO_PASS, DEMO_USER

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=headless)
        context = browser.new_context()
        page = context.new_page()

        # Step 1: Authenticate in an isolated browser context
        page.goto(f"{base_url}/login", wait_until="domcontentloaded")
        page.get_by_label("Username").fill(DEMO_USER)
        page.get_by_label("Password").fill(DEMO_PASS)
        page.get_by_role("button", name="Sign in").click()
        page.get_by_role("table", name="Procurement Requests").wait_for()

        state_saved = False
        if storage_state_path:
            Path(storage_state_path).parent.mkdir(parents=True, exist_ok=True)
            context.storage_state(path=str(storage_state_path))
            state_saved = True

        # Check resilient locator chaining across two reloads (IDs mutate, role locator stays stable)
        first_lookup = inspect_stable_locators(page, base_url)
        second_lookup = inspect_stable_locators(page, base_url)

        # Step 2: Navigate to the multi-step form via accessible link text
        page.get_by_role("link", name="Create Request").click()
        page.get_by_role("heading", name="New Procurement Request").wait_for()

        # Step 3: Fill labeled form controls and upload supporting quote file
        page.get_by_label("Vendor Name").fill(vendor)
        page.get_by_label("Category").select_option(label=category)
        page.get_by_label("Amount (USD)").fill(str(amount))
        page.get_by_label("Justification Notes").fill(notes)
        page.get_by_label("Supporting Quote File").set_input_files(str(upload_path))
        page.get_by_role("button", name="Save Draft").click()

        # Step 4: Capture created request ID and verify persisted fields
        page.wait_for_url(re.compile(r".*/requests/PR-\d+$"))
        req_id = page.url.rstrip("/").split("/")[-1]
        details = page.get_by_role("table", name="Request Details")
        details.wait_for()
        attachment_text = details.get_by_role("row").filter(has_text="Attachment").get_by_role("cell").inner_text().strip()
        status_text = page.locator("#req-status").inner_text().strip()

        context.close()
        browser.close()

    return {
        "req_id": req_id,
        "status": status_text,
        "attachment": attachment_text,
        "storage_state_saved": state_saved,
        "dynamic_id_changed": first_lookup["dynamic_dom_id"] != second_lookup["dynamic_dom_id"],
        "stable_locator_matched_same_req": first_lookup["req_id"] == second_lookup["req_id"],
    }


def main():
    parser = argparse.ArgumentParser(description="Module 2: Playwright 4-step login, form, upload, and state capture.")
    parser.add_argument("--base-url", help="Optional running portal URL; starts ephemeral portal when omitted.")
    parser.add_argument("--state-out", type=Path, help="Optional path to save storage_state.json (never commit it).")
    args = parser.parse_args()

    from portal.server import run_portal

    if args.base_url:
        result = login_and_submit_draft(args.base_url, storage_state_path=args.state_out)
    else:
        with run_portal() as (url, _state):
            result = login_and_submit_draft(url, storage_state_path=args.state_out)
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
