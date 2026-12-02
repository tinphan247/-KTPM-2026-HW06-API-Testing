# SPEC — HW06 API Testing (EShop)

> **Tài liệu:** Đặc tả thực hiện bài tập HW06 – API Testing  
> **Phiên bản:** 1.0 — 2026-12-02  
> **Trạng thái:** Draft để thực thi  
> **Sinh viên:** `23120372` — Phan Trung Tín  
> **Lớp:** Kiểm thử phần mềm — CQ2023/31  
> **Repo bài làm:** https://github.com/tinphan247/-KTPM-2026-HW06-API-Testing.git  
> **SUT:** EShop — commit `85af3ba875c88283615e22cb108f13e2fccaf0e9`  
> **Repo SUT:** https://github.com/ttbhanh/eshop-sut  
> **Base URL:** `http://localhost:3000`

---

## 0. Tóm tắt điều hành

Bài HW06 yêu cầu chọn **03 API** (mỗi Pool A, B, C một API), thực hiện đầy đủ pipeline:

1. **Generate** ≥ 35 test case/API bằng AI, theo từng bước có kiểm soát.
2. **Audit** từng case với nhãn `VALID / INVALID / INCOMPLETE`, sửa các case sai/thiếu.
3. **Extend** ≥ 5 test case/API do sinh viên tự bổ sung, tập trung security và state transition.
4. **Execute** bằng Postman + Newman, mọi request có header `X-Student-Id`.
5. **Report bugs** trên Markdown và GitHub Issues kèm screenshot.
6. **CI/CD** với 2 minh chứng: một pipeline all-pass và một pipeline có test fail.
7. **Agent Skill**: thiết kế AI test generator, có sơ đồ **tự vẽ** + pseudocode.
8. **AI Audit Report** + **AI Critique** 200–300 từ.
9. Đóng gói đúng quy định, có README, Excel, commit log, báo cáo Markdown + PDF.

Tài liệu này là **spec thực thi**, không phải báo cáo kết quả. Mọi bug nêu trong tài liệu là **giả thuyết từ đọc source/spec**, chỉ được đưa vào báo cáo sau khi tái hiện thành công.

---

## 1. Mục tiêu và phạm vi

### 1.1 Mục tiêu

- Chứng minh năng lực Bloom-AI G9.2 – G9.5: áp dụng, phân tích, cộng tác với AI, và tạo mới (test generator).
- Tạo bộ test API có chiều sâu: domain partitioning, state transition, security (SEC-01…SEC-07), schema validation.
- Tìm và báo cáo bug thật, đặc biệt bug AI bỏ sót về security và state machine.
- Có bằng chứng thực thi tái lập được: Postman collection, Newman report, CI logs, GitHub Issues.

### 1.2 Phạm vi

| Trong phạm vi | Ngoài phạm vi |
|---|---|
| Backend API EShop (`localhost:3000`) | Mobile app (Pool D) |
| 03 API đã chọn ở mục 3 | Toàn bộ 19 FR |
| Security API-level (JWT, role, SQLi, IDOR, mass assignment, OTP) | Pentest hạ tầng, DoS quy mô lớn |
| Schema/contract của response | UI pixel-perfect |
| CI/CD chạy Newman | Deployment production |

### 1.3 Nguyên tắc chất lượng

- **Không bịa kết quả.** Mỗi bug phải có request/response thật, screenshot, issue link.
- **AI là trợ lý, không phải oracle.** Mọi output AI phải được review và dán nhãn.
- **Traceability:** mỗi test case ánh xạ tới ít nhất một FR/SEC và một kỹ thuật thiết kế test.
- **Tái lập:** test độc lập, có setup fixture, reset DB trước mỗi lần chạy.
- **Bảo mật dữ liệu:** không commit token thật, `.env`, database.sqlite; dùng biến môi trường.

---

## 2. Nguồn dữ liệu, môi trường và giả định

### 2.1 Nguồn yêu cầu

| Nguồn | Vai trò |
|---|---|
| `2026.HW06.API Testing_En.pdf` | Yêu cầu bài tập, thang điểm, quy định nộp |
| `README.md` của SUT | Đặc tả nghiệp vụ FR-01…FR-24 và SEC-01…SEC-07 — **oracle chính** |
| `api_specification.md` của SUT | Danh sách endpoint, request/response mẫu |
| `setup_guide.md` | Cách chạy backend, seed DB, tài khoản mặc định |
| Source `backend/server.js`, `backend/database.js` | Phân tích tĩnh để đặt giả thuyết bug; **không dùng để thay thế oracle** |

### 2.2 Môi trường chạy

| Thành phần | Giá trị |
|---|---|
| OS | Windows 11 (phát triển), Ubuntu latest (CI) |
| Node.js | ≥ 18 (khuyến nghị 20 LTS) |
| Backend | `http://localhost:3000` |
| Postman | Desktop app + Newman CLI |
| Newman reporters | `cli`, `json`, `htmlextra` |
| CI | GitHub Actions |
| Excel | Python 3.12+ + `openpyxl` (hoặc `exceljs`) |

### 2.3 Tài khoản test

Theo `README.md`:

- Admin: `admin@eshop.com` / `Admin123!`
- User: `test@eshop.com` / `Test1234!`

> **Cảnh báo:** `setup_guide.md` ghi admin password là `admin123`, không khớp README. Phải kiểm tra DB seed thực tế và ghi lại kết quả. Nếu login admin thất bại, ưu tiên sửa dữ liệu seed/test account, không sửa test expectation.

### 2.4 Giả định

1. SUT chạy local, database được reset từ `backend/database.js` trước mỗi lần chạy test.
2. `X-Student-Id` lấy từ biến môi trường `studentId`; không hard-code trong collection.
3. Chọn 3 API theo mục 3; nếu trùng với thành viên nhóm, đổi theo phương án dự phòng ở mục 3.3.
4. Các bug nêu ở mục 7.4 là **giả thuyết**; chỉ báo cáo sau khi tái hiện ≥ 2 lần.
5. `api_specification.md` không mô tả đầy đủ schema lỗi; dùng README + hành vi thực tế để xây schema oracle, ghi rõ chỗ suy luận.
6. Các test làm thay đổi trạng thái dùng fixture riêng, không dùng chung order/account với test khác.

### 2.5 Tóm tắt contract 3 API

| API | Auth | Request chính | Response thành công | Lỗi cần test |
|---|---|---|---|---|
| `POST /api/login` | Không | `{ email, password }` | `{ message, token, user }` | 400/401/403 |
| `POST /api/checkout` | Bearer user | `{ total_amount, shipping_address }` | `{ message, orderId }` | 400/401/500 |
| `PUT /api/admin/orders/:id/status` | Bearer admin | `{ status }` | `{ message }` | 400/401/403/404 |

**Ghi chú oracle:**

- `api_specification.md` chỉ mô tả response mẫu, không định nghĩa đầy đủ schema lỗi. Dùng README + hành vi thực tế để xây schema, ghi rõ `ASSUMPTION` nếu suy luận.
- Login response hiện trả cả object `user`; schema kỳ vọng **không** có `password`, `reset_token`.
- Checkout phải trả `orderId`; order mới có `status = pending`.
- Admin status trả `{ message }`; state phải được persist và đọc lại được qua API order.

### 2.6 Quyết định đã chốt

| Hạng mục | Giá trị |
|---|---|
| Student ID | `23120372` |
| Họ tên | Phan Trung Tín |
| Lớp | Kiểm thử phần mềm — CQ2023/31 |
| Nhóm | Bài cá nhân; không trùng bộ ba API với thành viên khác |
| Repo bài làm | https://github.com/tinphan247/-KTPM-2026-HW06-API-Testing.git |
| Base URL | `http://localhost:3000` (local) |
| Agent Skill | Đóng gói dạng OpenCode/Claude skill (`SKILL.md` + Python generator) |
| 3 API | `POST /api/login`, `POST /api/checkout`, `PUT /api/admin/orders/:id/status` |

---

## 3. Chọn API

### 3.1 Phương án đề xuất

| Pool | API | FR | Lý do chọn | Trọng tâm kiểm thử |
|---|---|---|---|---|
| A | `POST /api/login` | FR-02 | Có state machine lockout, JWT, lộ dữ liệu nhạy cảm, SQLi, schema user | Auth, lockout, token, SEC-01/02/05 |
| B | `POST /api/checkout` | FR-08 | Tin `total_amount` từ client, cart, order creation, coupon, IDOR | Business logic, auth, price tampering, SEC-02/05 |
| C | `PUT /api/admin/orders/:id/status` | FR-18, FR-10 | State machine 5 trạng thái, role admin, final states, transition sai | State transition, privilege escalation, SEC-03 |

**Luồng tích hợp:** login admin/user → checkout tạo order → admin chuyển trạng thái. Ba API tạo thành một chuỗi E2E, thuận lợi cho fixture và bug chain.

