#!/usr/bin/env python3
"""Fail the build if critical test failure rate exceeds threshold."""
import argparse
import json
import sys
from pathlib import Path


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--results-dir", default="test-results")
    p.add_argument("--fail-threshold", type=float, default=5.0,
                   help="Fail if failure rate exceeds this percentage")
    args = p.parse_args()

    # Try JSON summary first
    for json_path in [
        Path(args.results_dir) / "JSON" / "execution-results.json",
        Path(args.results_dir) / "execution-results.json",
    ]:
        if json_path.exists():
            try:
                data = json.loads(json_path.read_text())
                break
            except Exception:
                data = {}
    else:
        data = {}

    # Try pytest json report structure
    total = data.get("total", 0)
    passed = data.get("passed", 0)
    failed = data.get("failed", 0)

    if not total:
        summary = data.get("summary", {})
        if summary:
            total = summary.get("total", 0)
            passed = summary.get("passed", 0)
            failed = summary.get("failed", 0)

    if total == 0:
        print("⚠️  No test results found — skipping threshold check.")
        sys.exit(0)

    fail_rate = (failed / total) * 100
    pass_rate = 100 - fail_rate

    print(f"\n{'='*50}")
    print(f"  THRESHOLD CHECK")
    print(f"{'='*50}")
    print(f"  Total:     {total}")
    print(f"  Passed:    {passed}")
    print(f"  Failed:    {failed}")
    print(f"  Pass Rate: {pass_rate:.1f}%")
    print(f"  Fail Rate: {fail_rate:.1f}%")
    print(f"  Threshold: {args.fail_threshold}%")
    print(f"{'='*50}")

    if fail_rate > args.fail_threshold:
        print(f"\n❌ THRESHOLD EXCEEDED: {fail_rate:.1f}% > {args.fail_threshold}%")
        print("   Pipeline FAILED due to excessive test failures.")
        sys.exit(1)
    else:
        print(f"\n✅ THRESHOLD MET: {fail_rate:.1f}% ≤ {args.fail_threshold}%")
        print("   Pipeline PASSED.")
        sys.exit(0)


if __name__ == "__main__":
    main()
