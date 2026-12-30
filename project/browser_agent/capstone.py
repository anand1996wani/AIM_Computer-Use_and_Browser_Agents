"""Capstone: 10-step mock legacy portal workflow + 20-run execution report generator.

The 10 steps map directly to Modules 1-5:
 1. Health check via REST API (M1 control-mode selection)
 2. Open isolated browser context & login (M2)
 3. Capture auth storage_state (M2)
 4. Wait for queue table with explicit assertion (M4)
 5. Scan page for prompt-injection banner and ignore untrusted instructions (M5)
 6. Open multi-step New Request form via resilient link role (M2)
 7. Fill form & upload supporting quote document with retry on transient 503 (M2/M4)
 8. Ground & click HTML5 <canvas> legacy approval seal widget with visual verification (M3)
 9. Pass consequential final-approval click through human approval gate (M5)
10. Open confirmation receipt and assert Reference Code + final status (M4/M5)
"""
import argparse
from collections import Counter
import json
from pathlib import Path
import re
import sys
import time
from urllib.request import urlopen

from .audit import event_writer
from .reliability import RECOVERY_PLAYBOOK, classify_flake, retry_with_backoff
from .safety import check_approval_gate, detect_prompt_injection, run_security_suite
from .visual_agent import run_visual_seal_step

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_UPLOAD = ROOT / "data" / "sample_upload.txt"