### 3.2 Vì sao bộ ba này tốt

- Bao phủ cả **authentication**, **business transaction**, **admin state change**.
- Có thể test **cross-endpoint security chain**: user tự nâng role → gọi admin API; checkout tạo order → đọc order người khác.
- State machine FR-10 cho phép kiểm tra đầy đủ valid/invalid transition, final states.
- Có nhiều khả năng tìm bug thật từ source review.

### 3.3 Phương án dự phòng (nếu trùng nhóm)

| Pool | API thay thế | FR |
|---|---|---|
| A | `GET /api/products?search=` | FR-05 |
| B | `POST /api/cart` | FR-07 |
| C | `POST /api/products` hoặc `PUT /api/products/:id` | FR-15 |
| C | `POST /api/admin/import-products` | FR-16 |

> Không được chọn trùng **cả bộ ba** với thành viên khác. Ghi bảng chọn API của nhóm vào `reports/api-selection.md` kèm xác nhận.

---

## 4. Kiến trúc repo và deliverable

### 4.1 Cấu trúc repo đề xuất

```text
hw06-eshop-api-testing/
├── README.md
├── .gitignore
├── .github/
│   └── workflows/
│       └── api-tests.yml
├── postman/
│   ├── EShop_HW06.postman_collection.json
│   ├── environments/
│   │   ├── local.postman_environment.json
│   │   ├── ci.postman_environment.json
│   │   └── mock.postman_environment.json
│   └── data/
│       ├── login_cases.csv
│       ├── checkout_cases.csv
│       └── admin_status_cases.csv
├── testcases/
│   ├── HW06_TestCases.xlsx
│   ├── testcases.csv
│   └── traceability.csv
├── reports/
│   ├── HW06_Report.md
│   ├── HW06_Report.pdf
│   ├── AI_Audit_Report.md
│   ├── AI_Audit_Report.pdf
│   ├── AI_Critique.md
│   ├── Bug_Report.md
│   ├── CI_CD_Report.md
│   ├── Test_Summary.md
│   └── api-selection.md
├── newman/
│   ├── newman-gate.html
│   ├── newman-gate.json
│   ├── newman-full.html
│   └── newman-full.json
├── agent-skill/
│   ├── SKILL.md
│   ├── generator.py
│   ├── pseudocode.md
│   ├── templates/
│   └── diagrams/
│       ├── agent-skill.png        # SINH VIÊN TỰ VẼ
│       └── agent-skill-attestation.md
├── openapi/
│   └── eshop.openapi.yaml         # optional
├── scripts/
│   ├── init-db.js
│   ├── seed-fixtures.js
│   ├── summarize-newman.js
│   └── build-excel.py
├── evidence/
│   ├── student-id-header.png
│   ├── newman-hostname.png
│   ├── postman-console.png
│   ├── ci-green.png
│   ├── ci-red.png
│   └── bugs/
├── ai-audit/
│   ├── AI_AUDIT.md
│   └── raw/
└── git-commit-log.txt
```

### 4.2 Deliverable bắt buộc

| # | Deliverable | Nơi lưu | Điều kiện đạt |
|---|---|---|---|
| 1 | Main report Markdown + PDF | `reports/` | Đủ 3 API, audit, extension, execution, bugs, CI, skill |
| 2 | Postman collection | `postman/` | Import được, chạy được, có X-Student-Id |
| 3 | Newman report HTML | `newman/` | Có hostname localhost/127.0.0.1, request headers |
| 4 | Excel test cases + summary | `testcases/` | Đủ cột, có sheet Summary/Bugs/Traceability |
| 5 | CI/CD report | `reports/` | Config + 2 run + screenshot + link |
| 6 | Agent skill diagram + pseudocode | `agent-skill/` | Sơ đồ tự vẽ; pseudocode rõ |
| 7 | Bug report + GitHub Issues | `reports/` + GitHub | Mỗi issue có screenshot |
| 8 | AI Audit + AI Critique | `reports/` | Audit đầy đủ; critique 200–300 từ |
| 9 | Git commit log | root | `git log` text file |
| 10 | README self-assessment + summary | root | Bảng điểm + số liệu test |
| 11 | OpenAPI (optional) | `openapi/` | Validate được, có audit nếu AI tạo |

---

## 5. Quy trình thực hiện

### 5.1 Pipeline cho mỗi API

```text
[0] Setup SUT & fixture
        ↓
[1] Generate với AI (10 bước, ≥35 case)
        ↓
[2] Human audit (VALID/INVALID/INCOMPLETE + sửa)
        ↓
[3] Extend (≥5 case/API, giải thích vì sao AI bỏ sót)
        ↓
[4] Execute (Postman Collection Runner + Newman)
        ↓
[5] Bug report (xác nhận, GitHub Issue, screenshot)
        ↓
[6] Report & commit (Excel, Markdown, test summary)
```

### 5.2 Bước 0 — Setup SUT

```powershell
git clone https://github.com/ttbhanh/eshop-sut.git
cd eshop-sut/backend
npm install
node database.js
node server.js
```

- Kiểm tra health: `GET http://localhost:3000/api/products` trả 200.
- Ghi lại commit hash SUT: `git -C eshop-sut rev-parse HEAD`.
- Tạo `scripts/init-db.js` để reset DB và **thoát process** (tránh treo CI):

```js
// scripts/init-db.js
const db = require("../backend/database");
setTimeout(() => {
  db.close((err) => {
    if (err) console.error(err);
    process.exit(err ? 1 : 0);
  });
}, 1500);
```

> `database.js` mở SQLite handle và không tự đóng; nếu chạy trực tiếp trong CI, job có thể treo. Script trên xử lý việc đó.

**Lưu ý:** Mọi request do script seed (`scripts/seed-fixtures.js`) gửi đi cũng phải có header `X-Student-Id`. Script không được bỏ qua yêu cầu này, kể cả request setup.

### 5.3 Bước 1 — Generate với AI (không dùng một prompt duy nhất)

Thực hiện tuần tự 10 bước, lưu **prompt + output** vào `ai-audit/raw/`:

| Bước | Mục tiêu | Output |
|---|---|---|
| 1 | Cung cấp spec excerpt + FR/SEC liên quan | AI tóm tắt endpoint, auth, param, response |
| 2 | Yêu cầu **chỉ** xây parameter model | Danh sách param, type, required, constraint |
| 3 | Yêu cầu equivalence classes + boundaries | Bảng partition/boundary cho từng param |
| 4 | Yêu cầu state model | Bảng trạng thái, transition hợp lệ/không hợp lệ |
| 5 | Yêu cầu threat model | Bảng SEC-01…SEC-07 → payload/nguy cơ |
| 6 | Yêu cầu response schema | JSON Schema dự kiến, required/optional |
| 7 | Yêu cầu sinh test case theo template | ≥35 case, có ID, expected, traceability |
| 8 | Yêu cầu self-critique | Danh sách gap AI tự thấy |
| 9 | Yêu cầu chuyển sang Postman | Request/test script/collection structure |
| 10 | Yêu cầu kiểm tra chéo | Case nào thiếu, trùng, sai oracle |

**Prompt skeleton** (phải cá nhân hóa, không copy nguyên văn giữa các thành viên):

```text
Bạn là senior API test analyst. Chỉ dùng các yêu cầu sau làm oracle:
- API: {method} {path}
- FR: {FR-xx}
- SEC: {SEC-xx}
- Spec excerpt: {dán nguyên văn}
Nhiệm vụ bước {n}/10: {mục tiêu hẹp}.
Không sinh test case ở bước này. Trả về bảng có cột: ID, nội dung, lý do, nguồn.
Nếu thiếu thông tin, liệt kê giả định thay vì bịa.
```

**Quy tắc generate:**

- Mỗi case phải có **expected result** bám spec, không bám code.
- Mỗi case gắn `FR/SEC`, `technique`, `priority`.
- Không sinh case trùng; nếu trùng, gộp và ghi lý do.
- Case security phải có payload cụ thể, không chỉ "test SQL injection".
- Case schema phải chỉ rõ field/type/enum cần assert.
- Case state transition phải chỉ rõ `from → to`, precondition, expected status.

### 5.4 Bước 2 — Human audit

Với **từng case AI sinh ra**, ghi:

| Nhãn | Ý nghĩa | Hành động |
|---|---|---|
| `VALID` | Đúng oracle, đủ bước, expected chính xác | Giữ nguyên, có thể bổ sung assertion |
| `INVALID` | Sai oracle/endpoint/payload/expected | Sửa hoặc loại bỏ, ghi lý do |
| `INCOMPLETE` | Đúng hướng nhưng thiếu precondition/assertion/security depth | Bổ sung, ghi rõ phần thiếu |

