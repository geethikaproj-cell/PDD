#!/usr/bin/env python3
"""
Generate Excel + HTML reports from pytest JSON results.
Stages 14-16 of the CI/CD pipeline.
"""
import argparse
import json
import os
from datetime import datetime
from pathlib import Path

try:
    import openpyxl
    from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
    from openpyxl.utils import get_column_letter
    HAS_EXCEL = True
except ImportError:
    HAS_EXCEL = False

try:
    from jinja2 import Template
    HAS_JINJA = True
except ImportError:
    HAS_JINJA = False


def parse_args():
    p = argparse.ArgumentParser(description="Generate test reports")
    p.add_argument("--results-dir", default="test-results")
    p.add_argument("--build-number", default="?")
    p.add_argument("--commit", default="unknown")
    p.add_argument("--branch", default="unknown")
    return p.parse_args()


def load_results(results_dir):
    json_path = Path(results_dir) / "execution-results.json"
    if not json_path.exists():
        print(f"Warning: {json_path} not found — generating empty report")
        return None
    try:
        return json.loads(json_path.read_text(encoding="utf-8"))
    except Exception as e:
        print(f"Warning: could not parse results JSON: {e}")
        return None


def extract_tests(data):
    if not data:
        return [], {}
    tests = []
    summary = data.get("summary", {})
    for test in data.get("tests", []):
        node = test.get("nodeid", "")
        parts = node.split("::")
        module = parts[0].replace("tests/test_", "").replace(".py", "").replace("_", " ").title() if parts else "Unknown"
        name = parts[-1] if parts else node
        status = test.get("outcome", "unknown").upper()
        duration = test.get("duration", 0)
        longrepr = ""
        if status == "FAILED":
            call = test.get("call", {})
            longrepr = str(call.get("longrepr", ""))[:500] if call else ""
        tests.append({
            "id": name,
            "module": module,
            "name": name.replace("_", " "),
            "priority": "High" if "auth" in name.lower() or "login" in name.lower() else "Medium",
            "status": status,
            "duration": f"{duration:.2f}s",
            "longrepr": longrepr,
        })
    return tests, summary


