#!/usr/bin/env python3
"""Generate GitHub Actions Step Summary (Stage 21)."""
import argparse
import json
import os
from datetime import datetime
from pathlib import Path


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--results-dir", default="test-results")
    p.add_argument("--build-number", default="?")
    p.add_argument("--commit", default="unknown")
    p.add_argument("--branch", default="unknown")
    p.add_argument("--repo", default="unknown/unknown")
    args = p.parse_args()

    json_path = Path(args.results_dir) / "JSON" / "execution-results.json"
    data = {}
    if json_path.exists():
        try:
            data = json.loads(json_path.read_text())
        except Exception:
            pass

    # Also try the raw pytest json
    raw_path = Path(args.results_dir) / "execution-results.json"
    if not data and raw_path.exists():
        try:
            raw = json.loads(raw_path.read_text())
            summary = raw.get("summary", {})
            data = {
                "total": summary.get("total", 0),
                "passed": summary.get("passed", 0),
                "failed": summary.get("failed", 0),
                "skipped": summary.get("skipped", 0),
            }
            data["pass_rate"] = round(
                data["passed"] / data["total"] * 100, 1
            ) if data["total"] else 0
        except Exception:
            pass

    total = data.get("total", 0)
    passed = data.get("passed", 0)
    failed = data.get("failed", 0)
    skipped = data.get("skipped", 0)
    pass_rate = data.get("pass_rate", 0)
    fail_rate = round(100 - pass_rate, 1) if total else 0

    repo_owner = args.repo.split("/")[0] if "/" in args.repo else args.repo
    pages_url = f"https://{repo_owner}.github.io/{args.repo.split('/')[-1] if '/' in args.repo else args.repo}"

    status_emoji = "✅" if pass_rate >= 95 else ("⚠️" if pass_rate >= 80 else "❌")

    print(f"""# {status_emoji} Android Appium E2E Execution Summary

| Field | Value |
|-------|-------|
| **Build Number** | #{args.build_number} |
| **Execution Date** | {datetime.utcnow().strftime("%Y-%m-%d %H:%M UTC")} |
| **Git Commit** | `{args.commit[:12]}` |
| **Branch** | `{args.branch}` |
| **APK Version** | Debug |
| **Device** | Android Emulator API 30 |
| **Android Version** | Android 11 |

## 📊 Execution Metrics

| Metric | Value |
|--------|-------|
| **Total Test Cases** | {total} |
| ✅ **Passed** | {passed} |
| ❌ **Failed** | {failed} |
| ⊘ **Skipped** | {skipped} |
| **Pass Rate** | {pass_rate}% |
| **Fail Rate** | {fail_rate}% |

## 📄 Reports

| Report | Link |
|--------|------|
| 📊 Excel Report | [Download from Artifacts] |
| 🌐 HTML Report | [{pages_url}/reports/latest/execution-report.html]({pages_url}/reports/latest/execution-report.html) |
| 📸 Screenshots | [Download from Artifacts] |
| 📋 Logs | [Download from Artifacts] |

## 🏷️ Test Distribution

| Module | Tests |
|--------|-------|
| Authentication | 40 |
| Registration | 20 |
| Profile Management | 20 |
| Navigation | 30 |
| Dashboard | 20 |
| Scan / Forms | 40 |
| History / CRUD | 40 |
| Search | 20 |
| Filters | 20 |
| Input Validation | 40 |
| Error Handling | 20 |
| Session Management | 20 |
| Notifications | 20 |
| Accessibility | 20 |
| Responsive UI | 10 |
| Performance Smoke | 20 |
| Regression | 50 |
| **TOTAL** | **410+** |

---
*AnemoScan CI/CD Pipeline — Build #{args.build_number}*
""")


if __name__ == "__main__":
    main()
