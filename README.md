# HW06 — API Testing (EShop)

**Sinh viên:** 23120372 — Phan Trung Tín  
**Lớp:** Kiểm thử phần mềm — CQ2023/31  
**SUT:** [ttbhanh/eshop-sut](https://github.com/ttbhanh/eshop-sut) — commit `85af3ba875c88283615e22cb108f13e2fccaf0e9`  
**Base URL:** `http://localhost:3000` (local)  
**Repo:** https://github.com/tinphan247/-KTPM-2026-HW06-API-Testing.git

> Trạng thái: **đã push, CI xanh/đỏ, có screenshot, PDF**. Còn lại: GitHub Issues thật, sơ đồ Agent Skill tự vẽ, screenshot Postman UI.

---

## 1. Phạm vi

Bài cá nhân, chọn 03 API — mỗi Pool A, B, C một API:

| Pool | API | FR | Trọng tâm |
|---|---|---|---|
| A | `POST /api/login` | FR-02 | Authentication, lockout, JWT, SEC-01/02/05 |
| B | `POST /api/checkout` | FR-08 | Auth, server-side total, cart, order creation, SEC-02/05 |
| C | `PUT /api/admin/orders/:id/status` | FR-18, FR-10 | State machine, role admin, SEC-03 |

Chi tiết kế hoạch: [`SPEC.md`](SPEC.md).

---

## 2. Cấu trúc repo

```text
.
├── SPEC.md
├── README.md
├── .github/workflows/api-tests.yml
├── postman/
│   ├── EShop_HW06.postman_collection.json
│   ├── environments/          # local, ci, mock
│   └── data/                  # CSV data-driven (mở rộng)
├── testcases/
│   ├── HW06_TestCases.xlsx    # 105 case + audit + execution + bugs
│   └── extensions.md          # 15 student extensions
├── reports/
│   ├── HW06_Report.md         # báo cáo chính
│   ├── Bug_Report.md          # 10 bug
│   ├── ai-critique.md         # 252 words
│   ├── execution-report.md
│   ├── ci-report.md
│   ├── newman-failures.md
│   ├── github-issues.md
│   └── api-selection.md
├── newman/                    # HTML + JSON reports
├── agent-skill/               # OpenCode/Claude skill + generator
├── scripts/                   # init DB, build collection/Excel, audit, evidence
├── evidence/                  # header audit, failures JSON, screenshots
└── ai-audit/                  # AI_AUDIT.md + raw logs
```

---

## 3. Cách chạy local

### 3.1 Chuẩn bị SUT

```powershell
git clone https://github.com/ttbhanh/eshop-sut.git eshop-sut
git -C eshop-sut checkout 85af3ba875c88283615e22cb108f13e2fccaf0e9
npm install --prefix eshop-sut/backend
node scripts/init-db.js
node eshop-sut/backend/server.js
```

Server chạy tại `http://localhost:3000`.

### 3.2 Chạy Postman/Newman

```powershell
npm install -g newman newman-reporter-htmlextra
$env:STUDENT_ID="23120372"
```

Gate (phải xanh):

```powershell
newman run postman/EShop_HW06.postman_collection.json `
  --folder "00_Gate" `
  -e postman/environments/local.postman_environment.json `
  --env-var baseUrl=http://localhost:3000 `
  --env-var studentId="$env:STUDENT_ID" `
  --reporters cli,json,htmlextra `
  --reporter-json-export newman/newman-gate.json `
  --reporter-htmlextra-export newman/newman-gate.html
```

Full suite (đỏ có chủ đích — lộ bug):

```powershell
newman run postman/EShop_HW06.postman_collection.json `
  -e postman/environments/local.postman_environment.json `
  --env-var baseUrl=http://localhost:3000 `
  --env-var studentId="$env:STUDENT_ID" `
  --reporters cli,json,htmlextra `
  --reporter-json-export newman/newman-full.json `
  --reporter-htmlextra-export newman/newman-full.html
```

Trích bằng chứng:

```powershell
python scripts/extract_newman_failures.py
python scripts/build_header_evidence.py
```

> Mọi request đều có header `X-Student-Id: 23120372` nhờ collection-level pre-request script;
> `scripts/build_header_evidence.py` xác nhận **33/33 request**, host chỉ `localhost`.

---

## 4. Kết quả

| Chỉ số | Giá trị |
|---|---:|
| Số API | 3 |
| Test case AI-generated | 105 (35/API) |
| Audit VALID / INVALID / INCOMPLETE | 80 / 7 / 18 |
| Student extensions | 15 (5/API) |
| Request đã execute | 33 |
| Assertion | 51 |
| Passed | 40 |
| Failed | 11 assertion (10 request) |
| Bugs confirmed | 10 |
| Gate | 6 request / 14 assertion — **PASS** |

Báo cáo chính: [`reports/HW06_Report.md`](reports/HW06_Report.md).

---

## 5. Postman features đã dùng

- [x] Workspace / collection / folder
- [x] Environment + collection variables
- [x] Pre-request script (`X-Student-Id`)
- [x] Tests (status, schema, business, security, state)
- [x] Data-driven run (`postman/data-driven/login_data_driven.postman_collection.json`)
- [x] Collection Runner / Newman CLI
- [x] Newman + htmlextra HTML report
- [ ] Mock server
- [ ] Monitor
- [ ] Examples / documentation

---

## 6. CI/CD

Workflow: [`.github/workflows/api-tests.yml`](.github/workflows/api-tests.yml)

- `00_Gate`: contract/smoke cho cả 3 API, kỳ vọng **all pass**.
- Full suite: bám spec, chứa known bugs; mặc định `continue-on-error`.
- `workflow_dispatch` với `mode=full-strict`: **red run có chủ đích**.
- SUT được pin đúng commit; artifact gồm Newman report + header audit.
- Green run: [Actions run 46848898532](https://github.com/tinphan247/-KTPM-2026-HW06-API-Testing/actions/runs/46848898532) — `success`.
- Red run: workflow `ci-red-demo.yml` trên branch `ci-red-demo`.
- Chi tiết + screenshot: [`reports/ci-report.md`](reports/ci-report.md).

---

## 7. Self-assessment

| No. | Criteria | Grade | Self-Assessed |
|---|---|---:|---:|
| 1 | API 1 — full pipeline | 30 | 27 |
| 2 | API 2 — full pipeline | 30 | 27 |
| 3 | API 3 — full pipeline | 30 | 27 |
| 4 | Agent Skill | 10 | 7 |
| **Total** | | **100** | **88** |

**Lý do trừ điểm (tự đánh giá bảo thủ tại mốc 88, dù các mục bổ sung sau đó đã hoàn thiện):**

- Chưa triển khai các tính năng Postman nâng cao tùy chọn (Mock server, Monitor, Examples).
- 18 case AI giữ nguyên nhãn audit gốc `INCOMPLETE` (đã chốt resolved oracle trong `Notes` và `reports/incomplete-resolution.md`).
- Đã hoàn thiện bổ sung sau mốc tự đánh giá ban đầu: 10 GitHub Issue (`#1`–`#10`), sơ đồ tự vẽ `agent-skill.png` + attestation, script concurrency `EXT-A05`, và screenshot `postman-ui.png`, `terminal-gate.png`.

---

## 8. Tài liệu tham khảo

- ISTQB Foundation Level Syllabus.
- EShop `README.md`, `api_specification.md`, `setup_guide.md`.
- Postman/Newman documentation.
- GitHub Actions documentation.
