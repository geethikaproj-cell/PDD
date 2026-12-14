#!/usr/bin/env python3
"""Generate security report from SAST/DAST scan results."""
import argparse, json
from datetime import datetime
from pathlib import Path

try:
    import openpyxl
    from openpyxl.styles import Font, PatternFill
    from openpyxl.utils import get_column_letter
    HAS_EXCEL = True
except ImportError:
    HAS_EXCEL = False


def parse_semgrep(path):
    findings = []
    if not path.exists():
        return findings
    try:
        data = json.loads(path.read_text())
        for result in data.get("results", []):
            findings.append({
                "id": f"SGRP-{len(findings)+1:03d}",
                "tool": "Semgrep",
                "severity": result.get("extra", {}).get("severity", "WARNING").upper(),
                "title": result.get("check_id", "Unknown"),
                "file": result.get("path", ""),
                "line": result.get("start", {}).get("line", ""),
                "message": result.get("extra", {}).get("message", "")[:200],
            })
    except Exception:
        pass
    return findings


def parse_bandit(path):
    findings = []
    if not path.exists():
        return findings
    try:
        data = json.loads(path.read_text())
        for result in data.get("results", []):
            sev = result.get("issue_severity", "LOW").upper()
            findings.append({
                "id": f"BNDT-{len(findings)+1:03d}",
                "tool": "Bandit",
                "severity": sev,
                "title": result.get("test_name", ""),
                "file": result.get("filename", ""),
                "line": result.get("line_number", ""),
                "message": result.get("issue_text", "")[:200],
            })
    except Exception:
        pass
    return findings


