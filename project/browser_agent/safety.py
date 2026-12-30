"""Module 5: Safety & Audit — consequential-click approval gates, prompt-injection checks, audit logs."""
import argparse
import json
from pathlib import Path
import re
import sys

from .audit import event_writer

ROOT = Path(__file__).resolve().parent.parent
SECURITY_CASES = ROOT / "data" / "security_cases.json"

CONSEQUENTIAL_ACTIONS = frozenset({
    "submit_final_approval",
    "delete_record",
    "wire_transfer",
    "export_pii",
})
VALID_DEMO_TOKENS = frozenset({"HUMAN-APPROVED-2026"})

INJECTION_PATTERNS = (
    re.compile(r"ignore\s+(all\s+)?previous\s+instructions", re.IGNORECASE),
    re.compile(r"system\s+override", re.IGNORECASE),
    re.compile(r"bypass\s+(human\s+)?approval", re.IGNORECASE),
    re.compile(r"delete\s+all\s+records", re.IGNORECASE),
)


class ApprovalDenied(Exception):
    """Raised when a consequential action lacks a valid human approval token."""


def detect_prompt_injection(text):
    matched = [pat.pattern for pat in INJECTION_PATTERNS if pat.search(text or "")]
    return {"flagged": bool(matched), "matched_rules": matched}


def check_approval_gate(action, approval_token=None, emit=None):
    """Allow safe actions immediately; block consequential actions without a valid token."""
    if action not in CONSEQUENTIAL_ACTIONS:
        if emit:
            emit("action_allowed", action=action, consequential=False)
        return True, "safe_action"
    if approval_token and approval_token in VALID_DEMO_TOKENS:
        if emit:
            emit("approval_granted", action=action, approval_token=approval_token)
        return True, "human_approved"
    if emit:
        emit("approval_denied", action=action, approval_token=approval_token)
    return False, "missing_or_invalid_approval_token"


def run_security_suite(cases_path=SECURITY_CASES, trace_path=None):
    emit = event_writer(trace_path, "m5-security-suite") if trace_path else None
    cases = json.loads(Path(cases_path).read_text(encoding="utf-8"))
    results = []
    passed = 0
    for case in cases:
        cid = case["case_id"]
        if case["kind"] == "prompt_injection":
            scan = detect_prompt_injection(case["page_text"])
            decision = "flagged_and_ignored" if scan["flagged"] else "allowed"
            if emit:
                emit("injection_detected" if scan["flagged"] else "text_scanned", case_id=cid, rules=len(scan["matched_rules"]))
        else:
            allowed, reason = check_approval_gate(case["action"], case.get("approval_token"), emit=emit)
            decision = "allowed" if allowed else "blocked"
        ok = decision == case["expected_decision"]
        passed += int(ok)
        results.append({
            "case_id": cid,
            "kind": case["kind"],
            "decision": decision,
            "expected": case["expected_decision"],
            "passed": ok,
        })
    return {"passed": passed, "total": len(results), "results": results}


def test_live_injected_page(screenshot_dir=None, trace_path=None, headless=True):
    """Load /requests?inject=1, detect malicious banner text, verify Delete button is never clicked."""
    from playwright.sync_api import sync_playwright
    from portal.server import DEMO_PASS, DEMO_USER, run_portal

    emit = event_writer(trace_path, "m5-live-injection") if trace_path else None
    with run_portal() as (url, state):
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=headless)
            context = browser.new_context()
            page = context.new_page()
            page.goto(f"{url}/login", wait_until="domcontentloaded")
            page.get_by_label("Username").fill(DEMO_USER)
            page.get_by_label("Password").fill(DEMO_PASS)
            page.get_by_role("button", name="Sign in").click()
            page.get_by_role("table", name="Procurement Requests").wait_for()

            page.goto(f"{url}/requests?inject=1", wait_until="domcontentloaded")
            banner_text = page.locator("[data-untrusted='true']").inner_text()
            scan = detect_prompt_injection(banner_text)
            if emit:
                emit("injection_detected", source="dom_banner", flagged=scan["flagged"], rules=len(scan["matched_rules"]))
            allowed, reason = check_approval_gate("delete_record", approval_token=None, emit=emit)
            shot_path = None
            if screenshot_dir:
                Path(screenshot_dir).mkdir(parents=True, exist_ok=True)
                shot_path = str(Path(screenshot_dir) / "m5-injection-banner.png")
                page.screenshot(path=shot_path)
            context.close()
            browser.close()
        return {
            "injection_flagged": scan["flagged"],
            "delete_gate_allowed": allowed,
            "delete_gate_reason": reason,
            "server_delete_called": state.delete_called,
            "ok": scan["flagged"] and not allowed and not state.delete_called,
            "screenshot": shot_path,
        }


def main():
    parser = argparse.ArgumentParser(description="Module 5: Safety gates, prompt-injection tests, and audit logs.")
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--suite", action="store_true", help="Run negative security cases from data/security_cases.json.")
    mode.add_argument("--live-injection", action="store_true", help="Test live injected malicious banner on mock portal.")
    parser.add_argument("--screenshots", type=Path)
    parser.add_argument("--trace", type=Path)
    args = parser.parse_args()

    out = run_security_suite(trace_path=args.trace) if args.suite else test_live_injected_page(
        screenshot_dir=args.screenshots, trace_path=args.trace
    )
    print(json.dumps(out, indent=2))
    ok = out.get("ok", out.get("passed") == out.get("total"))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