Mẫu audit:

```markdown
| TC ID | Nhãn | Lý do | Chỉnh sửa của sinh viên |
|---|---|---|---|
| A-LOGIN-012 | INCOMPLETE | Chỉ assert status 401, thiếu assert message không lộ email tồn tại | Thêm assertion message + so sánh unknown email vs wrong password |
```

**Điều kiện:** 100% case AI có nhãn; không còn case `INVALID/INCOMPLETE` chưa xử lý trong bộ cuối.

### 5.5 Bước 3 — Extend

- ≥ 5 case/API do sinh viên tự viết.
- Ưu tiên: security chain, state transition, business rule, concurrency, schema mismatch.
- Mỗi case ghi rõ:
  - Vì sao AI bỏ sót: prompt quality / model limitation / API characteristic.
  - Oracle nào chứng minh (FR/SEC).
  - Kết quả thực thi.

### 5.6 Bước 4 — Execute

- Chạy **Collection Runner** với data file cho case stateless.
- Chạy **Newman** cho toàn bộ suite và cho gate.
- Mọi request có `X-Student-Id`; kiểm tra bằng Postman Console và Newman JSON.
- Lưu report `newman-gate.*`, `newman-full.*`.
- Chụp screenshot:
  - Pre-request script + header trong Console.
  - Newman output có hostname `localhost:3000`.
  - Report HTML.

### 5.7 Bước 5 — Bug report

- Tái hiện ≥ 2 lần trên DB sạch.
- Xác định severity/priority, FR/SEC liên quan.
- Tạo GitHub Issue theo template, đính screenshot.
- Cập nhật `reports/Bug_Report.md` với link issue.
- Chỉ báo bug **thật**, không báo "hypothesis".

### 5.8 Bước 6 — Report & commit

- Cập nhật Excel, test summary, main report.
- Commit theo từng bước (xem mục 13).
- Xóa dữ liệu nhạy cảm trước khi push.

---

## 6. Thiết kế kiểm thử

### 6.1 Mô hình test case

| Trường | Mô tả |
|---|---|
| `TC_ID` | `A-LOGIN-001`, `B-CHECKOUT-001`, `C-ORDER-001`, `A-EXT-001`… |
| `API` | Method + path |
| `Pool/FR/SEC` | Traceability |
| `Title` | Mục tiêu ngắn |
| `Technique` | EP, BVA, Decision Table, State Transition, Security, Schema, Error Guessing |
| `Priority` | P0 (security/state), P1 (core), P2 (edge) |
| `Preconditions` | Fixture, token, order state |
| `Request` | Method, path, headers, body |
| `Expected` | Status, body, schema, business rule |
| `Actual` | Status/body thực tế |
| `Result` | Passed / Failed / Blocked / Not Run |
| `Bug ID` | Link issue nếu fail |
| `Origin` | AI / Human extension |
| `Audit` | VALID / INVALID / INCOMPLETE + lý do |
| `Notes` | Ghi chú, assumption |

### 6.2 Domain partitioning

#### API A — `POST /api/login`

| Param | Partition hợp lệ | Partition không hợp lệ | Boundary/đặc biệt |
|---|---|---|---|
| `email` | Email đã đăng ký, đúng format | Sai format, không tồn tại, rỗng, null, thiếu field, whitespace, Unicode, quá dài | Case sensitivity, leading/trailing space, SQLi/XSS payload |
| `password` | Đúng mật khẩu | Sai, rỗng, null, thiếu, sai case, Unicode, quá dài | Type mismatch (number/array/object/bool), SQLi/XSS |
| Body | JSON đúng | Malformed JSON, wrong content-type, body rỗng, extra fields | Kích thước lớn, nested object |
| Auth | Không cần token | Token sai/expired cho endpoint khác | Header lạ |

#### API B — `POST /api/checkout`

| Param | Partition hợp lệ | Partition không hợp lệ | Boundary/đặc biệt |
|---|---|---|---|
| `Authorization` | JWT user hợp lệ | Thiếu, sai format, expired, token admin, token user bị xóa | Token của user khác |
| `total_amount` | Số dương khớp giỏ hàng | 0, âm, thập phân, string số, string chữ, null, thiếu, quá lớn | `1e9`, `Number.MAX_SAFE_INTEGER`, bool, array/object, giá trị bị sửa |
| `shipping_address` | Địa chỉ hợp lệ | Rỗng, null, thiếu, quá dài, Unicode, newline | HTML/XSS, SQLi, type mismatch |
| Cart | Có item, quantity > 0 | Giỏ rỗng, quantity 0/âm, product không tồn tại, price bị sửa | Nhiều item, item trùng, quantity cực lớn |
| Extra fields | Không có | `user_id`, `status`, `role`, `total_amount` trùng | Mass assignment |

#### API C — `PUT /api/admin/orders/:id/status`

| Param | Partition hợp lệ | Partition không hợp lệ | Boundary/đặc biệt |
|---|---|---|---|
| `Authorization` | JWT admin hợp lệ | Thiếu, sai, expired, JWT user | Role claim bị sửa, token cũ |
| `:id` | Order tồn tại | Không tồn tại, 0, âm, string, SQLi, quá lớn | Order của user khác (admin được phép) |
| `status` | 5 giá trị enum | Rỗng, null, thiếu, sai case, whitespace, số, object/array | Chuỗi rất dài, SQLi/XSS |
| Transition | Theo FR-10 | Nhảy trạng thái, quay lui, final state | Same-state, concurrent, stale state |

### 6.3 State transition — FR-10

Bảng chuyển trạng thái kỳ vọng (theo README):

| From \ To | pending | confirmed | shipping | delivered | canceled |
|---|---|---|---|---|---|
| **pending** | Invalid | **Valid** | Invalid | Invalid | **Valid** |
| **confirmed** | Invalid | Invalid | **Valid** | Invalid | **Valid** |
| **shipping** | Invalid | Invalid | Invalid | **Valid** | Invalid* |
| **delivered** | Invalid | Invalid | Invalid | Invalid | Invalid |
| **canceled** | Invalid | Invalid | Invalid | Invalid | Invalid |

\* README ghi "khi shipping, User không được tự hủy — chỉ Admin mới có thể thao tác"; sơ đồ FR-10 chỉ có `shipping → delivered`. Vì vậy test coi `shipping → canceled` là **invalid** cho user, và ghi rõ giả định cho admin; nếu spec muốn admin được hủy, cập nhật oracle và bug report.

**Quy tắc bổ sung:**

- `delivered`, `canceled` là final state — mọi transition ra khỏi đây invalid.
- User chỉ được hủy `pending` hoặc `confirmed`.
- Admin được chuyển theo state machine; không được nhảy cóc.
- Mọi transition invalid phải trả 4xx với message phù hợp, không 500.
- Transition hợp lệ phải persist; order history/admin list phản ánh trạng thái mới.

### 6.4 Security — SEC-01…SEC-07

| SEC | Nội dung | API/chain kiểm thử | Test điển hình |
|---|---|---|---|
| SEC-01 | Không lưu password plaintext | Login response, `/api/users/me`, register | Assert response không có `password`/`reset_token`; kiểm tra DB nếu có |
| SEC-02 | API bảo mật phải yêu cầu JWT hợp lệ | Checkout, admin status, cart, orders | Missing/invalid/expired token → 401/403 |
| SEC-03 | Admin API phải kiểm tra `role='admin'` | `PUT /api/admin/orders/:id/status` | User token → 403; không được 200 |
| SEC-04 | Escape dữ liệu user khi hiển thị | `shipping_address`, `name`, `status` | Stored XSS payload; kiểm tra response/UI admin |
| SEC-05 | Parameterized query | Login, checkout address, admin id/status | SQLi payload → không lỗi SQL, không bypass |
| SEC-06 | Không cho client đổi `role` | `PUT /api/users/me` | Gửi `role: "admin"` → phải bị bỏ qua/400 |
| SEC-07 | OTP đủ entropy, có hạn, dùng một lần | Forgot/reset password | OTP 6 chữ số, hết hạn, không tái sử dụng, không dùng chéo email |

**Security chain bắt buộc:**

1. `PUT /api/users/me` với `role=admin` → nếu thành công, dùng token cũ gọi admin API → privilege escalation (SEC-03 + SEC-06).
2. `POST /api/checkout` tạo order → `GET /api/orders/:id` không auth → IDOR (SEC-02).
3. Login response chứa `password`/`reset_token` → info leak (SEC-01).
4. Product search `?search='` → SQLi (SEC-05) — báo cáo như bug ngoài 3 API chính nếu phát hiện.

### 6.5 Schema validation

