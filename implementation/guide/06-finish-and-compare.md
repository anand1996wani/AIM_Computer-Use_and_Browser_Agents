# Step 6: Finish and compare

Once Modules 1–5 are complete inside `implementation/learner-agent`, run both verifiers from inside `implementation/learner-agent`:

```bash
python ../check.py all
python ../compare.py
```

`compare.py` checks:
1. Every file in `project/` matches your build (ignoring blank lines, trailing spaces, and CRLF/LF endings).
2. All 12 tests pass in both `project/` and your build.
3. The 20-run capstone produces identical status counts, flake buckets, and security negative case totals.

Expect:

```text
MATCH: YES
```

Next, read [Step 7: Run the finished project](07-run-the-finished-project.md).