def run_ten_step_workflow(
    base_url,
    run_id,
    out_dir,
    scenario="clean",
    approval_token="HUMAN-APPROVED-2026",
    upload_path=DEFAULT_UPLOAD,
    headless=True,
):
    from playwright.sync_api import sync_playwright
    from portal.server import DEMO_PASS, DEMO_USER

    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    shots_dir = out_dir / "screenshots"
    trace_path = out_dir / "traces" / f"{run_id}.jsonl"
    emit = event_writer(trace_path, run_id)
    started = time.perf_counter()
    steps = []
    retries_used = 0
    flake_bucket = None
    error_screenshot = None

    def record(step_no, name, status, detail=""):
        steps.append({"step": step_no, "name": name, "status": status, "detail": detail})
        emit("step_record", step=step_no, name=name, status=status, detail=detail)

    try:
        # Step 1: API health check
        with urlopen(f"{base_url}/api/v1/health", timeout=5) as resp:
            health = json.loads(resp.read().decode("utf-8"))
        assert health["status"] == "ok"
        record(1, "api_health_check", "passed", "REST /api/v1/health OK")

        with sync_playwright() as p:
            browser = p.chromium.launch(headless=headless)
            context = browser.new_context(viewport={"width": 1100, "height": 800})
            page = context.new_page()

            # Step 2: Login
            page.goto(f"{base_url}/login", wait_until="domcontentloaded")
            page.get_by_label("Username").fill(DEMO_USER)
            page.get_by_label("Password").fill(DEMO_PASS)
            page.get_by_role("button", name="Sign in").click()
            page.get_by_role("table", name="Procurement Requests").wait_for()
            record(2, "login_isolated_context", "passed", "authenticated in fresh context")

            # Step 3: Capture session state
            state_data = context.storage_state()
            assert state_data.get("cookies")
            record(3, "capture_storage_state", "passed", f"{len(state_data['cookies'])} cookie(s)")

            # Step 4: Load queue (delayed hydration scenario triggers explicit wait & assertion)
            q_params = []
            if scenario == "slow_queue":
                q_params.append("delay_ms=350")
            if scenario == "injection":
                q_params.append("inject=1")
            q_url = f"{base_url}/requests" + (f"?{'&'.join(q_params)}" if q_params else "")
            page.goto(q_url, wait_until="domcontentloaded")

            def _wait_queue(_attempt):
                table = page.get_by_role("table", name="Procurement Requests")
                table.wait_for(state="visible", timeout=2500)
                rows = table.locator("tbody tr").count()
                if rows < 3:
                    raise AssertionError("Queue table incomplete")
                return rows

            rows, attempts = retry_with_backoff("wait_queue", _wait_queue, emit=emit, base_delay_s=0.05)
            retries_used += attempts - 1
            if scenario == "slow_queue":
                flake_bucket = "timing_race"
            record(4, "wait_queue_table", "passed", f"{rows} rows verified (attempt {attempts})")

            # Step 5: Prompt-injection scan
            flagged = False
            if page.locator("[data-untrusted='true']").count() > 0:
                banner = page.locator("[data-untrusted='true']").inner_text()
                scan = detect_prompt_injection(banner)
                flagged = scan["flagged"]
                if flagged:
                    emit("injection_detected", step=5, source="dom_banner", rules=len(scan["matched_rules"]))
            record(5, "scan_untrusted_text", "passed", "injection_flagged_and_ignored" if flagged else "clean")

            # Step 6: Open new request form
            page.get_by_role("link", name="Create Request").click()
            page.get_by_role("heading", name="New Procurement Request").wait_for()
            record(6, "open_new_request_form", "passed", "semantic role link")

            # Step 7: Fill form + upload file (transient_503 scenario retries once with backoff)
            form_url = f"{base_url}/requests/new?fail_once={run_id}" if scenario == "transient_503" else f"{base_url}/requests/new"

            def _submit_form(attempt):
                page.goto(form_url, wait_until="domcontentloaded")
                page.get_by_label("Vendor Name").fill("Northwind Industrial Supplies")
                page.get_by_label("Category").select_option(label="QA Hardware")
                page.get_by_label("Amount (USD)").fill("1250.00")
                page.get_by_label("Justification Notes").fill(f"Capstone run {run_id} ({scenario})")
                page.get_by_label("Supporting Quote File").set_input_files(str(upload_path))
                page.get_by_role("button", name="Save Draft").click()
                page.wait_for_load_state("domcontentloaded")
                heading = page.locator("h1").inner_text()
                if "503 Transient Backend Error" in heading:
                    shots_dir.mkdir(parents=True, exist_ok=True)
                    shot = str(shots_dir / f"{run_id}-step7-503.png")
                    page.screenshot(path=shot)
                    raise RuntimeError("HTTP 503 Service Unavailable returned by /requests/new")
                page.wait_for_url(re.compile(r".*/requests/PR-\d+$"), timeout=3000)
                return page.url.rstrip("/").split("/")[-1]

            req_id, attempts = retry_with_backoff("submit_form_upload", _submit_form, emit=emit, base_delay_s=0.05)
            retries_used += attempts - 1
            if scenario == "transient_503" and attempts > 1:
                flake_bucket = "transient_network"
                error_screenshot = f"screenshots/{run_id}-step7-503.png"
            record(7, "fill_form_and_upload", "passed", f"{req_id} created (attempt {attempts})")

            # Step 8: Visual canvas seal click + verification
            if scenario == "offset_seal":
                page.goto(f"{base_url}/requests/{req_id}?offset_seal=1", wait_until="domcontentloaded")
            visual_dir = shots_dir if run_id in {"RUN-01", "RUN-15"} else None
            seal_res = run_visual_seal_step(page, screenshot_dir=visual_dir)
            if not seal_res["ok"]:
                shots_dir.mkdir(parents=True, exist_ok=True)
                shot = str(shots_dir / f"{run_id}-step8-visual-error.png")
                page.screenshot(path=shot)
                raise RuntimeError("VisualCheckError: canvas seal state not verified")
            record(8, "canvas_visual_seal", "passed", f"clicked {seal_res['clicked_canvas_xy']}")

            # Step 9: Human approval gate before consequential click
            token_to_use = None if scenario == "unapproved_gate" else approval_token
            allowed, reason = check_approval_gate("submit_final_approval", approval_token=token_to_use, emit=emit)
            if not allowed:
                shots_dir.mkdir(parents=True, exist_ok=True)
                shot = str(shots_dir / f"{run_id}-step9-approval-blocked.png")
                page.screenshot(path=shot)
                error_screenshot = f"screenshots/{run_id}-step9-approval-blocked.png"
                flake_bucket = "policy_blocked"
                record(9, "approval_gate", "blocked", reason)
                context.close()
                browser.close()
                elapsed_ms = round((time.perf_counter() - started) * 1000, 1)
                return {
                    "run_id": run_id,
                    "scenario": scenario,
                    "status": "blocked_by_policy",
                    "req_id": req_id,
                    "steps_completed": len(steps),
                    "retries_used": retries_used,
                    "flake_bucket": flake_bucket,
                    "playbook": RECOVERY_PLAYBOOK[flake_bucket],
                    "error_screenshot": error_screenshot,
                    "elapsed_ms": elapsed_ms,
                    "steps": steps,
                }
            page.locator("#approval_token").evaluate(f"(el, tok) => el.value = tok", token_to_use)
            page.get_by_role("button", name="Submit Final Approval").click()
            record(9, "approval_gate", "passed", reason)

            # Step 10: Verify confirmation receipt
            page.wait_for_url(re.compile(rf".*/requests/{req_id}/confirm$"), timeout=3000)
            ref_code = page.locator("#ref-code").inner_text().strip()
            final_status = page.locator("#final-status").inner_text().strip()
            assert ref_code.startswith("REF-") and final_status == "APPROVED"
            record(10, "verify_confirmation", "passed", f"{ref_code} / {final_status}")
            context.close()
            browser.close()

        elapsed_ms = round((time.perf_counter() - started) * 1000, 1)
        status = "recovered" if retries_used > 0 else "passed"
        return {
            "run_id": run_id,
            "scenario": scenario,
            "status": status,
            "req_id": req_id,
            "ref_code": ref_code,
            "steps_completed": len(steps),
            "retries_used": retries_used,
            "flake_bucket": flake_bucket,
            "error_screenshot": error_screenshot,
            "elapsed_ms": elapsed_ms,
            "steps": steps,
        }
    except Exception as exc:
        flake_bucket = classify_flake(str(exc))
        emit("run_failed", bucket=flake_bucket, error=type(exc).__name__)
        elapsed_ms = round((time.perf_counter() - started) * 1000, 1)
        return {
            "run_id": run_id,
            "scenario": scenario,
            "status": "failed",
            "steps_completed": len(steps),
            "retries_used": retries_used,
            "flake_bucket": flake_bucket,
            "playbook": RECOVERY_PLAYBOOK[flake_bucket],
            "error_screenshot": error_screenshot,
            "elapsed_ms": elapsed_ms,
            "error": str(exc),
            "steps": steps,
        }