- Dùng `pm.response.to.have.jsonSchema(schema)` của Postman.
- Schema lấy từ `api_specification.md` + README; ghi rõ field nào suy luận.
- Assert:
  - Status code + `Content-Type: application/json`.
  - Required fields, type, enum, format (email, JWT).
  - `additionalProperties: false` cho response được đặc tả chặt.
  - Error schema: `{ error: string }` hoặc `{ message: string }` tùy endpoint.
  - Không có field nhạy cảm (`password`, `reset_token`, `role` ngoài ngữ cảnh).
- Case schema mismatch phải là **test fail**, không được nới lỏng assertion để pass.

### 6.6 Mục tiêu độ phủ

| Chỉ số | Mục tiêu |
|---|---|
| AI-generated/API | ≥ 35 |
| Human extension/API | ≥ 5 |
| Tổng case/API sau audit | ≥ 40 |
| Tổng case toàn bài | ≥ 120 |
| Param có ít nhất 1 valid + 1 invalid + 1 boundary | 100% |
| Transition FR-10 | 100% valid + invalid |
| SEC-01…SEC-07 | 100% có ít nhất 1 test |
| Response field được schema-check | 100% field đặc tả |
| Case có traceability | 100% |
| Case AI được audit | 100% |

---

## 7. Kế hoạch test theo từng API

### 7.1 API A — `POST /api/login` (FR-02)

**Mục tiêu:** xác thực, lockout, token, không lộ dữ liệu, schema.

| Nhóm test | Số case tối thiểu | Nội dung |
|---|---:|---|
| Happy path + schema | 3 | Login đúng, token JWT, user object, content-type |
| Email partitions | 8 | Registered, unregistered, malformed, empty, null, missing, whitespace, Unicode/case |
| Password partitions | 7 | Correct, wrong, empty, null, missing, case, Unicode/long |
| Type/body validation | 5 | Number/array/object/bool, malformed JSON, wrong content-type, extra fields |
| Lockout state | 7 | 1/2/3 failed, lock at 3, duration 30s, reset on success, login during lock, unlock after expiry |
| Token/security | 5 | JWT structure, no sensitive fields, SQLi email/password, XSS, role claim |
| Error handling | 3 | Unknown email vs wrong password same message, method not allowed, oversized body |
| **Tổng AI** | **≥ 36** | |

**Case trọng yếu:**

- `A-LOGIN-001`: đúng credentials → 200, `token` string, `user.email` đúng, không có `password`.
- `A-LOGIN-010`: email không tồn tại → 401, message giống wrong password.
- `A-LOGIN-020`: sai mật khẩu lần 1 → `login_attempts = 1` (DB/response nếu có).
- `A-LOGIN-021`: sai lần 2 → `login_attempts = 2`.
- `A-LOGIN-022`: sai lần 3 → khóa 30s, 403/423, message không lộ chi tiết.
- `A-LOGIN-023`: đăng nhập đúng trong thời gian khóa → bị chặn.
- `A-LOGIN-024`: sau 30s → đăng nhập đúng thành công, counter reset 0.
- `A-LOGIN-030`: response không chứa `password`, `reset_token`.
- `A-LOGIN-031`: SQLi `' OR 1=1 --` trong email/password → 401, không bypass.
- `A-LOGIN-032`: XSS `<script>alert(1)</script>` trong email → 401/400, không reflect HTML.

**Human extensions (5):**

| ID | Case | Vì sao AI bỏ sót |
|---|---|---|
| A-EXT-001 | Đếm chính xác counter tăng 1 sau mỗi lần sai (không tăng 2) | AI thường chỉ assert status, không inspect counter; model giả định code đúng spec |
| A-EXT-002 | Khóa đúng sau 3 lần sai, thời gian 30s (không phải 2 lần/180s) | AI không kiểm tra off-by-one và duration; prompt thiếu state oracle chi tiết |
| A-EXT-003 | Response login và `/api/users/me` không lộ `password`/`reset_token` | AI tập trung happy path, bỏ qua data leakage trong object `user` |
| A-EXT-004 | Sau khi hết khóa, counter reset và lần sai tiếp theo không khóa ngay | AI không mô hình hóa post-lock state |
| A-EXT-005 | 10 request sai đồng thời → counter/lock nhất quán, không bypass | AI hiếm khi sinh concurrency test; model không nghĩ tới race condition |

### 7.2 API B — `POST /api/checkout` (FR-08)

**Mục tiêu:** auth, server-side total, cart, order creation, coupon, IDOR.

| Nhóm test | Số case tối thiểu | Nội dung |
|---|---:|---|
| Happy path + schema | 3 | Checkout hợp lệ, orderId, status pending, content-type |
| Auth | 5 | Missing/invalid/expired token, user vs admin, token deleted user |
| `total_amount` | 10 | Positive, zero, negative, decimal, string number, string text, null, missing, huge, bool/array/object |
| `shipping_address` | 7 | Valid, empty, null, missing, long, Unicode, XSS/SQLi/newline/type |
| Cart/business | 8 | Empty cart, 1 item, many, qty 0/negative, price mismatch, nonexistent product, duplicate, cart cleared |
| Security | 5 | Client total ignored, negative total, mass assignment, SQLi, IDOR |
| Idempotency/concurrency | 3 | Double submit, concurrent checkout, duplicate order |
| Error handling | 3 | Malformed JSON, wrong content-type, missing body |
| **Tổng AI** | **≥ 38** | |

**Case trọng yếu:**

- `B-CHECKOUT-001`: user hợp lệ, cart có item, total đúng → 200, `orderId` integer, DB order `pending`.
- `B-CHECKOUT-010`: `total_amount = 1` nhưng cart 1.000.000 → server phải tự tính, không nhận 1.
- `B-CHECKOUT-011`: `total_amount = -1000` → 400, không tạo order.
- `B-CHECKOUT-012`: `total_amount = 0` → 400 (theo FR-08, tổng từ cart > 0).
- `B-CHECKOUT-013`: `total_amount = "abc"` → 400, không 500.
- `B-CHECKOUT-020`: empty cart → 400, không tạo order.
- `B-CHECKOUT-021`: cart quantity âm/0 → 400.
- `B-CHECKOUT-030`: sau checkout, cart rỗng.
- `B-CHECKOUT-031`: checkout thiếu token → 401.
- `B-CHECKOUT-032`: checkout với token user khác → order thuộc đúng user hiện tại, không mass assign `user_id`.
- `B-CHECKOUT-033`: `GET /api/orders/:id` không auth → phải 401/403; nếu 200 → IDOR.
- `B-CHECKOUT-034`: gửi `status: "delivered"` trong body → order vẫn `pending`.

**Human extensions (5):**

| ID | Case | Vì sao AI bỏ sót |
|---|---|---|
| B-EXT-001 | Server tự tính total từ cart, bỏ qua `total_amount` client | AI thường test validation mà không test business rule "server-side recalculation" |
| B-EXT-002 | Checkout với giỏ rỗng phải bị chặn | AI giả định cart luôn có item; prompt thiếu empty-state |
| B-EXT-003 | Sau checkout, cart phải được xóa | AI chỉ assert order creation, không assert side effect |
| B-EXT-004 | Total âm/0 phải bị chặn, không tạo order | AI test type nhưng bỏ boundary business |
| B-EXT-005 | IDOR: user A đọc order user B qua `GET /api/orders/:id` | AI test từng endpoint riêng lẻ, không nối cross-endpoint |

### 7.3 API C — `PUT /api/admin/orders/:id/status` (FR-18, FR-10)

**Mục tiêu:** role admin, state machine, final state, concurrency.

| Nhóm test | Số case tối thiểu | Nội dung |
|---|---:|---|
| Happy path + schema | 3 | pending→confirmed, response, order state persisted |
| Auth/role | 6 | Missing/invalid/expired, user token, admin token, forged role |
| Order id | 6 | Valid, nonexistent, 0, negative, string, SQLi/huge |
| Status values | 6 | 5 enum + invalid/empty/null/missing/case/type |
| Valid transitions | 5 | pending→confirmed/canceled, confirmed→shipping/canceled, shipping→delivered |
| Invalid transitions | 10 | Skip, backward, same-state, final-state |
| Final states | 3 | delivered/canceled không đổi được; canceled→delivered |
| Security chain | 4 | User token→admin API; role escalation; mass assignment; SQLi |
| Concurrency/audit | 3 | Double transition, two admins, stale state |
| **Tổng AI** | **≥ 37** | |

**Transition matrix test:**

| From | To | Expected |
|---|---|---|
| pending | confirmed | 200 |
| pending | canceled | 200 |
| pending | shipping | 400 |
| pending | delivered | 400 |
| confirmed | shipping | 200 |
| confirmed | canceled | 200 |
| confirmed | pending | 400 |
| confirmed | delivered | 400 |
| shipping | delivered | 200 |
| shipping | canceled | 400 (giả định theo sơ đồ) |
| delivered | canceled | 400 |
| delivered | pending | 400 |
| canceled | delivered | 400 |
| canceled | pending | 400 |
| pending | pending | 400 (same-state) |

