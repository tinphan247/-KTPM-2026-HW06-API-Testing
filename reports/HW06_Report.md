# HW06 — API Testing Report

**Môn:** Kiểm thử phần mềm  
**Sinh viên:** 23120372 — Phan Trung Tín  
**Lớp:** CQ2023/31  
**Ngày:** 2026-12-02  
**SUT:** EShop — `http://localhost:3000` — commit `85af3ba875c88283615e22cb108f13e2fccaf0e9`  
**Repo:** `https://github.com/tinphan247/-KTPM-2026-HW06-API-Testing`

---

## 1. Tóm tắt

Bài làm kiểm thử 03 API của EShop, mỗi Pool một API:

| Pool | API | FR | Số case AI | Extension | Bug |
|---|---|---|---:|---:|---:|
| A | `POST /api/login` | FR-02 | 35 | 5 | 2 |
| B | `POST /api/checkout` | FR-08 | 35 | 5 | 4 |
| C | `PUT /api/admin/orders/:id/status` | FR-18, FR-10 | 35 | 5 | 4 |

Kết quả: 105 test case AI-generated đã audit (80 VALID / 7 INVALID / 18 INCOMPLETE),
15 extension, 33 request chạy bằng Newman, **10 bug được xác minh**.

---

## 2. Chọn API và lý do

Chi tiết: `reports/api-selection.md`.

- **Pool A — `POST /api/login`:** cửa ngõ xác thực; tập trung lockout (FR-02),
  JWT, SQLi/XSS, rò rỉ dữ liệu (SEC-01/02/05).
- **Pool B — `POST /api/checkout`:** nghiệp vụ tiền tệ; kiểm tra server-side total,
  giỏ rỗng, tổng âm, cart clearing (FR-08), auth (SEC-02).
- **Pool C — `PUT /api/admin/orders/:id/status`:** state machine 5 trạng thái
  (FR-10) + phân quyền admin (SEC-03), dễ phát hiện transition sai và thiếu role check.

Ba API không trùng Pool, không trùng bộ ba với bạn cùng lớp (sinh viên xác nhận).

---

## 3. Cách tiếp cận kiểm thử

### 3.1 Domain partitioning & boundary

Với mỗi tham số: valid/invalid class, giá trị biên (rỗng, null, thiếu, min−1,
min, min+1, max−1, max, max+1), kiểu dữ liệu sai (string/number/boolean/array/object).

### 3.2 State transition (FR-10)

Mô hình 5 trạng thái: `pending → confirmed → shipping → delivered`, nhánh
`pending/confirmed → canceled`. Sinh 15 transition có ý nghĩa, kỳ vọng 200/400
theo bảng FR-10. `delivered` và `canceled` là final state.

### 3.3 Security (SEC-01…07)

| Mã | Nội dung | Case tiêu biểu |
|---|---|---|
| SEC-01 | Không lộ dữ liệu nhạy cảm | Login không trả `password`/`reset_token` |
| SEC-02 | Auth bắt buộc | Checkout/order/admin thiếu token |
| SEC-03 | Phân quyền admin | User token gọi API admin |
| SEC-04 | XSS | Payload trong email/address |
| SEC-05 | SQLi | `' OR 1=1 --` trong email/password |
| SEC-06 | Mass assignment | `role`, `status`, `user_id` |
| SEC-07 | OTP/reset token | Token một lần, có hạn |

### 3.4 Schema validation

Kiểm tra kiểu field, field bắt buộc, enum trạng thái, và danh sách field bị cấm
(`password`, `reset_token`).

### 3.5 Audit AI-generated

Mỗi case được dán nhãn:

- **VALID (80):** kỳ vọng bám spec/README, không trùng, chạy được.
- **INVALID (7):** sai kỳ vọng hoặc trùng; ví dụ `pending → shipping` expected 200.
- **INCOMPLETE (18):** oracle mơ hồ ("200 or 400"), thiếu assert, hoặc giả định
  ngoài spec (decimal amount, max length).

---

## 4. Postman / Newman

### 4.1 Cấu trúc collection

```text
EShop_HW06
├── 00_Gate                    # 6 request smoke/contract (phải pass)
├── 10_Login                   # L00–L05
├── 20_Checkout                # C00–C06
├── 30_Admin_Order_Status      # A00–A02
├── 40_Security_Chains         # S00–S04
└── 50_Known_Bugs              # K01
```

### 4.2 Tính năng đã dùng

- Collection/folder, environment (`local`, `ci`, `mock`), collection variables.
- Pre-request script toàn collection gắn `X-Student-Id` từ environment.
- Test script: status, schema, business rule, security, state.
- Newman CLI + `newman-reporter-htmlextra`.
- Data-driven run: `postman/data-driven/login_data_driven.postman_collection.json`
  + `postman/data/login_cases.csv` (4 iteration, 7 assertion, 0 fail).

### 4.3 Bằng chứng header

`scripts/build_header_evidence.py`:

```text
Executed requests: 33
Requests with X-Student-Id: 33
Requests missing X-Student-Id: 0
Requests not targeting localhost/127.0.0.1: 0
```

Chi tiết từng request: `evidence/requests-with-headers.md`.

---

## 5. Kết quả thực thi

| Lần chạy | Request | Assertion | Failed | Kết luận |
|---|---:|---:|---:|---|
| Gate | 6 | 14 | 0 | PASS |
| Full | 33 | 51 | 11 | FAIL có chủ đích |

