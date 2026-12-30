"""Module 4: Reliability — explicit waits, smart retries, backoff, error screenshots, and flake triage."""
import argparse
import json
from pathlib import Path
import sys
import time

from .audit import event_writer

ROOT = Path(__file__).resolve().parent.parent
FLAKE_SAMPLES = ROOT / "data" / "flake_samples.json"

RECOVERY_PLAYBOOK = {
    "timing_race": "Wait on semantic visibility/state assertion instead of fixed sleep; allow bounded retry.",
    "selector_drift": "Replace brittle CSS/dynamic IDs with ARIA role, label, or text locators.",
    "transient_network": "Retry idempotent requests with exponential backoff; fail loudly after max attempts.",
    "auth_state": "Refresh session cookie / storage_state once and re-run from the entry URL.",
    "visual_mismatch": "Re-capture fresh screenshot, re-ground element pixels, and verify post-click state.",
    "policy_blocked": "Do not auto-retry. Escalate to human reviewer or inspect injected untrusted content.",
    "unknown": "Capture screenshot and full trace; stop automation for manual investigation.",
}


def classify_flake(error_message, event_name="", http_status=None):
    text = f"{event_name} {error_message}".lower()
    if "approvaldenied" in text or "approval_denied" in text or "policy" in text or "injection" in text:
        return "policy_blocked"
    if http_status in {500, 502, 503, 504} or "503" in text or "502" in text or "networkerror" in text:
        return "transient_network"
    if "autherror" in text or "redirected to /login" in text or "session cookie" in text or http_status == 302:
        return "auth_state"
    if "visualcheckerror" in text or "visual_verify_failed" in text or "canvas" in text or "pixel" in text:
        return "visual_mismatch"
    if "locatorerror" in text or "strict mode" in text or "matched 0 elements" in text or "dynamic id" in text:
        return "selector_drift"
    if "timeout" in text or "wait_timeout" in text or "hydration" in text:
        return "timing_race"
    return "unknown"


def triage_samples(path=FLAKE_SAMPLES):
    samples = json.loads(Path(path).read_text(encoding="utf-8"))
    results = []
    passed = 0
    for item in samples:
        bucket = classify_flake(item["error"], item.get("event", ""), item.get("http_status"))
        ok = bucket == item["expected_bucket"]
        passed += int(ok)
        results.append({
            "trace_id": item["trace_id"],
            "predicted_bucket": bucket,
            "expected_bucket": item["expected_bucket"],
            "correct": ok,
            "playbook": RECOVERY_PLAYBOOK[bucket],
        })
    return {"passed": passed, "total": len(results), "results": results}


def retry_with_backoff(step_name, fn, emit=None, max_attempts=3, base_delay_s=0.1):
    """Run a step with bounded exponential backoff retry."""
    last_error = None
    for attempt in range(1, max_attempts + 1):
        started = time.perf_counter()
        try:
            value = fn(attempt)
            ms = round((time.perf_counter() - started) * 1000, 1)
            if emit:
                emit("step_succeeded", step=step_name, attempt=attempt, ms=ms)
            return value, attempt
        except Exception as exc:
            last_error = exc
            ms = round((time.perf_counter() - started) * 1000, 1)
            bucket = classify_flake(str(exc))
            if emit:
                emit("step_failed", step=step_name, attempt=attempt, ms=ms, bucket=bucket, error=type(exc).__name__)
            if bucket == "policy_blocked" or attempt == max_attempts:
                break
            delay = round(base_delay_s * (2 ** (attempt - 1)), 3)
            if emit:
                emit("retry_scheduled", step=step_name, next_attempt=attempt + 1, backoff_s=delay, bucket=bucket)
            time.sleep(delay)
    raise last_error


def run_flaky_script(delay_ms=450, mode="fixed", screenshot_dir=None, trace_path=None):
    """Compare intentionally flaky script (short fixed sleep + dynamic ID wait) vs. fixed explicit wait."""
    from playwright.sync_api import sync_playwright
    from portal.server import DEMO_PASS, DEMO_USER, run_portal

    emit = event_writer(trace_path, f"m4-{mode}") if trace_path else None
    with run_portal() as (url, _state):
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            context = browser.new_context()
            page = context.new_page()
            page.goto(f"{url}/login", wait_until="domcontentloaded")
            page.get_by_label("Username").fill(DEMO_USER)
            page.get_by_label("Password").fill(DEMO_PASS)
            page.get_by_role("button", name="Sign in").click()
            page.get_by_role("table", name="Procurement Requests").wait_for()

            page.goto(f"{url}/requests?delay_ms={delay_ms}", wait_until="domcontentloaded")
            if mode == "flaky":
                # Intentionally fragile: tiny timeout before delayed table hydrates
                try:
                    page.wait_for_timeout(80)
                    table = page.locator("#row-000000")
                    table.wait_for(state="visible", timeout=100)
                    return {"mode": mode, "ok": True, "attempts": 1}
                except Exception as exc:
                    shot_path = None
                    if screenshot_dir:
                        Path(screenshot_dir).mkdir(parents=True, exist_ok=True)
                        shot_path = str(Path(screenshot_dir) / "m4-flaky-error.png")
                        page.screenshot(path=shot_path)
                    bucket = classify_flake(str(exc))
                    if emit:
                        emit("step_failed", step="load_queue", attempt=1, bucket=bucket, error=type(exc).__name__, screenshot=shot_path)
                    context.close()
                    browser.close()
                    return {
                        "mode": mode,
                        "ok": False,
                        "bucket": bucket,
                        "playbook": RECOVERY_PLAYBOOK[bucket],
                        "error_screenshot": shot_path,
                    }

            # Fixed mode: resilient role locator + explicit wait + bounded retry + step assertion
            def _load_table(_attempt):
                table = page.get_by_role("table", name="Procurement Requests")
                table.wait_for(state="visible", timeout=3000)
                count = table.locator("tbody tr").count()
                if count < 3:
                    raise AssertionError(f"Expected >= 3 rows, saw {count}")
                return count

            row_count, attempts = retry_with_backoff("load_queue", _load_table, emit=emit)
            context.close()
            browser.close()
            return {"mode": mode, "ok": True, "rows_verified": row_count, "attempts": attempts}


def main():
    parser = argparse.ArgumentParser(description="Module 4: Reliability, retry/backoff, and flake triage.")
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument("--flaky", action="store_true", help="Run intentionally flaky script.")
    action.add_argument("--fixed", action="store_true", help="Run fixed explicit-wait + retry script.")
    action.add_argument("--triage", action="store_true", help="Classify sample failure traces into flake buckets.")
    parser.add_argument("--delay-ms", type=int, default=450)
    parser.add_argument("--screenshots", type=Path)
    parser.add_argument("--trace", type=Path)
    args = parser.parse_args()

    if args.triage:
        out = triage_samples()
    else:
        out = run_flaky_script(
            delay_ms=args.delay_ms,
            mode="flaky" if args.flaky else "fixed",
            screenshot_dir=args.screenshots,
            trace_path=args.trace,
        )
    print(json.dumps(out, indent=2))
    return 0 if out.get("ok", out.get("passed") == out.get("total")) else 1


if __name__ == "__main__":
    sys.exit(main())