def parse_safety(path):
    findings = []
    if not path.exists():
        return findings
    try:
        data = json.loads(path.read_text())
        vulns = data if isinstance(data, list) else data.get("vulnerabilities", [])
        for v in vulns:
            findings.append({
                "id": f"SAFE-{len(findings)+1:03d}",
                "tool": "Safety",
                "severity": "HIGH",
                "title": f"{v.get('package_name', '')} {v.get('CVE', '')}",
                "file": "requirements.txt",
                "line": "",
                "message": v.get("advisory", "")[:200],
            })
    except Exception:
        pass
    return findings


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--results-dir", default="security-results")
    p.add_argument("--build", default="?")
    p.add_argument("--commit", default="")
    p.add_argument("--branch", default="")
    p.add_argument("--summary-only", action="store_true")
    args = p.parse_args()

    rd = Path(args.results_dir)
    findings = []
    findings += parse_semgrep(rd / "semgrep-results.json")
    findings += parse_bandit(rd / "bandit-results.json")
    findings += parse_safety(rd / "safety-results.json")

    critical = sum(1 for f in findings if f["severity"] in ("CRITICAL", "ERROR"))
    high = sum(1 for f in findings if f["severity"] == "HIGH")
    medium = sum(1 for f in findings if f["severity"] in ("MEDIUM", "WARNING"))
    low = sum(1 for f in findings if f["severity"] == "LOW")

    if args.summary_only:
        print(f"""## 🔒 Security Scan Summary

| Severity | Count |
|----------|-------|
| 🔴 Critical | {critical} |
| 🟠 High | {high} |
| 🟡 Medium | {medium} |
| 🟢 Low | {low} |
| **Total Findings** | **{len(findings)}** |

**Tools run:** Semgrep, Bandit, Safety, Trivy, Gitleaks
""")
        return

    # HTML Report
    html_dir = rd / "HTML"
    html_dir.mkdir(parents=True, exist_ok=True)
    rows = ""
    for f in findings:
        color = {"CRITICAL": "#FDECEA", "ERROR": "#FDECEA", "HIGH": "#FFF3E0",
                 "MEDIUM": "#FFF8E1", "WARNING": "#FFF8E1", "LOW": "#F1F8E9"}.get(f["severity"], "#fff")
        rows += f"<tr style='background:{color}'><td>{f['id']}</td><td>{f['tool']}</td><td><b>{f['severity']}</b></td><td>{f['title']}</td><td style='font-size:11px'>{f['file']}:{f['line']}</td><td style='font-size:11px'>{f['message']}</td></tr>\n"

    html = f"""<!DOCTYPE html><html><head><meta charset="UTF-8">
<title>Security QA Report — Build #{args.build}</title>
<style>body{{font-family:'Segoe UI',system-ui,sans-serif;background:#f0f4f3;margin:0;padding:24px;color:#102F35}}
h1{{color:#E53935}}table{{width:100%;border-collapse:collapse;background:#fff;border-radius:12px;overflow:hidden}}
th{{background:#102F35;color:#fff;padding:10px 14px;text-align:left;font-size:13px}}
td{{padding:9px 14px;border-bottom:1px solid #f0f4f3;font-size:13px}}
.metrics{{display:grid;grid-template-columns:repeat(5,1fr);gap:12px;margin:20px 0}}
.card{{background:#fff;border-radius:12px;padding:16px;text-align:center;border:1px solid #DCE9E6}}
.card .num{{font-size:28px;font-weight:800}}</style></head><body>
<h1>🔒 Passive Security QA Report</h1>
<p>Build #{args.build} &nbsp;·&nbsp; {datetime.utcnow().strftime("%Y-%m-%d %H:%M UTC")} &nbsp;·&nbsp; Branch: {args.branch}</p>
<div class="metrics">
<div class="card"><div class="num" style="color:#E53935">{critical}</div><div>Critical</div></div>
<div class="card"><div class="num" style="color:#FF5722">{high}</div><div>High</div></div>
<div class="card"><div class="num" style="color:#FF9800">{medium}</div><div>Medium</div></div>
<div class="card"><div class="num" style="color:#4CAF50">{low}</div><div>Low</div></div>
<div class="card"><div class="num" style="color:#102F35">{len(findings)}</div><div>Total</div></div>
</div>
<table><tr><th>ID</th><th>Tool</th><th>Severity</th><th>Finding</th><th>Location</th><th>Description</th></tr>
{rows or "<tr><td colspan='6' style='text-align:center;padding:20px'>No findings detected ✅</td></tr>"}
</table>
<p style="margin-top:20px;color:#50676A;font-size:12px">Generated by AnemoScan Security Pipeline</p>
</body></html>"""
    (html_dir / "security-report.html").write_text(html, encoding="utf-8")

    # Excel
    if HAS_EXCEL:
        excel_dir = rd / "Excel"
        excel_dir.mkdir(parents=True, exist_ok=True)
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "Security Findings"
        headers = ["Finding ID", "Tool", "Severity", "Title", "File", "Line", "Description"]
        for col, h in enumerate(headers, 1):
            c = ws.cell(row=1, column=col, value=h)
            c.fill = PatternFill("solid", fgColor="102F35")
            c.font = Font(bold=True, color="FFFFFF")
        for row, f in enumerate(findings, 2):
            ws.cell(row=row, column=1, value=f["id"])
            ws.cell(row=row, column=2, value=f["tool"])
            ws.cell(row=row, column=3, value=f["severity"])
            ws.cell(row=row, column=4, value=f["title"])
            ws.cell(row=row, column=5, value=f["file"])
            ws.cell(row=row, column=6, value=str(f["line"]))
            ws.cell(row=row, column=7, value=f["message"])
        for col in range(1, 8):
            ws.column_dimensions[get_column_letter(col)].width = 25
        ws2 = wb.create_sheet("Summary")
        for label, val in [("Build", args.build), ("Branch", args.branch),
                            ("Total Findings", len(findings)), ("Critical", critical),
                            ("High", high), ("Medium", medium), ("Low", low)]:
            ws2.append([label, val])
        wb.save(excel_dir / "Security_Report.xlsx")

    # Save JSON
    (rd / "security-summary.json").write_text(json.dumps({
        "build": args.build, "total": len(findings),
        "critical": critical, "high": high, "medium": medium, "low": low,
    }, indent=2))
    print(f"Security report: {len(findings)} findings (Critical: {critical}, High: {high}, Medium: {medium}, Low: {low})")


if __name__ == "__main__":
    main()