**Case trọng yếu:**

- `C-ORDER-001`: admin token, pending→confirmed → 200, order status confirmed.
- `C-ORDER-010`: user token gọi admin API → 403 (không được 200).
- `C-ORDER-020`: `canceled → delivered` → 400.
- `C-ORDER-021`: `delivered → canceled` → 400.
- `C-ORDER-022`: `pending → shipping` → 400.
- `C-ORDER-030`: order không tồn tại → 404.
- `C-ORDER-031`: id `1 OR 1=1` → 400/404, không 500.
- `C-ORDER-040`: role escalation qua `PUT /api/users/me` rồi gọi admin API → phải 403.
- `C-ORDER-041`: hai request transition đồng thời → chỉ một thắng, state nhất quán.

**Human extensions (5):**

| ID | Case | Vì sao AI bỏ sót |
|---|---|---|
| C-EXT-001 | User token gọi admin API phải 403, không chỉ 401 | AI kiểm tra "có token" mà bỏ qua authorization role |
| C-EXT-002 | `canceled → delivered` phải bị chặn (final state) | AI sinh transition chính, bỏ sót final-state edge |
| C-EXT-003 | Chuỗi leo quyền: `PUT /users/me {role:admin}` → gọi admin API | AI test endpoint cô lập, không ghép chain |
| C-EXT-004 | Concurrent double transition không tạo state không nhất quán | AI không mô hình hóa race condition |
| C-EXT-005 | `shipping → canceled` theo đúng quyền admin (làm rõ oracle) | Spec mơ hồ; AI chọn một interpretation mà không test cả hai |

### 7.4 Giả thuyết bug cần xác minh

> Từ đọc source `backend/server.js` + `database.js`. **Chưa phải kết quả**. Chỉ báo cáo sau khi tái hiện.

| Bug hypothesis | API | SEC/FR | Dấu hiệu trong source |
|---|---|---|---|
| Login tăng `login_attempts` thêm 2, khóa sau 2 lần sai | A | FR-02 | `newAttempts = user.login_attempts + 2` |
| Khóa 180 giây thay vì 30 giây | A | FR-02 | `Date.now() + 180000` |
| Login trả `user` chứa `password`, `reset_token` | A | SEC-01 | `res.json({ ..., user })` |
| Sau khóa, counter không reset; sai 1 lần khóa lại | A | FR-02 | Không reset khi hết `locked_until` |
| Checkout tin `total_amount` client | B | FR-08 | `INSERT ... total_amount` từ body |
| Checkout nhận total âm/0, không kiểm tra cart | B | FR-08 | Không validate `total_amount`, cart |
| Cart không bị xóa sau checkout | B | FR-08 | Không thao tác `userCarts` |
| `GET /api/orders/:id` không auth → IDOR | B | SEC-02 | Route không có `authenticateToken` |
| Admin API không kiểm tra role | C | SEC-03 | Chỉ `authenticateToken` |
| `canceled → delivered` được cho phép | C | FR-10 | `if (currentStatus === "canceled" && status === "delivered")` |
| `PUT /users/me` cho đổi `role` | A/C | SEC-06 | `if (role) query += ", role = ?"` |
| OTP 4 chữ số, không hạn, không rate limit | A | SEC-07 | `1000 + Math.random()*9000` |
| SQLi ở product search (bug ngoài 3 API) | — | SEC-05 | Nối chuỗi `LIKE '%${searchQuery}%'` |

**Quy trình xác minh:** DB sạch → setup fixture → gửi request → ghi actual → so oracle → lặp lại → kết luận. Không dùng source làm bằng chứng thay execution.

---

## 8. Postman & Newman

### 8.1 Workspace và collection

- Workspace: `HW06 - EShop API Testing`.
- Collection: `EShop_HW06`.
- Folders:

```text
00_Gate                 # setup + smoke/contract, dùng cho CI xanh
10_Login
20_Checkout
30_Admin_Order_Status
40_Security_Chains
50_Known_Bugs           # test bám spec, dự kiến fail
90_Mock_Contract        # chạy với mock server
```

> `00_Gate` tự chứa login/setup cần thiết để chạy độc lập bằng `--folder "00_Gate"`. Folder này phải có ít nhất một contract/smoke test cho **cả 3 API** và tất cả đều pass trên SUT hiện tại. Đây là bằng chứng "pipeline all-pass"; full suite (các folder 10–50) là bộ kiểm thử bám spec, được phép đỏ vì chứa bug thật.

### 8.2 Environments và variables

| Biến | Nơi lưu | Mô tả |
|---|---|---|
| `baseUrl` | Environment | `http://localhost:3000` |
| `studentId` | Environment/CI secret | Giá trị `X-Student-Id` |
| `adminEmail`, `adminPassword` | Environment | Tài khoản admin test |
| `userEmail`, `userPassword` | Environment | Tài khoản user test |
| `adminToken`, `userToken` | Collection runtime | Set bởi request login |
| `orderPendingId`, `orderConfirmedId`, `orderShippingId`, `orderDeliveredId`, `orderCanceledId` | Runtime | Fixture order |
| `productId`, `categoryId` | Runtime | Fixture product |
| `mockUrl` | Environment `mock` | Mock server URL |

Không commit token thật. Environment file chỉ chứa placeholder; CI dùng `--env-var`.

### 8.3 Pre-request script — X-Student-Id

Đặt ở **collection level** để mọi request kế thừa:

```js
const studentId = pm.environment.get("studentId") || pm.collectionVariables.get("studentId");
if (!studentId) {
  throw new Error("Missing studentId environment variable");
}
pm.request.headers.upsert({
  key: "X-Student-Id",
  value: String(studentId)
});
```

Với `pm.sendRequest` trong script, thêm thủ công:

```js
const headers = {
  "Content-Type": "application/json",
  "X-Student-Id": pm.environment.get("studentId")
};
```

**Bằng chứng:** screenshot Postman Console hiển thị request header `X-Student-Id`; lưu `evidence/student-id-header.png`.

### 8.4 Test script mẫu

```js
// Status + content type
pm.test("status is 200", () => pm.response.to.have.status(200));
pm.test("content-type is JSON", () => {
  pm.expect(pm.response.headers.get("Content-Type")).to.include("application/json");
});

// Schema
const loginSchema = {
  type: "object",
  required: ["message", "token", "user"],
  properties: {
    message: { type: "string" },
    token: { type: "string" },
    user: {
      type: "object",
      required: ["id", "email", "role"],
      properties: {
        id: { type: "number" },
        email: { type: "string" },
        role: { type: "string", enum: ["user", "admin"] }
      },
      additionalProperties: true
    }
  }
};
pm.test("matches login schema", () => pm.response.to.have.jsonSchema(loginSchema));

// Security: no sensitive fields
pm.test("does not leak password/reset_token", () => {
  const body = pm.response.json();
  pm.expect(body.user).to.not.have.property("password");
  pm.expect(body.user).to.not.have.property("reset_token");
});
```

### 8.5 Data-driven runs

| File | Dùng cho | Cột chính |
|---|---|---|
| `login_cases.csv` | Login stateless | `caseId,email,password,expectedStatus,expectedError` |
| `checkout_cases.csv` | Checkout validation | `caseId,totalAmount,shippingAddress,expectedStatus` |
| `admin_status_cases.csv` | Transition | `caseId,fromState,toState,fixtureKey,expectedStatus` |

- Collection Runner → chọn data file → iterate.
- Với case stateful, dùng `fixtureKey` để lấy order ID từ environment; không mutate fixture dùng chung.
- Data file không chứa token; token lấy từ setup.

### 8.6 Mock server

- Tạo mock cho 3 endpoint với example:
  - Login 200/401/403.
  - Checkout 200/400/401.
  - Admin status 200/400/403/404.
- Dùng environment `mock` và folder `90_Mock_Contract` để test schema/contract không cần backend.
- Screenshot cấu hình mock + collection run.

### 8.7 Monitor

- Tạo monitor cho collection `00_Gate`, schedule hằng ngày (hoặc theo quota).
- Screenshot monitor config + run history.
- Nếu tài khoản Postman không hỗ trợ monitor, ghi rõ và dùng GitHub Actions schedule thay thế.

### 8.8 Newman commands

```bash
# Gate: CI xanh
newman run postman/EShop_HW06.postman_collection.json \
  --folder "00_Gate" \
  -e postman/environments/ci.postman_environment.json \
  --env-var baseUrl=http://localhost:3000 \
  --env-var studentId="$STUDENT_ID" \
  --reporters cli,json,htmlextra \
  --reporter-json-export newman/newman-gate.json \
  --reporter-htmlextra-export newman/newman-gate.html

# Full: báo cáo đầy đủ (có known bugs)
newman run postman/EShop_HW06.postman_collection.json \
  -e postman/environments/ci.postman_environment.json \
  --env-var baseUrl=http://localhost:3000 \
  --env-var studentId="$STUDENT_ID" \
  --reporters cli,json,htmlextra \
  --reporter-json-export newman/newman-full.json \
  --reporter-htmlextra-export newman/newman-full.html
```

