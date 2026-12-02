# Submission checklist — HW06

**Sinh viên:** 23120372 — Phan Trung Tín  
**Cập nhật:** 2026-12-02  
**Self-assessed grade:** 88 → `23120372_HW06_AI_API_088.zip`

## Đã hoàn thành

| Hạng mục | Trạng thái | Bằng chứng |
|---|---|---|
| 3 API khác Pool (A/B/C) | ✅ | `reports/api-selection.md` |
| ≥35 case/API (105 tổng) | ✅ | `agent-skill/out/*/testcases.csv` |
| Audit VALID/INVALID/INCOMPLETE | ✅ | `testcases/HW06_TestCases.xlsx` sheet TestCases |
| ≥5 extension/API (15 tổng) | ✅ | `testcases/extensions.md`, sheet Extensions |
| Postman collection + environment | ✅ | `postman/EShop_HW06.postman_collection.json` |
| Data-driven run | ✅ | `newman/newman-data-driven-login.json` |
| Newman gate all-pass | ✅ | `newman/newman-gate.html` |
| Newman full (known bugs) | ✅ | `newman/newman-full.html` |
| `X-Student-Id` mọi request | ✅ | `evidence/requests-with-headers.md` (33/33) |
| Hostname localhost/127.0.0.1 | ✅ | cùng file, 33/33 |
| Bug report 10 bug | ✅ | `reports/Bug_Report.md` |
| Issue draft 10 bug | ✅ | `reports/github-issues.md` |
| CI green run | ✅ | run `46849132731`, `evidence/screenshots/ci-green.jpg` |
| CI red run | ✅ | run `46849139078`, `evidence/screenshots/ci-red.jpg` |
| Agent Skill OpenCode/Claude | ✅ | `agent-skill/SKILL.md`, `generator.py` |
| AI audit + raw logs | ✅ | `ai-audit/` |
| AI critique 200–300 từ | ✅ | `reports/ai-critique.md` (252 từ) |
| Report Markdown + PDF | ✅ | `reports/HW06_Report.md`, `.pdf` |
| Excel test cases | ✅ | `testcases/HW06_TestCases.xlsx` |
| README self-assessment | ✅ | `README.md` mục 7 |
| Git commit log | ✅ | `reports/git-log.txt` |
| Zip đúng tên | ✅ | `dist/23120372_HW06_AI_API_088.zip` |

## Còn lại (sinh viên tự làm)

| Hạng mục | Ghi chú |
|---|---|
| Tạo 10 GitHub Issue thật | ✅ Issues #1–#10 trên repo GitHub; đã điền link vào sheet Bugs |
| Sơ đồ Agent Skill tự vẽ | ✅ `agent-skill/diagrams/agent-skill.png` + `agent-skill-attestation.md` |
| Screenshot Postman UI | ✅ `evidence/screenshots/postman-ui.png` (hiển thị header `X-Student-Id`) |
| Screenshot terminal gate/full | ✅ `evidence/screenshots/terminal-gate.png` + Newman HTML (`newman-gate.jpg`, `newman-full.jpg`) |
| Hoàn thiện 18 case INCOMPLETE | Đã chốt resolved oracle trong `Notes` + `reports/incomplete-resolution.md` (giữ nguyên nhãn audit gốc `INCOMPLETE`) |
| Script concurrency EXT-A05 | ✅ `scripts/probe_ext_a05.py` + `evidence/ext-a05-concurrency.md` |

## Lưu ý khi nộp

- Zip đã loại `eshop-sut/`, `node_modules/`, `.git/`, DB, log.
- Đổi tên zip nếu self-assessment thay đổi:
  `python scripts/package_submission.py --grade <3 số>`.
- PDF tạo lại sau khi sửa report:
  `python scripts/build_pdf.py`.
- Excel tạo lại sau khi sửa CSV:
  `python scripts/audit_cases.py && python scripts/build_excel.py`.
