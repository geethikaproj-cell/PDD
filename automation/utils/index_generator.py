#!/usr/bin/env python3
"""Generate GitHub Pages index.html with links to all historical builds."""
import argparse
import os
from datetime import datetime
from pathlib import Path


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--pages-dir", default="gh-pages")
    p.add_argument("--build-number", default="?")
    args = p.parse_args()

    pages = Path(args.pages_dir)
    history_dir = pages / "reports" / "history"
    builds = sorted([d.name for d in history_dir.iterdir() if d.is_dir()], reverse=True) \
        if history_dir.exists() else []

    build_rows = ""
    for b in builds:
        num = b.replace("build-", "")
        build_rows += f"""
        <tr>
          <td><a href="reports/history/{b}/execution-report.html">#{num}</a></td>
          <td><a href="reports/history/{b}/execution-report.html">View Report</a></td>
          <td><a href="reports/history/{b}/summary.md">Summary</a></td>
        </tr>"""

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>AnemoScan — E2E Reports</title>
<style>
  body{{font-family:'Segoe UI',system-ui,sans-serif;background:#f0f4f3;margin:0;padding:40px;color:#102F35}}
  h1{{color:#00675F;margin-bottom:4px}}
  .sub{{color:#50676A;margin-bottom:32px}}
  .latest{{background:#DDF3ED;border-radius:16px;padding:24px;margin-bottom:32px;border:1px solid #00675F}}
  .latest h2{{margin:0 0 8px;color:#00675F}}
  .latest a{{color:#00675F;font-weight:700;font-size:18px}}
  table{{width:100%;border-collapse:collapse;background:#fff;border-radius:16px;overflow:hidden}}
  th{{background:#102F35;color:#fff;padding:12px 16px;text-align:left}}
  td{{padding:10px 16px;border-bottom:1px solid #f0f4f3}}
  a{{color:#00675F;text-decoration:none}}
  a:hover{{text-decoration:underline}}
</style>
</head>
<body>
<h1>🩸 AnemoScan — E2E Test Reports</h1>
<p class="sub">Automated Appium test execution reports · Updated on every push</p>

<div class="latest">
  <h2>Latest Report — Build #{args.build_number}</h2>
  <a href="reports/latest/execution-report.html">📊 View Latest Execution Report</a>
  &nbsp;&nbsp;|&nbsp;&nbsp;
  <a href="reports/latest/dashboard.html">📈 Dashboard</a>
  &nbsp;&nbsp;|&nbsp;&nbsp;
  <a href="reports/latest/summary.md">📄 Summary</a>
</div>

<h2>Build History</h2>
<table>
  <tr><th>Build</th><th>Report</th><th>Summary</th></tr>
  {build_rows or "<tr><td colspan='3'>No historical builds yet.</td></tr>"}
</table>

<p style="margin-top:24px;color:#50676A;font-size:13px">
  Generated: {datetime.utcnow().strftime("%Y-%m-%d %H:%M UTC")}
</p>
</body>
</html>"""

    out = pages / "index.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(html, encoding="utf-8")
    print(f"Index page written: {out}")


if __name__ == "__main__":
    main()
