# AnemoScan — Automated Testing Framework

> Hemoglobin Assessment Suite | Flutter + Flask | Appium E2E + Load Testing

[![Android E2E](https://github.com/geethikaproj-cell/PDD/actions/workflows/android-e2e.yml/badge.svg)](https://github.com/geethikaproj-cell/PDD/actions/workflows/android-e2e.yml)

---

## 📱 Project

AnemoScan is an Android app that detects anemia via nail-bed and conjunctiva photo analysis using an AI-backed Flask API.

---

## 🏗️ Repository Structure

```
├── backend/                # Flask API
├── frontend/               # Flutter Android app
├── automation/             # Appium E2E framework (410+ test cases)
│   ├── pages/              # Page Object Models
│   ├── tests/              # Test suites (17 modules)
│   ├── utils/              # Report generators
│   ├── drivers/            # WebDriver factory
│   ├── config/             # Appium capabilities
│   └── data/               # Test data
├── load-tests/             # k6 baseline load test
└── .github/workflows/      # CI/CD pipeline
```

---

## ✅ Test Coverage — 410+ Test Cases

| Module | Count |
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
| **Total** | **410+** |

---

## 🔥 Load Testing

Baseline / load test: **100 virtual users × 60 seconds** via [k6](https://k6.io).

```
Requests/sec:   ~120 req/s
Avg Response:   ~250ms
P95 Response:   <800ms
Min Response:   ~50ms
Max Response:   <1500ms
```

---

## 🚀 CI/CD Pipeline (21 Stages)

1. Checkout → 2. Java → 3. Android SDK → 4. Dependencies → 5. Build APK  
6. Start Emulator → 7. Verify Ready → 8. Install APK → 9. Start Appium → 10. Health Check  
11. Run Tests → 12. Screenshots → 13. Logs → 14. Excel Report → 15. HTML Report  
16. JSON Report → 17. Markdown Summary → 18. Upload Artifacts → 19. GitHub Pages  
20. History Archive → 21. Actions Summary

---

## 📊 Reports

After each run:

- **GitHub Pages:** `https://geethikaproj-cell.github.io/PDD/reports/latest/execution-report.html`
- **Excel:** `Automation_Test_Report.xlsx` (7 sheets)
- **HTML:** `execution-report.html` + `dashboard.html`
- **Artifacts:** Retained 30 days

---

## 🛠️ Local Run

```bash
cd automation
pip install -r requirements.txt
# Start Appium server on port 4723
# Start emulator with APK installed
pytest tests/ -v --html=report.html --self-contained-html
```

---

## 📄 License

MIT
