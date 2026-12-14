#!/usr/bin/env python3
"""Build the Master QA & Security Portal index page."""
import argparse
from datetime import datetime
from pathlib import Path


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--build", default="?")
    p.add_argument("--commit", default="")
    p.add_argument("--branch", default="")
    p.add_argument("--output", default="gh-pages/portal")
    args = p.parse_args()

    out = Path(args.output)
    out.mkdir(parents=True, exist_ok=True)

    base = "https://geethikaproj-cell.github.io/PDD"

    html = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>AnemoScan — Master QA & Security Portal</title>
<style>
body{{font-family:'Segoe UI',system-ui,sans-serif;background:#f0f4f3;margin:0;padding:0;color:#102F35}}
.header{{background:linear-gradient(135deg,#102F35,#00675F);color:#fff;padding:40px;text-align:center}}
.header h1{{margin:0 0 8px;font-size:32px;font-weight:800}}
.header p{{margin:0;opacity:.8}}
.body{{padding:40px;max-width:1200px;margin:0 auto}}
.grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(280px,1fr));gap:20px;margin:32px 0}}
.card{{background:#fff;border-radius:20px;padding:28px;border:1px solid #DCE9E6;transition:box-shadow .2s}}
.card:hover{{box-shadow:0 4px 24px rgba(0,0,0,.08)}}
.card .icon{{font-size:36px;margin-bottom:12px}}
.card h3{{margin:0 0 8px;color:#102F35}}
.card p{{margin:0 0 16px;color:#50676A;font-size:14px}}
.card a{{display:inline-block;background:#00675F;color:#fff;padding:10px 20px;border-radius:10px;text-decoration:none;font-size:14px;font-weight:600}}
.card a:hover{{background:#005048}}
.meta{{background:#fff;border-radius:16px;padding:20px;border:1px solid #DCE9E6;margin-bottom:24px}}
.meta table{{width:100%;border-collapse:collapse}}
.meta td{{padding:6px 12px;font-size:14px}}
.meta td:first-child{{font-weight:600;color:#50676A;width:140px}}
</style></head><body>
<div class="header">
  <h1>🩸 AnemoScan — Master QA & Security Portal</h1>
  <p>Automated testing, security scanning, and performance monitoring</p>
</div>
<div class="body">
  <div class="meta">
    <table>
      <tr><td>Build</td><td>#{args.build}</td><td>Branch</td><td><code>{args.branch}</code></td></tr>
      <tr><td>Commit</td><td><code>{args.commit[:12]}</code></td><td>Generated</td><td>{datetime.utcnow().strftime("%Y-%m-%d %H:%M UTC")}</td></tr>
    </table>
  </div>

  <div class="grid">
    <div class="card">
      <div class="icon">📱</div>
      <h3>Appium Mobile QA</h3>
      <p>450+ automated Appium E2E tests against the AnemoScan Android app on a real emulator.</p>
      <a href="{base}/reports/latest/execution-report.html">View Appium Report</a>
    </div>
    <div class="card">
      <div class="icon">🌐</div>
      <h3>Selenium Web QA</h3>
      <p>400+ Selenium tests against the live GitHub Pages deployment URL.</p>
      <a href="{base}/reports/latest/selenium-report.html">View Selenium Report</a>
    </div>
    <div class="card">
      <div class="icon">🔥</div>
      <h3>k6 Load Testing</h3>
      <p>Baseline load test: 100 virtual users × 60s. RPS, latency, P95, error rate.</p>
      <a href="{base}/portal/load-test-report.html">View Load Report</a>
    </div>
    <div class="card">
      <div class="icon">🔒</div>
      <h3>Passive Security QA</h3>
      <p>SAST with Semgrep + Bandit, secret scanning with Gitleaks, CVE detection with Safety + Trivy.</p>
      <a href="{base}/portal/security-report.html">View Security Report</a>
    </div>
    <div class="card">
      <div class="icon">📊</div>
      <h3>Report History</h3>
      <p>Historical test execution archive — browse all previous build reports.</p>
      <a href="{base}/reports/">Browse History</a>
    </div>
    <div class="card">
      <div class="icon">📋</div>
      <h3>Latest Summary</h3>
      <p>Markdown execution summary with pass/fail counts and test distribution.</p>
      <a href="{base}/reports/latest/summary.md">View Summary</a>
    </div>
  </div>
</div>
<p style="text-align:center;color:#50676A;font-size:13px;padding:24px">AnemoScan CI/CD Pipeline · Build #{args.build}</p>
</body></html>"""

    (out / "index.html").write_text(html, encoding="utf-8")
    print(f"Master portal written to {out / 'index.html'}")


if __name__ == "__main__":
    main()