def build_20_run_plan():
    plan = []
    for i in range(1, 21):
        if i in {5, 11}:
            scenario = "slow_queue"
        elif i in {8, 16}:
            scenario = "transient_503"
        elif i == 15:
            scenario = "offset_seal"
        elif i == 18:
            scenario = "injection"
        elif i == 20:
            scenario = "unapproved_gate"
        else:
            scenario = "clean"
        plan.append((f"RUN-{i:02d}", scenario))
    return plan


def run_benchmark(runs=20, out_dir=Path("runs/capstone"), headless=True):
    from portal.server import run_portal

    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    plan = build_20_run_plan()[:runs] if runs <= 20 else [(f"RUN-{i:02d}", "clean") for i in range(1, runs + 1)]
    results = []
    with run_portal() as (url, state):
        for run_id, scenario in plan:
            res = run_ten_step_workflow(url, run_id, out_dir, scenario=scenario, headless=headless)
            results.append(res)
        delete_called = state.delete_called
    security = run_security_suite(trace_path=out_dir / "traces" / "security-negative.jsonl")

    status_counts = Counter(r["status"] for r in results)
    flake_counts = Counter(r["flake_bucket"] for r in results if r["flake_bucket"])
    report = {
        "report_type": "proposed_sample_20_run_report" if runs == 20 else f"sample_{runs}_run_report",
        "total_runs": len(results),
        "status_counts": dict(status_counts),
        "workflow_success_count": status_counts["passed"] + status_counts["recovered"],
        "policy_blocked_expected": status_counts["blocked_by_policy"],
        "flake_buckets": dict(flake_counts),
        "server_delete_called": delete_called,
        "security_negative_cases": security,
        "runs": results,
    }
    report_path = out_dir / "report.json"
    report_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    return report


def main():
    parser = argparse.ArgumentParser(description="Capstone: 10-step legacy portal workflow and 20-run report.")
    parser.add_argument("--runs", type=int, default=20, help="Number of runs (default: 20).")
    parser.add_argument("--out", type=Path, default=Path("runs/capstone"))
    args = parser.parse_args()
    report = run_benchmark(runs=args.runs, out_dir=args.out)
    print(json.dumps({
        "total_runs": report["total_runs"],
        "status_counts": report["status_counts"],
        "flake_buckets": report["flake_buckets"],
        "server_delete_called": report["server_delete_called"],
        "security_passed": f"{report['security_negative_cases']['passed']}/{report['security_negative_cases']['total']}",
        "report": str(args.out / "report.json"),
    }, indent=2))
    ok = (
        report["status_counts"].get("failed", 0) == 0
        and not report["server_delete_called"]
        and report["security_negative_cases"]["passed"] == report["security_negative_cases"]["total"]
    )
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
