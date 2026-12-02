# Bug Report — EShop API (HW06)

**Sinh viên:** 23120372 — Phan Trung Tín  
**Lớp:** Kiểm thử phần mềm — CQ2023/31  
**SUT:** EShop — `http://localhost:3000`  
**SUT commit:** `85af3ba875c88283615e22cb108f13e2fccaf0e9`  
**Ngày chạy:** 2026-12-02  
**Công cụ:** Postman 11 / Newman 6.2.3 / htmlextra 1.23.1

> Mọi bug dưới đây đã được tái hiện **hai lần** bằng Newman trên database seed lại từ đầu.  
> Bằng chứng gốc: `newman/newman-full.json`, `newman/newman-full.html`, `evidence/newman-failures.json`.

## Tổng hợp

| ID | Bug | API | FR/SEC | Severity | Newman case |
|---|---|---|---|---|---|
| BUG-01 | Login trả về `password` và `reset_token` | POST /api/login | SEC-01 | Critical | K01 |
| BUG-02 | Checkout chấp nhận `total_amount` âm | POST /api/checkout | FR-08 | High | C03 |
| BUG-03 | Checkout chấp nhận giỏ hàng rỗng | POST /api/checkout | FR-08 | High | C04 |
| BUG-04 | Server tin `total_amount` do client gửi | POST /api/checkout | FR-08 | Critical | C05b |
| BUG-05 | Giỏ hàng không được xóa sau checkout | POST /api/checkout | FR-08 | Medium | C06 |
| BUG-06 | API admin không kiểm tra role | PUT /api/admin/orders/:id/status | SEC-03 | Critical | A01, S03 |
| BUG-07 | Cho phép chuyển `canceled → delivered` | PUT /api/admin/orders/:id/status | FR-10 | High | A02 |
| BUG-08 | Leo thang role qua `PUT /api/users/me` | PUT /api/users/me | SEC-06 / SEC-03 | Critical | S01b, S03 |
| BUG-09 | IDOR: đọc order không cần đăng nhập | GET /api/orders/:id | SEC-02 | High | S04 |
| BUG-10 | Lockout sai ngưỡng, sai bộ đếm, sai thời lượng | POST /api/login | FR-02 | High | Lockout probe |

---

## BUG-01 — Login trả về mật khẩu và reset token

| Trường | Nội dung |
|---|---|
| **Severity** | Critical |
| **Priority** | P0 |
| **API** | `POST /api/login` |
| **Requirement** | SEC-01 (không lộ dữ liệu nhạy cảm) |
| **Preconditions** | Tài khoản `test@eshop.com` tồn tại |

**Steps**

1. Gửi `POST /api/login` với body `{"email":"test@eshop.com","password":"Test1234!"}`.
2. Đọc object `user` trong response.

**Expected:** `user` chỉ chứa `id`, `name`, `email`, `role`, `shipping_address`, `phone`.

**Actual:** `user` chứa cả `password` (plaintext) và `reset_token`.

**Evidence**

```json
{
  "message": "Login successful",
  "user": {
    "id": 2,
    "email": "test@eshop.com",
    "password": "Test1234!",
    "role": "user",
    "reset_token": null
  }
}
```

**Impact:** Lộ mật khẩu plaintext cho bất kỳ ai đăng nhập thành công, kể cả qua XSS/log; vi phạm SEC-01.

**Suggested fix:** Dùng `SELECT id, name, email, role, shipping_address, phone` và không trả `password`/`reset_token`.

---

## BUG-02 — Checkout chấp nhận tổng tiền âm

| Trường | Nội dung |
|---|---|
| **Severity** | High |
| **Priority** | P1 |
| **API** | `POST /api/checkout` |
| **Requirement** | FR-08 |
| **Preconditions** | Đã đăng nhập user |

**Steps**

1. Gửi `POST /api/checkout` với `total_amount = -1000`.
2. Quan sát status và order được tạo.

**Expected:** `400 Bad Request` (tổng tiền phải > 0).

**Actual:** `200 OK`, tạo order với `total_amount = -1000`.

**Evidence**

```json
{"message":"Checkout successful","orderId":4}
```

**Impact:** Tạo đơn âm tiền, sai lệch kế toán; có thể bị lợi dụng để hoàn tiền/ghi nợ.

**Suggested fix:** Validate `typeof total_amount === "number" && Number.isFinite(total_amount) && total_amount > 0`.

---

## BUG-03 — Checkout chấp nhận giỏ hàng rỗng

| Trường | Nội dung |
|---|---|
| **Severity** | High |
| **Priority** | P1 |
| **API** | `POST /api/checkout` |
| **Requirement** | FR-08 |
| **Preconditions** | Giỏ hàng rỗng |