11 assertion fail thuộc 10 request, tương ứng 10 bug. Chi tiết:
`reports/execution-report.md`, `reports/newman-failures.md`,
`newman/newman-full.html`.

---

## 6. Bug đã xác minh

| ID | Bug | API | FR/SEC | Severity |
|---|---|---|---|---|
| BUG-01 | Login trả `password` + `reset_token` | POST /api/login | SEC-01 | Critical |
| BUG-02 | Checkout nhận `total_amount` âm | POST /api/checkout | FR-08 | High |
| BUG-03 | Checkout nhận giỏ rỗng | POST /api/checkout | FR-08 | High |
| BUG-04 | Server tin `total_amount` client | POST /api/checkout | FR-08 | Critical |
| BUG-05 | Giỏ không xóa sau checkout | POST /api/checkout | FR-08 | Medium |
| BUG-06 | API admin thiếu role check | PUT /api/admin/orders/:id/status | SEC-03 | Critical |
| BUG-07 | `canceled → delivered` được chấp nhận | PUT /api/admin/orders/:id/status | FR-10 | High |
| BUG-08 | Leo thang role qua `PUT /api/users/me` | PUT /api/users/me | SEC-06/03 | Critical |
| BUG-09 | IDOR `GET /api/orders/:id` | GET /api/orders/:id | SEC-02 | High |
| BUG-10 | Lockout sai ngưỡng/bộ đếm/thời lượng | POST /api/login | FR-02 | High |

Chi tiết steps/expected/actual/evidence: `reports/Bug_Report.md`.  
Issue draft: `reports/github-issues.md`.

---

## 7. CI/CD

Workflow `.github/workflows/api-tests.yml`:

1. Clone SUT đúng commit pin.
2. `npm ci`, init DB, start server, `wait-on`.
3. Gate suite — bắt buộc pass (green run).
4. Full suite — mặc định non-blocking.
5. `workflow_dispatch mode=full-strict` — red run có chủ đích.
6. Verify `X-Student-Id`, upload artifact.

Green run thực tế:
https://github.com/tinphan247/-KTPM-2026-HW06-API-Testing/actions/runs/46848898532
(`success`, commit `e8f5e7d`).

Red run: https://github.com/tinphan247/-KTPM-2026-HW06-API-Testing/actions/runs/46849139078
(`failure`, branch `ci-red-demo`, workflow `ci-red-demo.yml`, commit `8ab99af`).

Screenshot: `evidence/screenshots/ci-green.jpg`, `ci-red.jpg`,
`newman-gate.jpg`, `newman-full.jpg`. Chi tiết: `reports/ci-report.md`.

---

## 8. Agent Skill

**Tên:** `eshop-api-test-generator` (OpenCode/Claude skill).  
**Vị trí:** `agent-skill/SKILL.md`, `agent-skill/generator.py`,
`agent-skill/models/eshop.json`, `agent-skill/pseudocode.md`.

Skill nhận API + spec/README, sinh test case theo partition/state/security/schema,
xuất CSV + Markdown + Postman, và **luôn để trạng thái PENDING** cho con người audit.
Generator không gọi LLM runtime, không bịa kết quả execution.

```bash
python agent-skill/generator.py --list-apis
python agent-skill/generator.py --api "POST /api/login" --out agent-skill/out/login
python agent-skill/scripts/validate_output.py --csv agent-skill/out/login/testcases.csv
```

**Sơ đồ:** sinh viên tự vẽ tay theo `agent-skill/diagrams/README.md`
(không dùng sơ đồ AI tạo).

---

## 9. AI Audit & Critique

- Nhật ký: `ai-audit/AI_AUDIT.md` + raw logs `ai-audit/raw/`.
- Critique 252 từ: `reports/ai-critique.md`.

Tóm tắt: AI mạnh ở enumeration và boilerplate; yếu ở oracle và giả định.
Ví dụ AI đoán lockout sau 2 lần sai, thực tế bộ đếm +2 và 403 hiện ở lần thứ 3;
AI cũng tạo nhiều case "200 or 400" phải đánh INCOMPLETE. Mọi bug đều được
tái hiện trước khi báo cáo.

---

## 10. Hạn chế

- 18 case AI còn INCOMPLETE, cần chốt oracle với giảng viên/spec.
- Mock server, Monitor, Examples chưa dùng.
- Bug GitHub issue mới ở dạng draft; screenshot/CI link chờ push.
- Chưa có PDF cho đến khi export.

---

## 11. Bài học

- Phải đọc source để xác minh giả thuyết; status code đơn lẻ không đủ.
- Tách gate (hạ tầng) khỏi full suite (đặc tả) để CI có tín hiệu.
- Test stateful cần fixture và reset DB, nếu không sẽ false failure.
- Header `X-Student-Id` nên gắn ở collection level để không sót request.

---

## 12. Phụ lục

| Tài liệu | Đường dẫn |
|---|---|
| Kế hoạch | `SPEC.md` |
| Test case | `testcases/HW06_TestCases.xlsx` |
| Extension | `testcases/extensions.md` |
| Bug report | `reports/Bug_Report.md` |
| Execution | `reports/execution-report.md` |
| Newman failures | `reports/newman-failures.md` |
| CI/CD | `reports/ci-report.md` |
| AI audit | `ai-audit/AI_AUDIT.md` |
| AI critique | `reports/ai-critique.md` |
| Header evidence | `evidence/requests-with-headers.md` |
| HTML reports | `newman/newman-gate.html`, `newman/newman-full.html` |