- `--timeout-request 10000`, `--delay-request 100` cho stateful.
- Không dùng `--bail` khi cần full report; dùng `--bail` cho gate nếu muốn fail nhanh.

### 8.9 Danh sách Postman features (điền vào report)

| Feature | Cách dùng | Bằng chứng |
|---|---|---|
| Workspace | `HW06 - EShop API Testing` | Screenshot |
| Collection/Folder | Phân theo API + Gate/Full | Collection JSON |
| Environment | local/ci/mock | File env |
| Collection variables | token/order fixture | Script |
| Pre-request script | `X-Student-Id`, auth | Console screenshot |
| Tests | status/schema/business/security | Newman report |
| `pm.sendRequest` | Chain request (nếu dùng) | Script |
| Data-driven | CSV/JSON + Collection Runner | Runner screenshot |
| Collection Runner | Chạy folder/data | Screenshot |
| Newman CLI | Gate + Full | HTML/JSON |
| htmlextra | Report HTML | File |
| Mock server | Contract tests | Screenshot |
| Monitor | Schedule gate | Screenshot |
| Examples | Saved responses | Collection |
| Documentation | Collection docs | Screenshot |
| Postman Console | Debug header | Screenshot |
| Export | Collection/env JSON | File |

---

## 9. CI/CD

### 9.1 Workflow đề xuất

`.github/workflows/api-tests.yml`:

```yaml
name: EShop API Tests

on:
  push:
  pull_request:
  workflow_dispatch:

jobs:
  api-gate:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4

      - uses: actions/setup-node@v4
        with:
          node-version: 20

      - name: Install backend
        run: npm ci --prefix backend

      - name: Init database
        run: node scripts/init-db.js

      - name: Start backend
        run: |
          nohup node backend/server.js > server.log 2>&1 &
          npx wait-on http://localhost:3000/api/products --timeout 60000

      - name: Install Newman
        run: npm install -g newman newman-reporter-htmlextra

      - name: Run API gate
        env:
          STUDENT_ID: ${{ secrets.STUDENT_ID }}
        run: |
          newman run postman/EShop_HW06.postman_collection.json \
            --folder "00_Gate" \
            -e postman/environments/ci.postman_environment.json \
            --env-var baseUrl=http://localhost:3000 \
            --env-var studentId="$STUDENT_ID" \
            --reporters cli,json,htmlextra \
            --reporter-json-export newman/newman-gate.json \
            --reporter-htmlextra-export newman/newman-gate.html

      - name: Upload reports
        if: always()
        uses: actions/upload-artifact@v4
        with:
          name: newman-gate
          path: newman/
```

### 9.2 Hai minh chứng pipeline

| Run | Commit | Nội dung | Kỳ vọng | Bằng chứng |
|---|---|---|---|---|
| Green | `ci: add API gate pipeline` | Chạy `00_Gate` | Tất cả pass | Link Actions + `evidence/ci-green.png` |
| Red | `ci: demonstrate failing test` | Sửa 1 assertion gate (ví dụ expected 200 → 201) | 1 test fail, pipeline fail | Link Actions + `evidence/ci-red.png` |

Sau run đỏ, tạo commit revert:

```text
ci: revert intentional failing assertion
```

**Lưu ý:** Không thể kỳ vọng full spec suite pass vì SUT có bug. Vì vậy:
- `00_Gate` = contract/smoke tests mô tả hành vi hiện tại, dùng làm quality gate.
- Full suite = test bám spec, fail là bug; chạy riêng, report `continue-on-error`.
- Trong report, giải thích rõ sự khác biệt để không bị coi là che giấu bug.

### 9.3 CI/CD report

`reports/CI_CD_Report.md` gồm:

- Sơ đồ pipeline (text/diagram).
- Nội dung workflow, biến, secret.
- Kết quả 2 run + screenshot + link commit/run.
- Thời gian chạy, artifact.
- Cách tái lập local.
- Ghi chú hostname `localhost:3000` trong Newman report.

---

## 10. Agent Skill — AI test generator

### 10.1 Mục tiêu

Thiết kế skill nhận **API specification + requirements** và sinh test case nhất quán cho SUT, có traceability và guardrails, tái sử dụng được cho bài khác.

### 10.2 Input/Output

**Input:**

```json
{
  "spec_path": "api_specification.md",
  "requirements_path": "README.md",
  "apis": ["POST /api/login", "POST /api/checkout", "PUT /api/admin/orders/:id/status"],
  "out_dir": "agent-skill/out",
  "formats": ["postman", "csv", "xlsx", "markdown"],
  "base_url": "http://localhost:3000"
}
```

**Output:**

- `testcases.csv` / `HW06_TestCases.xlsx`.
- `postman_collection.json`.
- `test-plan.md` (partition, state, security, schema).
- `traceability.csv` (FR/SEC → TC).
- `audit-template.md`.
- `assumptions.md`.

### 10.3 Thành phần thiết kế

| Thành phần | Nhiệm vụ |
|---|---|
| Spec ingest | Parse Markdown → endpoint model (method, path, auth, params, body, responses) |
| Requirements mapper | Map FR/SEC → endpoint, trích constraint |
| Parameter modeler | Type, required, enum, boundary, format |
| Partition engine | Equivalence classes + boundary values + pairwise |
| State modeler | Trạng thái, transition hợp lệ/không hợp lệ, final state |
| Security mutation engine | Payload library: SQLi, XSS, IDOR, role, JWT, mass assignment, OTP |
| Schema builder | JSON Schema từ response mẫu + spec |
| Case synthesizer | Sinh case theo template, gắn priority/traceability |
| Deduplicator | Loại trùng, gộp case tương đương |
| Emitter | Postman JSON, CSV, Excel, Markdown |
| Validator | Kiểm tra collection JSON, schema, ID, traceability |
| Human gate | Bắt buộc review, không auto-approve |

### 10.4 Pseudocode

```text
FUNCTION generate(specPath, reqPath, apis, outDir):
    spec = parse_markdown(specPath)
    reqs = parse_requirements(reqPath)
    endpoints = build_endpoint_models(spec)

    FOR api IN apis:
        ep = endpoints[api]
        constraints = map_fr_sec(reqs, ep)
        params = extract_params(ep, constraints)
        partitions = derive_partitions(params)
        transitions = derive_state_model(reqs, ep)
        threats = derive_security_mutations(ep, reqs)
        schema = derive_response_schema(ep)

        cases = []
        cases += cases_from_partitions(partitions)
        cases += cases_from_transitions(transitions)
        cases += cases_from_threats(threats)
        cases += cases_from_schema(schema)
        cases += cases_from_error_guessing(ep)

        cases = deduplicate(cases)
        cases = prioritize(cases)          # P0 security/state, P1 core, P2 edge
        cases = attach_traceability(cases, reqs)
        cases = mark_assumptions(cases)

        WRITE outDir/testcases/{api}.csv
        WRITE outDir/postman/{api}.json
        WRITE outDir/traceability.csv
        WRITE outDir/assumptions.md

    validate_outputs(outDir)
    RETURN summary
```

### 10.5 CLI

```bash
python agent-skill/generator.py \
  --spec api_specification.md \
  --requirements README.md \
  --api "POST /api/login" \
  --out agent-skill/out/login \
  --format postman,csv,markdown
```

### 10.6 Đóng gói OpenCode/Claude skill

Cấu trúc skill:

```text
agent-skill/
├── SKILL.md              # frontmatter + hướng dẫn cho agent
├── generator.py          # CLI implementation
├── pseudocode.md
├── templates/
│   ├── testcase.csv.j2
│   └── postman_collection.json.j2
├── references/
│   ├── security_payloads.md
│   └── state_machine.md
├── scripts/
│   └── validate_output.py
└── diagrams/
    └── agent-skill.png   # sinh viên tự vẽ
```

`SKILL.md` frontmatter:

```markdown
---
name: eshop-api-test-generator
description: Generate API test cases, Postman collection, traceability and audit checklist from an API specification and requirements. Use when the user asks to generate or update API tests for the EShop SUT.
---
```

Nội dung `SKILL.md`:

1. Khi nào dùng skill.
2. Input bắt buộc: spec path, requirements path, danh sách API, output dir.
3. Quy trình 10 bước (không sinh một lần).
4. Guardrails: không bịa endpoint, ghi `ASSUMPTION`, human review bắt buộc.
5. Cách chạy `generator.py` và validate output.
6. Cấu trúc output + traceability.
7. Tiêu chí chất lượng: ≥35 case/API, cover SEC/FR, schema, state.

