# Execution Report — Postman / Newman

**Sinh viên:** 23120372 — Phan Trung Tín  
**Ngày chạy:** 2026-12-02  
**Môi trường:** Windows, Node 25.1.0, npm 11.7.0, Newman 6.2.3, newman-reporter-htmlextra 1.23.1  
**SUT:** EShop backend tại `http://localhost:3000`  
**Commit SUT:** `85af3ba875c88283615e22cb108f13e2fccaf0e9`  
**Database:** seed lại bằng `node scripts/init-db.js` trước mỗi lần chạy.

## 1. Kết quả tổng hợp

| Lần chạy | Folder | Requests | Assertions | Failed | Kết luận |
|---|---|---|---:|---:|---:|---|
| Gate | `00_Gate` | 6 | 14 | 0 | **PASS** |
| Data-driven login | `DD Login` × 4 rows | 4 | 7 | 0 | **PASS** |
| Full | tất cả | 33 | 51 | 11 | **FAIL có chủ đích** — lộ 10 bug |

- Gate pass chứng minh: server chạy, seed đúng, login admin/user, checkout, đổi trạng thái, đọc order đều hoạt động.
- Full fail chứng minh: các assertion bảo mật/nghiệp vụ phát hiện lỗi thật, không phải lỗi hạ tầng.

## 2. Bằng chứng

| Bằng chứng | Đường dẫn |
|---|---|
| Newman HTML (gate) | `newman/newman-gate.html` |
| Newman JSON (gate) | `newman/newman-gate.json` |
| Newman HTML (full) | `newman/newman-full.html` |
| Newman JSON (full) | `newman/newman-full.json` |
| Danh sách request + `X-Student-Id` | `evidence/requests-with-headers.md` |
| Request/response của case fail | `reports/newman-failures.md`, `evidence/newman-failures.json` |
| Bug report | `reports/Bug_Report.md` |

## 3. Kiểm chứng header `X-Student-Id`

Script `scripts/build_header_evidence.py` đọc report và xác nhận:

```text
Executed requests: 33
Requests with X-Student-Id: 33
Requests missing X-Student-Id: 0
Requests not targeting localhost/127.0.0.1: 0
```

Mọi request đều có header `X-Student-Id: 23120372`; host chỉ là `localhost:3000`.

## 4. Các case fail (11 assertion / 10 request)

| # | Request | Assertion | Expected | Actual | Bug |
|---|---|---|---|---|---|
| 1 | C03 Checkout negative total | `status 400` | 400 | 200 | BUG-02 |
| 2 | C04 Checkout empty cart | `status 400` | 400 | 200 | BUG-03 |
| 3 | C05b Order total recalculated | total = 1,000,000 | 1,000,000 | 1 | BUG-04 |
| 4 | C06 Cart cleared | cart empty | `[]` | 1 item | BUG-05 |
| 5 | A01 User token forbidden | `status 403` | 403 | 200 | BUG-06 |
| 6 | A02 Canceled → delivered | `status 400` | 400 | 200 | BUG-07 |
| 7 | S01b Role unchanged | role = `user` | `user` | `admin` | BUG-08 |
| 8 | S03 Escalated token forbidden | `status 403` | 403 | 200 | BUG-06/08 |
| 9 | S04 IDOR anonymous read | 401/403 | 401/403 | 200 | BUG-09 |
| 10 | K01 No password leak | no `password` | absent | present | BUG-01 |
| 11 | K01 No reset_token leak | no `reset_token` | absent | present | BUG-01 |

BUG-10 (lockout) được xác minh bằng probe riêng; xem `reports/Bug_Report.md#bug-10`.

## 5. Lệnh tái hiện

```bash
# Cài đặt
npm install --prefix eshop-sut/backend
node scripts/init-db.js

# Chạy server (terminal riêng)
node eshop-sut/backend/server.js

# Gate — phải PASS
newman run postman/EShop_HW06.postman_collection.json --folder "00_Gate" \
  -e postman/environments/local.postman_environment.json \
  --env-var baseUrl=http://localhost:3000 \
  --env-var studentId=23120372 \
  --reporters cli,json,htmlextra \
  --reporter-json-export newman/newman-gate.json \
  --reporter-htmlextra-export newman/newman-gate.html

# Full — FAIL có chủ đích
newman run postman/EShop_HW06.postman_collection.json \
  -e postman/environments/local.postman_environment.json \
  --env-var baseUrl=http://localhost:3000 \
  --env-var studentId=23120372 \
  --reporters cli,json,htmlextra \
  --reporter-json-export newman/newman-full.json \
  --reporter-htmlextra-export newman/newman-full.html

# Trích bằng chứng
python scripts/extract_newman_failures.py
python scripts/build_header_evidence.py
```

## 6. Screenshot cần chụp khi nộp

Đã lưu trong `evidence/screenshots/`:

- [x] Newman HTML report gate — `newman-gate.jpg` (6 request, 0 failed).
- [x] Newman HTML report full — `newman-full.jpg` (33 request, 11 failed).
- [x] GitHub Actions run xanh — `ci-green.jpg`.
- [x] GitHub Actions run đỏ có chủ đích — `ci-red.jpg`.
- [x] Postman collection mở trong app, thấy header `X-Student-Id` — `postman-ui.png`.
- [x] Terminal gate run — `terminal-gate.png`.

## 7. Probe bổ sung (ngoài Newman)

| Probe | Input | Kết quả | Kết luận |
|---|---|---|---|
| EXT-L04 | Login `TEST@ESHOP.COM` | `401` | Email so khớp phân biệt hoa/thường |
| EXT-A04 | `PUT /api/admin/orders/999999/status` | `404 Order not found` | Error handling đúng |
| EXT-A05 | Hai admin đổi trạng thái đồng thời (`scripts/probe_ext_a05.py`) | Cả 2 worker đều trả `200` (`evidence/ext-a05-concurrency.md`) | Phát hiện TOCTOU race condition |
| BUG-10 | 3 lần sai liên tiếp + đọc DB | Khóa sau lần 2, 180s, counter +2 | Đã xác minh |

Ghi chú môi trường: tài khoản admin seed dùng mật khẩu `Admin123!` (theo `README.md`);
`setup_guide.md` ghi `admin123` là tài liệu cũ, không dùng được.

## 8. Nhận xét

- Gate suite giữ vai trò smoke/contract: nếu gate đỏ thì lỗi do môi trường, không phải do SUT.
- Full suite là nơi đặt kỳ vọng theo đặc tả; 11 assertion fail tương ứng 10 bug đã được xác minh thủ công.
- Không có request nào thiếu `X-Student-Id`, đáp ứng yêu cầu định danh bài làm.