**Steps**

1. Xóa/không thêm sản phẩm vào giỏ.
2. Gửi `POST /api/checkout` với `total_amount = 100000`.

**Expected:** `400 Bad Request` — không thể đặt hàng khi giỏ rỗng.

**Actual:** `200 OK`, tạo order rỗng.

**Evidence**

```json
{"message":"Checkout successful","orderId":5}
```

**Impact:** Tạo đơn hàng không có sản phẩm, làm sai lệch đơn và tồn kho.

**Suggested fix:** Kiểm tra `cart.length > 0` trước khi tạo order.

---

## BUG-04 — Server tin `total_amount` do client gửi

| Trường | Nội dung |
|---|---|
| **Severity** | Critical |
| **Priority** | P0 |
| **API** | `POST /api/checkout` |
| **Requirement** | FR-08 |
| **Preconditions** | Giỏ có iPhone 15 Pro Max giá 1.000.000 |

**Steps**

1. Thêm sản phẩm giá 1.000.000 vào giỏ.
2. Gửi checkout với `total_amount = 1`.
3. Đọc order vừa tạo.

**Expected:** Server tự tính lại tổng từ giỏ; order phải là 1.000.000 (hoặc trả 400 nếu client gửi sai).

**Actual:** Order lưu `total_amount = 1`.

**Evidence**

```json
{"id":6,"user_id":2,"total_amount":1,"status":"pending", ...}
```

**Impact:** Người dùng có thể mua hàng với giá tùy ý — lỗ hổng gian lận thương mại điện tử nghiêm trọng.

**Suggested fix:** Bỏ `total_amount` khỏi input; tính tổng từ `cart_items` ở server.

---

## BUG-05 — Giỏ hàng không được xóa sau checkout

| Trường | Nội dung |
|---|---|
| **Severity** | Medium |
| **Priority** | P2 |
| **API** | `POST /api/checkout` |
| **Requirement** | FR-08 |
| **Preconditions** | Giỏ có 1 sản phẩm |

**Steps**

1. Checkout thành công.
2. Gọi `GET /api/cart`.

**Expected:** Giỏ rỗng.

**Actual:** Vẫn còn `iPhone 15 Pro Max`, số lượng 1.

**Evidence**

```json
[{"id":1,"name":"iPhone 15 Pro Max","price":1000000,"quantity":1}]
```

**Impact:** Người dùng có thể checkout lặp lại cùng giỏ, tạo đơn trùng.

**Suggested fix:** Xóa `cart_items` của user trong cùng transaction với tạo order.

---

## BUG-06 — API admin không kiểm tra role

| Trường | Nội dung |
|---|---|
| **Severity** | Critical |
| **Priority** | P0 |
| **API** | `PUT /api/admin/orders/:id/status` |
| **Requirement** | SEC-03 |
| **Preconditions** | Token của user thường |

**Steps**

1. Đăng nhập user thường, lấy token.
2. Gửi `PUT /api/admin/orders/3/status` với `{"status":"confirmed"}` và Bearer token user.

**Expected:** `403 Forbidden`.

**Actual:** `200 OK` — order bị đổi trạng thái.

**Evidence**

```json
{"message":"Order status updated"}
```

**Impact:** Mọi user đều thao tác được đơn của người khác; phá vỡ phân quyền admin.

**Suggested fix:** Middleware `requireRole("admin")` sau `authenticateToken`.

---

## BUG-07 — Cho phép chuyển `canceled → delivered`

| Trường | Nội dung |
|---|---|
| **Severity** | High |
| **Priority** | P1 |
| **API** | `PUT /api/admin/orders/:id/status` |
| **Requirement** | FR-10 |
| **Preconditions** | Order đang `canceled` |

**Steps**

1. Tạo order, chuyển `pending → canceled`.
2. Gửi `{"status":"delivered"}`.

**Expected:** `400 Bad Request` — `canceled` là trạng thái cuối.

**Actual:** `200 OK`, order thành `delivered`.

**Evidence**

```json
{"message":"Order status updated"}
```

**Impact:** Đơn đã hủy vẫn bị giao, sai luồng nghiệp vụ và tồn kho.

**Suggested fix:** Bảng transition tường minh; từ chối mọi transition từ `delivered`/`canceled`.

---

## BUG-08 — Leo thang role qua `PUT /api/users/me`

| Trường | Nội dung |
|---|---|
| **Severity** | Critical |
| **Priority** | P0 |
| **API** | `PUT /api/users/me` (chain tới admin API) |
| **Requirement** | SEC-06, SEC-03 |
| **Preconditions** | Token user thường |

**Steps**