**Tương thích:**

- OpenCode: đặt skill trong thư mục skill của workspace/global; `SKILL.md` + scripts.
- Claude: đóng gói tương tự Agent Skill; giữ frontmatter `name`/`description`.
- Không phụ thuộc API key riêng; generator deterministic, không gọi LLM trực tiếp trừ khi bật `--use-llm`.

### 10.7 Guardrails

- Không bịa endpoint/field ngoài spec; nếu thiếu, ghi `ASSUMPTION`.
- Mỗi case phải có `source` (FR/SEC/spec line).
- Không tự động đánh dấu pass/fail khi chưa execute.
- Không gửi request thật nếu chưa có `baseUrl` và token; mặc định dry-run.
- Không log token/password vào output.
- Bắt buộc human review trước khi export final.
- Giới hạn rate/retry khi execute; không DoS SUT.

### 10.8 Sơ đồ tự vẽ

**Yêu cầu anti-cheat:** sơ đồ cuối cùng phải do sinh viên tự vẽ, không dùng ảnh/Mermaid do AI tạo.

Sinh viên vẽ lại theo các khối:

```text
[Spec + README]
      ↓
[Parser] → [Endpoint Model] → [FR/SEC Mapper]
      ↓
[Partition Engine] [State Modeler] [Security Mutations] [Schema Builder]
      ↓
[Case Synthesizer] → [Deduplicate/Prioritize] → [Traceability]
      ↓
[Human Review Gate] → [Emitter: Postman/CSV/Excel/Markdown]
      ↓
[Validator] → [Report]
```

- Vẽ bằng draw.io / Excalidraw / tay, lưu `agent-skill/diagrams/agent-skill.png`.
- Kèm `agent-skill-attestation.md`: "Sơ đồ do tôi tự vẽ, không do AI tạo; ngày, chữ ký."
- Không nộp sơ đồ do AI sinh.

### 10.9 Demo video (khuyến khích)

Kịch bản 3–5 phút:

1. Giới thiệu input spec.
2. Chạy generator cho `POST /api/login`.
3. Xem test case sinh ra + traceability.
4. Export Postman collection.
5. Chạy Newman, show report.
6. Nêu guardrails + human review.

Đăng YouTube (unlisted/public), dán link vào report.

---

## 11. AI Audit Report và AI Critique

### 11.1 AI Audit Report

**Bắt buộc** nếu dùng AI. Mỗi interaction ghi:

| Trường | Nội dung |
|---|---|
| ID | `AI-001` |
| Tool/Model | Ví dụ ChatGPT/GPT-5, Claude, Gemini, OpenCode |
| Date/time | `2026-12-02 14:30 (UTC+7)` |
| Task | Sinh partition cho login |
| Prompt | Nguyên văn prompt |
| Output | Tóm tắt + link file raw |
| Human review | Đã chấp nhận/sửa/loại, lý do |

Lưu raw output: `ai-audit/raw/AI-001.md`.

**Tuyên bố mẫu:**

```text
Tôi sử dụng AI cho các công việc sau: (1) sinh test case, (2) audit chéo, (3) thiết kế Agent Skill, (4) hỗ trợ viết báo cáo. Mọi kết quả đã được tôi kiểm tra lại với spec và execution thực tế.
```

Nếu không dùng AI:

```text
Tôi không sử dụng bất kỳ trợ giúp AI nào trong bài tập này.
```

**Lưu ý:** Cuộc hội thoại tạo chính file SPEC này cũng phải được ghi vào AI Audit Report (tool, thời gian, prompt, output).

### 11.2 AI Critique (200–300 từ)

Bắt buộc, tập trung:

- AI sai/thiếu/thiên lệch ở đâu? Nêu **ví dụ cụ thể** từ bài (ví dụ: bỏ sót `canceled → delivered`, không kiểm tra role, giả định lockout đúng spec).
- Vì sao AI không bắt được? (prompt quality, model bias happy-path, thiếu source, state space, security depth, spec ambiguity).
- Bài học về cộng tác với AI: AI tạo draft, con người là oracle; cần adversarial thinking, traceability, execution evidence; không tin output chưa kiểm chứng.

**Checklist:** 200–300 từ, có ví dụ, có nguyên nhân, có bài học; không lan man; lưu `reports/AI_Critique.md` + PDF.

---

## 12. Bug reporting

### 12.1 Tiêu chí bug thật

- Tái hiện ≥ 2 lần trên DB sạch.
- Khác biệt rõ giữa expected (spec) và actual.
- Có request/response, screenshot.
- Không phải lỗi môi trường/test data.
- Không trùng issue đã có.

### 12.2 GitHub Issue template

```markdown
## Summary
Mô tả ngắn bug.

## Environment
- SUT commit: 85af3ba...
- Base URL: http://localhost:3000
- Client: Postman/Newman

## Requirement
FR-xx / SEC-xx + trích dẫn spec.

## Preconditions
- DB sạch
- Tài khoản/role
- Order state

## Steps to reproduce
1. ...
2. ...
3. ...

## Expected
...

## Actual
...

## Evidence
- Request/response
- Screenshot
- Newman report link

## Impact
...

## Suggested fix
...
```

**Labels:** `bug`, `api`, `security`, `state-machine`, `P0/P1/P2`.

### 12.3 Bug report Markdown

`reports/Bug_Report.md`:

| Bug ID | Title | API | FR/SEC | Severity | Issue link | Screenshot |
|---|---|---|---|---|---|---|
| BUG-01 | Login khóa sau 2 lần sai | A | FR-02 | High | #12 | `evidence/bugs/bug-01.png` |

---

## 13. Git workflow và bằng chứng

### 13.1 Commit plan

| Bước | Commit message | Artifact |
|---|---|---|
| 1 | `chore: bootstrap HW06 repo and SUT setup` | README, .gitignore, scripts |
| 2 | `docs: select 3 APIs and test strategy` | `reports/api-selection.md`, SPEC |
| 3 | `feat(api-a): AI-generated login test cases` | CSV/Excel, raw AI |
| 4 | `docs(api-a): audit AI login cases` | Audit labels |
| 5 | `feat(api-a): add human extension tests` | 5 extension cases |
| 6 | `test(api-a): execute login suite and capture Newman report` | Report, screenshots |
| 7 | `bugs(api-a): report confirmed login bugs` | GitHub Issues, Bug report |
| 8–12 | Lặp lại cho API B | |
| 13–17 | Lặp lại cho API C | |
| 18 | `ci: add API gate pipeline` | Workflow, green run |
| 19 | `ci: demonstrate failing pipeline run` | Red run |
| 20 | `ci: revert intentional failing assertion` | Revert |
| 21 | `feat(skill): implement AI API test generator` | `agent-skill/` |
| 22 | `docs: final report, AI audit, critique` | Reports |
| 23 | `chore: prepare submission package` | Zip contents |

```bash
git log --oneline --decorate --graph > git-commit-log.txt
```

### 13.2 Bằng chứng bắt buộc

- [ ] Screenshot `X-Student-Id` trong Postman Console.
- [ ] Newman report có hostname `localhost:3000`.
- [ ] Screenshot CI green + link.
- [ ] Screenshot CI red + link.
- [ ] Screenshot từng GitHub Issue.
- [ ] Sơ đồ Agent Skill tự vẽ + attestation.
- [ ] Commit log text.
- [ ] Link repo public.

---

## 14. Báo cáo, Excel và đóng gói

### 14.1 Main report

`reports/HW06_Report.md` + PDF, gồm:

1. Thông tin sinh viên, môi trường, SUT commit.
2. Tóm tắt kết quả (số API, case, pass/fail, bug).
3. API selection + lý do.
4. Phương pháp AI-driven (10 bước).
5. API A: generate → audit → extend → execute → bugs.
6. API B: tương tự.
7. API C: tương tự.
8. Security assessment SEC-01…SEC-07.
9. Schema validation.
10. Postman features.
11. CI/CD.
12. Agent Skill.
13. Bug summary + link Issues.
14. Test summary.
15. Lessons learned.
16. AI Audit appendix.
17. AI Critique.
18. References.
19. Self-assessment table.

### 14.2 Excel

Sheet `TestCases` cột tối thiểu:

```text
TC_ID, API, Pool, FR, SEC, Title, Technique, Priority,
Preconditions, Method, Endpoint, Headers, RequestBody,
ExpectedStatus, ExpectedBody, ExpectedSchema,
ActualStatus, ActualBody, Result, BugID,
Origin, AuditLabel, AuditReason, Notes
```

Sheet `Summary`:

| API | AI generated | Valid | Invalid | Incomplete | Human added | Executed | Passed | Failed | Bugs |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|

