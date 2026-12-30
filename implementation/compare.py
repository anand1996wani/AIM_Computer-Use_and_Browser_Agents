"""Compare your finished build with the reference project by files and behaviour.

Run from inside implementation/learner-agent once all five modules are complete:

    python ../compare.py

Or compare any two folders:

    python ../compare.py --implemented path/to/build --reference path/to/project
"""
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
SKIP_DIRS = {".venv", "runs", "__pycache__", ".git"}
SKIP_FILES = {".env", ".DS_Store", "storage_state.json", "debug.log"}


def lines(path):
    text = path.read_bytes().decode("utf-8-sig", errors="replace").replace("\r\n", "\n")
    text = text.replace("\u2013", "-")
    return [line.rstrip() for line in text.split("\n") if line.strip()]


def project_files(root):
    found = set()
    for path in root.rglob("*"):
        rel = path.relative_to(root)
        if (
            path.is_file()
            and not SKIP_DIRS.intersection(rel.parts)
            and path.name not in SKIP_FILES
            and path.suffix != ".jsonl"
        ):
            found.add(rel.as_posix())
    return found


def compare_files(implemented, reference):
    ref_files, mine = project_files(reference), project_files(implemented)
    rows, same = [], 0
    for name in sorted(ref_files):
        ref_lines = lines(reference / name)
        if name not in mine:
            rows.append((name, len(ref_lines), "-", "MISSING"))
            continue
        my_lines = lines(implemented / name)
        status = "identical" if my_lines == ref_lines else "DIFFERENT"
        same += status == "identical"
        rows.append((name, len(ref_lines), len(my_lines), status))
    extra = sorted(mine - ref_files)
    return rows, same, len(ref_files), extra


def run(root, *args):
    env = {k: v for k, v in os.environ.items() if k != "OPENAI_API_KEY"}
    return subprocess.run([sys.executable, *args], cwd=root, env=env, capture_output=True, text=True, timeout=600)


def behaviour(root, scratch, label):
    tests = run(root, "-m", "unittest", "discover", "-s", "tests")
    out = scratch / label
    cap = run(root, "-m", "browser_agent.capstone", "--runs", "20", "--out", str(out))
    report = json.loads((out / "report.json").read_text(encoding="utf-8")) if (out / "report.json").is_file() else None
    summary = tests.stderr.strip().splitlines()
    ran = next((line for line in summary if line.startswith("Ran ")), "Ran ? tests")
    return {
        "tests_ok": tests.returncode == 0,
        "tests_summary": ran,
        "capstone_ok": cap.returncode == 0,
        "status_counts": report["status_counts"] if report else None,
        "flake_buckets": report["flake_buckets"] if report else None,
        "security_passed": report["security_negative_cases"]["passed"] if report else None,
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--implemented", type=Path, default=Path.cwd())
    parser.add_argument("--reference", type=Path, default=HERE.parent / "project")
    args = parser.parse_args()

    impl, ref = args.implemented.resolve(), args.reference.resolve()
    rows, same, total, extra = compare_files(impl, ref)
    print(f"Files matching reference: {same}/{total}")
    for name, rl, ml, status in rows:
        if status != "identical":
            print(f"  [{status}] {name} (ref {rl} lines, yours {ml} lines)")
    if extra:
        print("Extra files:", ", ".join(extra))

    with tempfile.TemporaryDirectory() as tmp:
        scratch = Path(tmp)
        b_ref = behaviour(ref, scratch, "ref")
        b_impl = behaviour(impl, scratch, "impl")

    print("\nBehaviour comparison:")
    print("  reference:  ", json.dumps(b_ref))
    print("  implemented:", json.dumps(b_impl))
    match = (
        same == total
        and not extra
        and b_ref["tests_ok"] and b_impl["tests_ok"]
        and b_ref["status_counts"] == b_impl["status_counts"]
        and b_ref["flake_buckets"] == b_impl["flake_buckets"]
        and b_ref["security_passed"] == b_impl["security_passed"]
    )
    print("\nMATCH:", "YES" if match else "NO")
    return 0 if match else 1


if __name__ == "__main__":
    sys.exit(main())