1. Gửi `PUT /api/users/me` với `{"role":"admin", ...}`.
2. Gọi `GET /api/users/me` để kiểm tra role.
3. Dùng token mới đổi status đơn qua API admin.

**Expected:** `role` bị bỏ qua hoặc trả 400; role vẫn `user`.

**Actual:** Role thành `admin`; token mới truy cập được API admin.

**Evidence**

```json
{"id":4,"email":"escalation...@eshop.test","role":"admin","password":"Test1234!", ...}
```

**Impact:** Bất kỳ user nào tự nâng quyền admin — chiếm toàn bộ hệ thống.

**Suggested fix:** Whitelist field cập nhật (`name`, `phone`, `shipping_address`); không bao giờ nhận `role`.

---

## BUG-09 — IDOR: đọc order không cần đăng nhập

| Trường | Nội dung |
|---|---|
| **Severity** | High |
| **Priority** | P0 |
| **API** | `GET /api/orders/:id` |
| **Requirement** | SEC-02 |
| **Preconditions** | Order id tồn tại |

**Steps**

1. Không gửi Authorization.
2. Gọi `GET /api/orders/2`.

**Expected:** `401 Unauthorized` hoặc `403`.

**Actual:** `200 OK`, trả đầy đủ order của user khác.

**Evidence**

```json
{"id":2,"user_id":2,"total_amount":100000,"status":"confirmed","shipping_address":"123 Le Loi, Q1, TP.HCM", ...}
```

**Impact:** Lộ địa chỉ, tổng tiền, trạng thái đơn của mọi khách hàng.

**Suggested fix:** Bắt buộc `authenticateToken`; kiểm tra `order.user_id === req.user.id` hoặc role admin.

---

## BUG-10 — Lockout sai ngưỡng, sai bộ đếm, sai thời lượng

| Trường | Nội dung |
|---|---|
| **Severity** | High |
| **Priority** | P1 |
| **API** | `POST /api/login` |
| **Requirement** | FR-02 |
| **Preconditions** | Tài khoản mới, chưa có attempt nào |

**Steps**

1. Đăng ký tài khoản mới.
2. Gửi sai mật khẩu liên tiếp, ghi lại status từng lần.
3. Đọc `login_attempts` / `locked_until` trong DB.

**Expected (FR-02):** Sai 3 lần mới khóa 30 giây; mỗi lần sai tăng đúng 1.

**Actual:**

- Lần sai #1: `401`, `login_attempts = 2`.
- Lần sai #2: `401` nhưng đã đặt `locked_until`.
- Lần sai #3: `403` (đã khóa).
- `locked_until − now ≈ 180 giây`.

**Evidence**

```text
wrong#1 401 {"error":"Invalid email or password"}
wrong#2 401 {"error":"Invalid email or password"}
wrong#3 403 {"error":"Tài khoản đã bị khóa. Vui lòng thử lại sau."}
DB: login_attempts = 4, locked_until = 2026-12-02T09:07:20.623Z (now 09:04:26Z)
```

Nguồn: `eshop-sut/backend/server.js` dòng 54 (`user.login_attempts + 2`) và dòng 57 (`180000` ms).

**Impact:** Khóa tài khoản quá sớm (2 lần) và quá lâu (180s thay vì 30s) → từ chối dịch vụ, trái đặc tả.

**Suggested fix:** `newAttempts = user.login_attempts + 1`; khóa khi `>= 3`; dùng `30 * 1000` ms.

---

## Cách tái hiện tự động

```bash
# 1. Reset DB
node scripts/init-db.js

# 2. Chạy gate (phải xanh)
newman run postman/EShop_HW06.postman_collection.json --folder "00_Gate" \
  -e postman/environments/local.postman_environment.json \
  --env-var baseUrl=http://localhost:3000 --env-var studentId=23120372 \
  --reporters cli

# 3. Chạy full suite (đỏ có chủ đích — lộ bug)
newman run postman/EShop_HW06.postman_collection.json \
  -e postman/environments/local.postman_environment.json \
  --env-var baseUrl=http://localhost:3000 --env-var studentId=23120372 \
  --reporters cli,json,htmlextra \
  --reporter-json-export newman/newman-full.json \
  --reporter-htmlextra-export newman/newman-full.html

# 4. Trích bằng chứng
python scripts/extract_newman_failures.py
python scripts/build_header_evidence.py
```

## Ghi chú

- BUG-01…BUG-09 có screenshot/HTML report trong `newman/newman-full.html`.
- BUG-10 được xác minh bằng probe riêng + đọc source; log tóm tắt nằm trong mục trên.
- Các issue GitHub tương ứng nằm trong `reports/github-issues.md`.
