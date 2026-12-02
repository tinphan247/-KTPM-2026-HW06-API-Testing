---
name: eshop-api-test-generator
description: Generate API test cases, a Postman collection, a Markdown test plan and a traceability/audit checklist for the EShop SUT from an API specification and requirements. Use when the user asks to generate, extend, or audit API tests for EShop endpoints such as login, checkout, or admin order status.
---

# EShop API Test Generator

## Khi nào dùng

Dùng skill này khi cần:

- Sinh test case cho một API của EShop từ `api_specification.md` + `README.md`.
- Mở rộng bộ test hiện có theo domain partitioning, state transition, security, schema.
- Tạo Postman collection nháp để con người audit và chạy Newman.
- Tạo traceability FR/SEC → TC và checklist audit.

**Không dùng** skill này để tự động khẳng định bug hoặc tự động pass/fail. Mọi case sinh ra ở trạng thái `PENDING`; con người phải audit và chạy thật.

## Input

| Input | Bắt buộc | Mô tả |
|---|---|---|
| `--api` | Có | Ví dụ `"POST /api/login"` |
| `--model` | Không | Mặc định `agent-skill/models/eshop.json` |
| `--spec` | Không | Đường dẫn `api_specification.md` của SUT |
| `--requirements` | Không | Đường dẫn `README.md` của SUT |
| `--out` | Không | Thư mục output, mặc định `out/` |
| `--format` | Không | `csv,md,postman` |
| `--min-cases` | Không | Mặc định 35 |

## Quy trình 10 bước

1. **Đọc spec** — trích endpoint, auth, body, response, lỗi.
2. **Đọc requirements** — map FR/SEC, đặc biệt FR-02, FR-08, FR-10, SEC-01…07.
3. **Xây parameter model** — type, required, constraint, partition.
4. **Xây state model** — trạng thái, transition hợp lệ/không hợp lệ, final state.
5. **Xây threat model** — SQLi, XSS, IDOR, role escalation, mass assignment, JWT, OTP.
6. **Xây schema model** — required/type/enum, field nhạy cảm.
7. **Sinh case** — partition + boundary + state + security + schema + error guessing.
8. **Deduplicate/prioritize** — P0 security/state, P1 core, P2 edge.
9. **Emit** — CSV, Markdown, Postman.
10. **Human gate** — dán nhãn `VALID/INVALID/INCOMPLETE`, sửa, chạy Newman.

## Chạy

```bash
# Liệt kê API
python agent-skill/generator.py --list-apis

# Sinh cho login
python agent-skill/generator.py \
  --api "POST /api/login" \
  --spec ../eshop-sut/api_specification.md \
  --requirements ../eshop-sut/README.md \
  --out agent-skill/out/login \
  --format csv,md,postman

# Sinh cho admin order status
python agent-skill/generator.py \
  --api "PUT /api/admin/orders/:id/status" \
  --out agent-skill/out/admin
```

## Output

```text
out/<api>/
├── testcases.csv              # đầy đủ cột traceability/audit
├── testcases.md               # bảng review nhanh
└── postman_collection.json    # collection nháp, có X-Student-Id
```

## Guardrails

- Không bịa endpoint/field ngoài spec; nếu thiếu, ghi `ASSUMPTION` trong `Notes`.
- Không tự đánh dấu `PASS/FAIL`; `AuditLabel` mặc định là `PENDING`.
- Không ghi token/password vào output.
- Không coi model là oracle tuyệt đối: expected status phải được con người đối chiếu README/spec.
- Không chạy execute nếu chưa có `baseUrl` và tài khoản test.
- Không tự động tạo bug report từ case fail; phải tái hiện thủ công.

## Giới hạn

- Model hiện được curate cho 3 API của HW06; muốn dùng cho endpoint khác phải bổ sung model.
- Generator không parse toàn bộ Markdown tự do; parser chỉ kiểm tra endpoint có trong spec.
- Các case stateful cần fixture (`orderId` theo trạng thái) trước khi chạy.
- Expected status của vài case biên có thể sai so với implementation; audit là bắt buộc.

## Liên kết

- `pseudocode.md` — thiết kế chi tiết.
- `models/eshop.json` — domain model.
- `../SPEC.md` — kế hoạch HW06.