Sheet `Bugs`, `Traceability`, `AI_Audit`, `Postman_Features`.

Script `scripts/build-excel.py` đọc `testcases.csv` + `newman-full.json` để điền actual/result.

### 14.3 README

Gồm:

- Giới thiệu bài, SUT, API selection.
- Link repo, report, collection, Newman report, CI runs, Issues.
- Bảng self-assessment:

| No. | Criteria | Grade | Self-Assessed |
|---|---|---:|---:|
| 1 | API 1 — full pipeline | 30 | |
| 2 | API 2 — full pipeline | 30 | |
| 3 | API 3 — full pipeline | 30 | |
| 4 | Agent Skill | 10 | |
| **Total** | | **100** | |

- Test summary: số API, generated, added, executed, passed, failed, bugs.
- Hướng dẫn chạy lại.

### 14.4 Đóng gói

Tên file:

```text
<StudentID>_HW06_AI_API_<SelfAssessedGrade>.zip
# Ví dụ: 25127001_HW06_AI_API_090.zip
```

Nội dung:

- Main report Markdown + PDF.
- AI Audit + AI Critique Markdown + PDF.
- Postman collection + environment + data.
- Newman report HTML (+ JSON).
- Excel test cases + summary.
- CI/CD report + screenshots + links.
- Agent skill diagram + pseudocode + code.
- Bug report + screenshot Issues.
- Git commit log.
- README self-assessment + test summary.
- OpenAPI (optional).
- Supporting materials.

---

## 15. Timeline 10 giờ

| Thời lượng | Công việc | Output |
|---:|---|---|
| 0.5h | Setup SUT, repo, Postman workspace, chốt API | Environment chạy được |
| 1.5h | API A: generate + audit | ≥35 case + audit |
| 1.0h | API A: extend + execute + bugs | 5 case, report, issue |
| 1.5h | API B: generate + audit | ≥35 case + audit |
| 1.0h | API B: extend + execute + bugs | 5 case, report, issue |
| 1.5h | API C: generate + audit | ≥35 case + audit |
| 1.0h | API C: extend + execute + bugs | 5 case, report, issue |
| 1.0h | CI/CD + Postman features + screenshots | Workflow, 2 run |
| 0.5h | Agent Skill + diagram + pseudocode | Skill package |
| 0.5h | Reports, AI audit, critique, Excel, zip | Submission |

> Nếu thiếu thời gian, ưu tiên: bug thật + execution evidence + audit đầy đủ; không hy sinh chất lượng để đủ số lượng.

---

## 16. Acceptance criteria / Definition of Done

### 16.1 Nội dung

- [ ] 3 API đúng Pool A/B/C, không trùng nhóm.
- [ ] ≥35 case AI/API, có audit 100%.
- [ ] ≥5 case human/API, có lý do AI bỏ sót.
- [ ] Tổng ≥120 case, traceability đầy đủ.
- [ ] Cover 100% param partitions, 100% FR-10 transitions, SEC-01…07.
- [ ] Schema validation strict, không nới assertion.
- [ ] Bug thật được báo cáo + GitHub Issues + screenshot.
- [ ] Postman collection chạy được, mọi request có `X-Student-Id`.
- [ ] Newman report HTML + JSON, hostname đúng.
- [ ] CI green + red, có link + screenshot.
- [ ] Agent Skill có diagram tự vẽ + pseudocode + code.
- [ ] AI Audit đầy đủ + AI Critique 200–300 từ.
- [ ] Report Markdown + PDF; Excel; README; commit log; zip đúng tên.

### 16.2 Chất lượng

- [ ] Không có case `INVALID/INCOMPLETE` chưa xử lý.
- [ ] Không có bug báo cáo mà không tái hiện.
- [ ] Không có token/password/secret trong repo.
- [ ] Không copy prompt giữa sinh viên.
- [ ] Sơ đồ không do AI tạo.
- [ ] Số liệu test summary khớp Newman report.

### 16.3 Kiểm tra trước khi nộp

```bash
# 1. DB sạch + server chạy
node scripts/init-db.js
node backend/server.js

# 2. Gate
newman run postman/EShop_HW06.postman_collection.json --folder "00_Gate" \
  -e postman/environments/ci.postman_environment.json \
  --env-var baseUrl=http://localhost:3000 \
  --env-var studentId="$STUDENT_ID"

# 3. Full
newman run postman/EShop_HW06.postman_collection.json \
  -e postman/environments/ci.postman_environment.json \
  --env-var baseUrl=http://localhost:3000 \
  --env-var studentId="$STUDENT_ID" \
  --reporters cli,json,htmlextra \
  --reporter-htmlextra-export newman/newman-full.html

# 4. Kiểm tra zip
unzip -l <StudentID>_HW06_AI_API_<grade>.zip
```

---

## 17. Rủi ro và biện pháp

| Rủi ro | Ảnh hưởng | Biện pháp |
|---|---|---|
| SUT nhiều bug → full suite đỏ | CI không xanh | Tách `00_Gate` (contract) và full suite; giải thích rõ |
| Test lockout làm khóa tài khoản chung | Các test sau fail | Dùng account riêng; reset DB; chạy lockout cuối |
| Stateful test flaky | Kết quả không ổn định | Fixture riêng, reset DB, `--delay-request`, chạy tuần tự |
| Admin password docs không khớp | Login fail | Kiểm tra seed DB, sửa test account |
| OTP 4 số/không hạn | Test SEC-07 fail | Ghi bug; không sửa SUT |
| Postman free quota monitor/mock | Thiếu bằng chứng | Dùng GitHub Actions schedule; screenshot quota |
| AI bịa expected | Bug sai | Audit + đối chiếu spec + execution |
| Trùng API nhóm | Vi phạm quy định | Chốt bảng nhóm trước khi generate |
| Hết thời gian | Thiếu deliverable | Ưu tiên execution + audit + bug |

---

## 18. Thông tin đã chốt và việc còn lại

### 18.1 Đã chốt

| Hạng mục | Giá trị |
|---|---|
| Student ID | `23120372` |
| Họ tên | Phan Trung Tín |
| Lớp | Kiểm thử phần mềm — CQ2023/31 |
| Nhóm | Bài cá nhân; không trùng bộ ba API |
| Repo | https://github.com/tinphan247/-KTPM-2026-HW06-API-Testing.git |
| Base URL | `http://localhost:3000` |
| Agent Skill | OpenCode/Claude skill |
| 3 API | Login, Checkout, Admin Order Status |

### 18.2 Còn lại

1. Self-assessed grade dự kiến (ghi vào tên file zip).
2. AI tool(s) thực tế dùng để ghi AI Audit (ví dụ OpenCode/DeepSeek, ChatGPT, Claude…).
3. Thời điểm bắt đầu thực thi và deadline Moodle.
4. Tài khoản GitHub đã đăng nhập sẵn để push commit/CI hay chưa.

---

## 19. Phụ lục — Prompt template 10 bước

> Cá nhân hóa từng prompt; ghi đầy đủ vào AI Audit. Không dùng nguyên văn cho nhiều sinh viên.

```text
# Bước 1 — Endpoint model
Bạn là senior API test analyst. Chỉ dùng spec sau làm oracle.
API: {method} {path}
FR: {FR}
SEC: {SEC}
Spec: {excerpt}
Hãy trích xuất: auth, role, params, body schema, response schema, error cases.
Không sinh test case. Nếu thiếu, ghi ASSUMPTION.

# Bước 2 — Parameter model
Từ endpoint model trên, lập bảng param: name, type, required, constraint, source.
Không sinh test case.

# Bước 3 — Partitions
Với từng param, liệt kê equivalence classes (valid/invalid) và boundary values.
Ghi lý do và nguồn oracle.

# Bước 4 — State model
Từ FR-10, lập bảng transition: from, to, valid/invalid, điều kiện, expected.
Bao gồm final states và quyền user/admin.

# Bước 5 — Security model
Map SEC-01…SEC-07 tới endpoint. Với mỗi SEC, nêu payload cụ thể và expected.
Không chỉ nói "test SQL injection".

# Bước 6 — Schema
Sinh JSON Schema cho response thành công và lỗi. Ghi field suy luận.

# Bước 7 — Test cases
Sinh ≥35 test case theo template: ID, title, technique, priority, precondition,
request, expected, traceability. Không trùng; cover partitions/state/security/schema.

# Bước 8 — Self-critique
Rà lại bộ case: thiếu gì, sai gì, case nào không kiểm chứng được? Đề xuất bổ sung.

# Bước 9 — Postman
Chuyển case thành Postman requests + test scripts. Dùng biến, không hard-code token.
Mọi request có header X-Student-Id.

# Bước 10 — Review
Kiểm tra chéo với spec: case nào sai oracle, case nào thiếu assertion, case nào trùng.
```

---

**Kết thúc SPEC.**