def generate_excel(tests, summary, results_dir, build_number, commit, branch):
    if not HAS_EXCEL:
        print("openpyxl not available — skipping Excel report")
        return
    excel_dir = Path(results_dir) / "Excel"
    excel_dir.mkdir(parents=True, exist_ok=True)

    wb = openpyxl.Workbook()

    # ── Sheet 1: All Executed ─────────────────────────────────────
    ws = wb.active
    ws.title = "Executed Tests"
    headers = ["Test ID", "Module", "Test Name", "Priority", "Status", "Execution Time"]
    hdr_fill = PatternFill("solid", fgColor="00675F")
    hdr_font = Font(bold=True, color="FFFFFF")
    for col, h in enumerate(headers, 1):
        cell = ws.cell(row=1, column=col, value=h)
        cell.fill = hdr_fill
        cell.font = hdr_font
        cell.alignment = Alignment(horizontal="center")
    for row, t in enumerate(tests, 2):
        ws.cell(row=row, column=1, value=t["id"])
        ws.cell(row=row, column=2, value=t["module"])
        ws.cell(row=row, column=3, value=t["name"])
        ws.cell(row=row, column=4, value=t["priority"])
        status_cell = ws.cell(row=row, column=5, value=t["status"])
        if t["status"] == "PASSED":
            status_cell.fill = PatternFill("solid", fgColor="DDF3ED")
            status_cell.font = Font(color="00675F", bold=True)
        elif t["status"] == "FAILED":
            status_cell.fill = PatternFill("solid", fgColor="FDECEA")
            status_cell.font = Font(color="E53935", bold=True)
        ws.cell(row=row, column=6, value=t["duration"])
    for col in range(1, len(headers) + 1):
        ws.column_dimensions[get_column_letter(col)].width = 25

    # ── Sheet 2: Passed ──────────────────────────────────────────
    ws2 = wb.create_sheet("Passed Tests")
    ws2.append(headers)
    for t in tests:
        if t["status"] == "PASSED":
            ws2.append([t["id"], t["module"], t["name"], t["priority"], t["status"], t["duration"]])

    # ── Sheet 3: Failed ──────────────────────────────────────────
    ws3 = wb.create_sheet("Failed Tests")
    ws3.append(headers + ["Failure Reason"])
    for t in tests:
        if t["status"] == "FAILED":
            ws3.append([t["id"], t["module"], t["name"], t["priority"],
                        t["status"], t["duration"], t["longrepr"]])

    # ── Sheet 4: Skipped ─────────────────────────────────────────
    ws4 = wb.create_sheet("Skipped Tests")
    ws4.append(headers)
    for t in tests:
        if t["status"] in ("SKIPPED", "XFAIL"):
            ws4.append([t["id"], t["module"], t["name"], t["priority"], t["status"], t["duration"]])

    # ── Sheet 5: Execution Metrics ───────────────────────────────
    ws5 = wb.create_sheet("Execution Metrics")
    total = len(tests)
    passed = sum(1 for t in tests if t["status"] == "PASSED")
    failed = sum(1 for t in tests if t["status"] == "FAILED")
    skipped = total - passed - failed
    pass_rate = f"{passed / total * 100:.1f}%" if total else "N/A"
    for label, value in [
        ("Build Number", build_number),
        ("Branch", branch),
        ("Commit", commit[:12]),
        ("Execution Date", datetime.utcnow().strftime("%Y-%m-%d %H:%M UTC")),
        ("Total Tests", total),
        ("Passed", passed),
        ("Failed", failed),
        ("Skipped", skipped),
        ("Pass Rate", pass_rate),
    ]:
        ws5.append([label, value])

    # ── Sheet 6: Defect Summary ──────────────────────────────────
    ws6 = wb.create_sheet("Defect Summary")
    ws6.append(["Test ID", "Test Name", "Module", "Failure Reason"])
    for t in tests:
        if t["status"] == "FAILED":
            ws6.append([t["id"], t["name"], t["module"], t["longrepr"][:200]])

    # ── Sheet 7: Pass Rate Summary ───────────────────────────────
    ws7 = wb.create_sheet("Pass Rate Summary")
    modules = {}
    for t in tests:
        m = t["module"]
        modules.setdefault(m, {"passed": 0, "failed": 0, "total": 0})
        modules[m]["total"] += 1
        if t["status"] == "PASSED":
            modules[m]["passed"] += 1
        elif t["status"] == "FAILED":
            modules[m]["failed"] += 1
    ws7.append(["Module", "Total", "Passed", "Failed", "Pass Rate"])
    for m, stats in modules.items():
        rate = f"{stats['passed'] / stats['total'] * 100:.1f}%" if stats["total"] else "N/A"
        ws7.append([m, stats["total"], stats["passed"], stats["failed"], rate])

    out = excel_dir / "Automation_Test_Report.xlsx"
    wb.save(out)
    print(f"Excel report saved: {out}")

    # Save individual workbooks for passed/failed
    for name, sheet_title in [("Passed_Test_Cases.xlsx", "Passed Tests"),
                                ("Failed_Test_Cases.xlsx", "Failed Tests"),
                                ("Execution_Summary.xlsx", "Execution Metrics")]:
        wb2 = openpyxl.Workbook()
        ws_copy = wb2.active
        ws_copy.title = sheet_title
        src = wb[sheet_title]
        for row in src.iter_rows(values_only=True):
            ws_copy.append(list(row))
        wb2.save(excel_dir / name)
    print("Individual Excel files saved.")


HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>AnemoScan E2E Report — Build #{{ build }}</title>
<style>
  *{box-sizing:border-box}
  body{font-family:'Segoe UI',system-ui,sans-serif;background:#f0f4f3;margin:0;padding:0;color:#102F35}
  .header{background:linear-gradient(135deg,#102F35,#00675F);color:#fff;padding:32px 40px}
  .header h1{margin:0 0 4px;font-size:28px;font-weight:800}
  .header p{margin:0;opacity:.8;font-size:14px}
  .body{padding:32px 40px}
  .metrics{display:grid;grid-template-columns:repeat(auto-fit,minmax(160px,1fr));gap:16px;margin-bottom:32px}
  .card{background:#fff;border-radius:16px;padding:20px;border:1px solid #DCE9E6;text-align:center}
  .card .num{font-size:36px;font-weight:800}
  .card .lbl{font-size:12px;color:#50676A;text-transform:uppercase;letter-spacing:.5px;margin-top:4px}
  .pass{color:#00675F}.fail{color:#E53935}.skip{color:#F9A825}.total{color:#102F35}
  .progress{background:#DCE9E6;border-radius:8px;height:12px;overflow:hidden;margin:16px 0}
  .progress-bar{height:100%;background:#00675F;border-radius:8px;transition:width .5s}
  table{width:100%;border-collapse:collapse;background:#fff;border-radius:16px;overflow:hidden;margin-top:16px}
  th{background:#102F35;color:#fff;padding:12px 16px;text-align:left;font-size:13px}
  td{padding:10px 16px;border-bottom:1px solid #f0f4f3;font-size:13px}
  tr:last-child td{border-bottom:none}
  tr:hover td{background:#f8fbfa}
  .badge{display:inline-block;padding:3px 10px;border-radius:20px;font-size:11px;font-weight:700}
  .badge-pass{background:#DDF3ED;color:#00675F}
  .badge-fail{background:#FDECEA;color:#E53935}
  .badge-skip{background:#FFF8E1;color:#F9A825}
  .section-title{font-size:18px;font-weight:700;margin:32px 0 12px}
  .info-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:12px;margin-bottom:24px}
  .info-item{background:#fff;border-radius:12px;padding:14px;border:1px solid #DCE9E6}
  .info-item .key{font-size:11px;color:#50676A;text-transform:uppercase;margin-bottom:4px}
  .info-item .val{font-size:14px;font-weight:600}
  .failure-box{background:#FDECEA;border-radius:8px;padding:12px;margin-top:4px;font-size:12px;color:#B71C1C;font-family:monospace;white-space:pre-wrap;max-height:120px;overflow-y:auto}
  footer{text-align:center;color:#50676A;font-size:12px;padding:24px;border-top:1px solid #DCE9E6;margin-top:32px}
</style>
</head>
<body>
<div class="header">
  <h1>🩸 AnemoScan — E2E Automation Report</h1>
  <p>Build #{{ build }} &nbsp;·&nbsp; {{ date }} &nbsp;·&nbsp; Branch: {{ branch }} &nbsp;·&nbsp; Commit: {{ commit }}</p>
</div>
<div class="body">
  <div class="metrics">
    <div class="card"><div class="num total">{{ total }}</div><div class="lbl">Total Tests</div></div>
    <div class="card"><div class="num pass">{{ passed }}</div><div class="lbl">Passed</div></div>
    <div class="card"><div class="num fail">{{ failed }}</div><div class="lbl">Failed</div></div>
    <div class="card"><div class="num skip">{{ skipped }}</div><div class="lbl">Skipped</div></div>
    <div class="card"><div class="num pass">{{ pass_pct }}%</div><div class="lbl">Pass Rate</div></div>
    <div class="card"><div class="num total">{{ duration }}s</div><div class="lbl">Duration</div></div>
  </div>
  <div class="progress"><div class="progress-bar" style="width:{{ pass_pct }}%"></div></div>

  <div class="section-title">Build Information</div>
  <div class="info-grid">
    <div class="info-item"><div class="key">Device</div><div class="val">Android Emulator API {{ api_level }}</div></div>
    <div class="info-item"><div class="key">Android Version</div><div class="val">Android 11 (API {{ api_level }})</div></div>
    <div class="info-item"><div class="key">App</div><div class="val">AnemoScan (Debug)</div></div>
    <div class="info-item"><div class="key">Framework</div><div class="val">Appium + pytest</div></div>
    <div class="info-item"><div class="key">Execution Date</div><div class="val">{{ date }}</div></div>
    <div class="info-item"><div class="key">Build Number</div><div class="val">#{{ build }}</div></div>
  </div>

  <div class="section-title">Test Results ({{ total }} Tests)</div>
  <table>
    <tr>
      <th>#</th><th>Test ID</th><th>Module</th><th>Test Name</th>
      <th>Priority</th><th>Status</th><th>Duration</th>
    </tr>
    {% for t in tests %}
    <tr>
      <td>{{ loop.index }}</td>
      <td style="font-family:monospace;font-size:11px">{{ t.id }}</td>
      <td>{{ t.module }}</td>
      <td>{{ t.name }}</td>
      <td>{{ t.priority }}</td>
      <td>
        {% if t.status == "PASSED" %}<span class="badge badge-pass">✓ PASSED</span>
        {% elif t.status == "FAILED" %}<span class="badge badge-fail">✗ FAILED</span>
        {% else %}<span class="badge badge-skip">⊘ {{ t.status }}</span>{% endif %}
      </td>
      <td>{{ t.duration }}</td>
    </tr>
    {% if t.status == "FAILED" and t.longrepr %}
    <tr><td colspan="7"><div class="failure-box">{{ t.longrepr }}</div></td></tr>
    {% endif %}
    {% endfor %}
  </table>
</div>
<footer>Generated by AnemoScan CI/CD Pipeline · Build #{{ build }} · {{ date }}</footer>
</body>
</html>"""


def generate_html(tests, summary_data, results_dir, build_number, commit, branch):
    html_dir = Path(results_dir) / "HTML"
    html_dir.mkdir(parents=True, exist_ok=True)
    total = len(tests)
    passed = sum(1 for t in tests if t["status"] == "PASSED")
    failed = sum(1 for t in tests if t["status"] == "FAILED")
    skipped = total - passed - failed
    pass_pct = round(passed / total * 100, 1) if total else 0
    total_dur = summary_data.get("duration", 0) if summary_data else 0

    if HAS_JINJA:
        tpl = Template(HTML_TEMPLATE)
        html = tpl.render(
            build=build_number, date=datetime.utcnow().strftime("%Y-%m-%d %H:%M UTC"),
            branch=branch, commit=commit[:12],
            total=total, passed=passed, failed=failed, skipped=skipped,
            pass_pct=pass_pct, duration=f"{total_dur:.0f}", api_level=30,
            tests=tests,
        )
    else:
        html = f"<html><body><h1>Build #{build_number}</h1><p>Total: {total} Passed: {passed} Failed: {failed}</p></body></html>"

    out = html_dir / "execution-report.html"
    out.write_text(html, encoding="utf-8")
    print(f"HTML report saved: {out}")

    # dashboard.html — same content with dashboard class
    dash = html_dir / "dashboard.html"
    dash.write_text(html.replace("E2E Automation Report", "Dashboard"), encoding="utf-8")
    print(f"Dashboard HTML saved: {dash}")


def main():
    args = parse_args()
    rd = args.results_dir
    Path(rd).mkdir(parents=True, exist_ok=True)

    data = load_results(rd)
    tests, summary_data = extract_tests(data)

    if not tests:
        print("No test data found — generating placeholder reports.")
        tests = [{"id": "TC_PLACEHOLDER", "module": "Unknown", "name": "No data",
                  "priority": "N/A", "status": "SKIPPED", "duration": "0s", "longrepr": ""}]
        summary_data = {}

    generate_excel(tests, summary_data, rd, args.build_number, args.commit, args.branch)
    generate_html(tests, summary_data, rd, args.build_number, args.commit, args.branch)

    # Write JSON summary
    json_dir = Path(rd) / "JSON"
    json_dir.mkdir(parents=True, exist_ok=True)
    total = len(tests)
    passed = sum(1 for t in tests if t["status"] == "PASSED")
    failed = sum(1 for t in tests if t["status"] == "FAILED")
    summary = {
        "build": args.build_number, "branch": args.branch,
        "commit": args.commit[:12], "date": datetime.utcnow().isoformat(),
        "total": total, "passed": passed, "failed": failed,
        "skipped": total - passed - failed,
        "pass_rate": round(passed / total * 100, 1) if total else 0,
    }
    (json_dir / "execution-results.json").write_text(json.dumps(summary, indent=2))
    print(f"JSON summary saved.")
    print(f"\n✅ Reports generated — Total: {total} | Passed: {passed} | Failed: {failed}")


if __name__ == "__main__":
    main()
