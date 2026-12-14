#!/usr/bin/env python3
"""Print GitHub Actions summary for Selenium QA."""
import argparse, json
from datetime import datetime
from pathlib import Path


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--results-dir", default="selenium-results")
    p.add_argument("--build", default="?")
    p.add_argument("--base-url", default="")
    p.add_argument("--commit", default="")
    p.add_argument("--branch", default="")
    args = p.parse_args()

    data = {}
    for path in [Path(args.results_dir) / "execution-results.json",
                 Path(args.results_dir) / "JSON" / "execution-results.json"]:
        if path.exists():
            try:
                data = json.loads(path.read_text())
                break
            except Exception:
                pass

    total = data.get("total", 0)
    passed = data.get("passed", 0)
    failed = data.get("failed", 0)
    pass_rate = data.get("pass_rate", 0)
    status = "✅ PASS" if pass_rate >= 95 else ("⚠️ WARN" if pass_rate >= 80 else "❌ FAIL")

    print(f"""# 🌐 Selenium QA — Live GitHub Pages Testing

| Field | Value |
|-------|-------|
| **Build** | #{args.build} |
| **Date** | {datetime.utcnow().strftime("%Y-%m-%d %H:%M UTC")} |
| **Target URL** | {args.base_url} |
| **Branch** | `{args.branch}` |
| **Commit** | `{args.commit[:12]}` |
| **Status** | {status} |

## 📊 Execution Metrics

| Metric | Value |
|--------|-------|
| Total Tests | {total} |
| ✅ Passed | {passed} |
| ❌ Failed | {failed} |
| Pass Rate | {pass_rate}% |

## 📄 Reports
- HTML: Selenium_Test_Report in artifacts
- Excel: Selenium_Test_Report.xlsx in artifacts
""")


if __name__ == "__main__":
    main()
