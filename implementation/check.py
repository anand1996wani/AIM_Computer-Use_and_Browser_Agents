"""Check your learner-agent against the finished reference in ../project.

Run from inside implementation/learner-agent with your virtual environment active:

    python ../check.py 1          # check Module 1 (and nothing later)
    python ../check.py 3          # check Modules 1, 2 and 3
    python ../check.py all        # final check: every file of every module
    python ../check.py 2 --diff   # also show the exact lines that differ

Needs no API key and no internet. Never reads, prints, or copies .env.
"""
import argparse
import difflib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
REFERENCE = HERE.parent / "project"
STAGES = {
    1: (
        ".gitignore", ".env.example", "requirements.txt",
        "portal/__init__.py", "portal/server.py",
        "browser_agent/__init__.py", "browser_agent/audit.py",
        "data/workflows.json", "data/expected_modes.json",
        "data/decision_matrix.json", "browser_agent/control_modes.py",
    ),
    2: (
        "data/sample_upload.txt", "browser_agent/locators.py",
    ),
    3: (
        "sandbox/Dockerfile", "sandbox/sandbox-policy.json",
        "sandbox/verify_sandbox.py", "browser_agent/visual_agent.py",
    ),
    4: (
        "data/flake_samples.json", "browser_agent/reliability.py",
        "skills/triage-flake/SKILL.md",
    ),
    5: (
        "data/security_cases.json", "browser_agent/safety.py",
        "browser_agent/capstone.py", "AGENTS.md", "tests/test_agent.py",
    ),
}
OK, BAD = "[ OK ]", "[FAIL]"


def normalized(path):
    text = path.read_bytes().decode("utf-8-sig", errors="replace").replace("\r\n", "\n")
    text = text.replace("\u2013", "-")
    return [line.rstrip() for line in text.rstrip("\n").split("\n")]


def compare_file(learner, name, show_diff):
    mine, ref = learner / name, REFERENCE / name
    if not mine.is_file():
        print(f"  {BAD} {name}: file not found. Create it at {mine}")
        return False
    yours, expected = normalized(mine), normalized(ref)
    if yours == expected:
        print(f"  {OK} {name}")
        return True
    mine_text = [(n, line) for n, line in enumerate(yours, start=1) if line.strip()]
    ref_text = [(n, line) for n, line in enumerate(expected, start=1) if line.strip()]
    if [line for _, line in mine_text] == [line for _, line in ref_text]:
        print(f"  {OK} {name} (only blank lines differ: that's fine)")
        return True
    for (num, a), (rnum, b) in zip(mine_text, ref_text):
        if a != b:
            print(f"  {BAD} {name}: first difference at line {num} (ref line {rnum})")
            print(f"           yours:    {a!r}")
            print(f"           expected: {b!r}")
            break
    else:
        print(f"  {BAD} {name}: line count differs (yours {len(mine_text)}, ref {len(ref_text)})")
    if show_diff:
        for line in difflib.unified_diff(expected, yours, "ref/" + name, "yours/" + name, lineterm="", n=1):
            print("           " + line)
    return False


def run(learner, *args):
    env = {k: v for k, v in os.environ.items() if k != "OPENAI_API_KEY"}
    return subprocess.run([sys.executable, *args], cwd=learner, env=env, capture_output=True, text=True, timeout=300)


def check_stage_runtime(learner, stage):
    ok = True
    if stage == 1:
        res = run(learner, "-m", "browser_agent.control_modes", "--classify")
        good = res.returncode == 0 and json.loads(res.stdout)["passed"] == 5
        print(f"  {OK if good else BAD} M1 classify 5 workflows (5/5)")
        ok &= good
    elif stage == 2:
        res = run(learner, "-m", "browser_agent.locators")
        good = res.returncode == 0 and json.loads(res.stdout)["attachment"] == "sample_upload.txt"
        print(f"  {OK if good else BAD} M2 4-step login, form & upload")
        ok &= good
    elif stage == 3:
        pol = run(learner, "-m", "sandbox.verify_sandbox", "--check-url", "http://169.254.169.254/latest/meta-data")
        pol_json = json.loads(pol.stdout) if pol.returncode == 0 else {}
        good_pol = pol.returncode == 0 and pol_json.get("policy_valid") is True
        print(f"  {OK if good_pol else BAD} M3 sandbox policy validation")
        vis = run(learner, "-m", "browser_agent.visual_agent")
        good_vis = vis.returncode == 0 and json.loads(vis.stdout)["ok"] is True
        print(f"  {OK if good_vis else BAD} M3 visual canvas grounding")
        ok &= good_pol and good_vis
    elif stage == 4:
        tri = run(learner, "-m", "browser_agent.reliability", "--triage")
        good_tri = tri.returncode == 0 and json.loads(tri.stdout)["passed"] == 6
        print(f"  {OK if good_tri else BAD} M4 flake triage (6/6)")
        fix = run(learner, "-m", "browser_agent.reliability", "--fixed")
        good_fix = fix.returncode == 0 and json.loads(fix.stdout)["ok"] is True
        print(f"  {OK if good_fix else BAD} M4 fixed explicit-wait script")
        ok &= good_tri and good_fix
    elif stage == 5:
        sec = run(learner, "-m", "browser_agent.safety", "--suite")
        good_sec = sec.returncode == 0 and json.loads(sec.stdout)["passed"] == 5
        print(f"  {OK if good_sec else BAD} M5 negative security suite (5/5)")
        tst = run(learner, "-m", "unittest", "discover", "-s", "tests")
        good_tst = tst.returncode == 0
        print(f"  {OK if good_tst else BAD} M5 full unittest suite")
        with tempfile.TemporaryDirectory() as tmp:
            cap = run(learner, "-m", "browser_agent.capstone", "--runs", "2", "--out", tmp)
            good_cap = cap.returncode == 0 and json.loads(cap.stdout)["total_runs"] == 2
        print(f"  {OK if good_cap else BAD} Capstone 2-run smoke check")
        ok &= good_sec and good_tst and good_cap
    return ok


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("stage", choices=["1", "2", "3", "4", "5", "all"])
    parser.add_argument("--diff", action="store_true")
    parser.add_argument("--dir", type=Path, default=Path.cwd())
    args = parser.parse_args()

    learner = args.dir.resolve()
    target_stages = list(STAGES) if args.stage == "all" else list(range(1, int(args.stage) + 1))
    all_ok = True
    for s in target_stages:
        print(f"\n=== Module {s} files ===")
        for name in STAGES[s]:
            all_ok &= compare_file(learner, name, args.diff)
        print(f"--- Module {s} runtime checks ---")
        all_ok &= check_stage_runtime(learner, s)
    print("\nRESULT:", "PASS" if all_ok else "FAIL")
    return 0 if all_ok else 1


if __name__ == "__main__":
    sys.exit(main())
