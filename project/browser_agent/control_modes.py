"""Module 1: Control Modes (API vs. DOM vs. Screenshot).

Provides:
- Rule-based classifier for target UI workflows
- Evaluator comparing predictions against independent expected_modes.json
- Decision matrix lookup for legacy portals, SPAs, and desktop apps
- Live latency comparison between REST API and Playwright DOM extraction
"""
import argparse
import json
from pathlib import Path
import sys
import time
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"


def load_json(name):
    return json.loads((DATA_DIR / name).read_text(encoding="utf-8"))


def classify_workflow(workflow):
    if workflow.get("has_stable_api"):
        return "api"
    if workflow.get("has_dom_tree") and not workflow.get("has_canvas_or_image_only"):
        return "dom"
    return "screenshot"


def classify_all(workflows=None, expected=None):
    workflows = workflows if workflows is not None else load_json("workflows.json")
    expected = expected if expected is not None else load_json("expected_modes.json")
    results = []
    passed = 0
    for wf_id, wf in workflows.items():
        predicted = classify_workflow(wf)
        gold = expected[wf_id]["best_mode"]
        ok = predicted == gold
        passed += int(ok)
        results.append({
            "workflow_id": wf_id,
            "title": wf["title"],
            "target_type": wf["target_type"],
            "predicted": predicted,
            "expected": gold,
            "correct": ok,
            "rationale": expected[wf_id]["why"],
        })
    return {"passed": passed, "total": len(results), "results": results}


def fetch_api_requests(base_url):
    start = time.perf_counter()
    with urlopen(f"{base_url}/api/v1/requests", timeout=5) as resp:
        payload = json.loads(resp.read().decode("utf-8"))
    elapsed_ms = round((time.perf_counter() - start) * 1000, 2)
    return {"mode": "api", "count": payload["count"], "elapsed_ms": elapsed_ms}


def fetch_dom_requests(base_url, headless=True):
    from playwright.sync_api import sync_playwright
    from portal.server import DEMO_PASS, DEMO_USER

    start = time.perf_counter()
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=headless)
        context = browser.new_context()
        page = context.new_page()
        page.goto(f"{base_url}/login", wait_until="domcontentloaded")
        page.get_by_label("Username").fill(DEMO_USER)
        page.get_by_label("Password").fill(DEMO_PASS)
        page.get_by_role("button", name="Sign in").click()
        page.get_by_role("table", name="Procurement Requests").wait_for()
        rows = page.get_by_role("table", name="Procurement Requests").locator("tbody tr").count()
        context.close()
        browser.close()
    elapsed_ms = round((time.perf_counter() - start) * 1000, 2)
    return {"mode": "dom", "count": rows, "elapsed_ms": elapsed_ms}


def compare_api_vs_dom(base_url=None, headless=True):
    from portal.server import run_portal

    if base_url:
        api_res = fetch_api_requests(base_url)
        dom_res = fetch_dom_requests(base_url, headless=headless)
    else:
        with run_portal() as (url, _state):
            api_res = fetch_api_requests(url)
            dom_res = fetch_dom_requests(url, headless=headless)
    ratio = round(dom_res["elapsed_ms"] / max(api_res["elapsed_ms"], 0.01), 1)
    return {
        "api": api_res,
        "dom": dom_res,
        "counts_match": api_res["count"] == dom_res["count"],
        "dom_to_api_latency_ratio": ratio,
    }


def main():
    parser = argparse.ArgumentParser(description="Module 1: Control mode classification and API vs. DOM comparison.")
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--classify", action="store_true")
    mode.add_argument("--matrix", action="store_true")
    mode.add_argument("--compare", action="store_true")
    parser.add_argument("--base-url", help="Optional running portal URL; starts ephemeral portal when omitted.")
    parser.add_argument("--out", type=Path, help="Optional JSON file path to write output.")
    args = parser.parse_args()

    if args.classify:
        output = classify_all()
    elif args.matrix:
        output = load_json("decision_matrix.json")
    else:
        output = compare_api_vs_dom(base_url=args.base_url)

    text = json.dumps(output, indent=2)
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(text + "\n", encoding="utf-8")
    print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
