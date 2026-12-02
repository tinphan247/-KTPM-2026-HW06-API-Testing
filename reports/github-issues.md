# GitHub Issue drafts

Tạo 10 issue trong repo `tinphan247/-KTPM-2026-HW06-API-Testing` với nội dung dưới đây.
Sau khi tạo, dán link issue vào cột **Issue link** của sheet `Bugs` trong `testcases/HW06_TestCases.xlsx`
và vào `reports/Bug_Report.md`.

**Labels gợi ý:** `bug`, `security`, `api`, `P0`/`P1`/`P2`

---

## Issue 1 — [SEC-01] Login response leaks password and reset_token

**Labels:** `bug`, `security`, `P0`
**API:** `POST /api/login`

### Summary
Response `user` object includes the plaintext `password` and `reset_token`.

### Steps to reproduce
1. `POST /api/login` with `{"email":"test@eshop.com","password":"Test1234!"}`.
2. Inspect `response.user`.

### Expected
Only `id`, `name`, `email`, `role`, `shipping_address`, `phone`.

### Actual
```json
{"user":{"id":2,"email":"test@eshop.com","password":"Test1234!","reset_token":null}}
```

### Evidence
`newman/newman-full.html` → `50_Known_Bugs / K01`.

---

## Issue 2 — [FR-08] Checkout accepts negative total_amount

**Labels:** `bug`, `api`, `P1`
**API:** `POST /api/checkout`

### Summary
`total_amount = -1000` returns `200 OK` and creates an order.

### Steps
1. Login as user.
2. `POST /api/checkout` with `{"total_amount":-1000,"shipping_address":"123 Le Loi"}`.

### Expected
`400 Bad Request`.

### Actual
```json
{"message":"Checkout successful","orderId":4}
```

### Evidence
`newman/newman-full.html` → `20_Checkout / C03`.

---

## Issue 3 — [FR-08] Checkout accepts an empty cart

**Labels:** `bug`, `api`, `P1`
**API:** `POST /api/checkout`

### Summary
Checkout succeeds when the cart has no items.

### Steps
1. Ensure cart is empty.
2. `POST /api/checkout` with `{"total_amount":100000,"shipping_address":"123 Le Loi"}`.

### Expected
`400 Bad Request`.

### Actual
```json
{"message":"Checkout successful","orderId":5}
```

### Evidence
`newman/newman-full.html` → `20_Checkout / C04`.

---

## Issue 4 — [FR-08] Server trusts client-supplied total_amount

**Labels:** `bug`, `security`, `P0`
**API:** `POST /api/checkout`

### Summary
A 1,000,000 VND cart can be checked out with `total_amount = 1`.

### Steps
1. `POST /api/cart` with item price 1,000,000.
2. `POST /api/checkout` with `{"total_amount":1,...}`.
3. `GET /api/orders/{orderId}`.

### Expected
Order total is recalculated server-side (1,000,000) or request rejected.

### Actual
```json
{"id":6,"total_amount":1,"status":"pending"}
```

### Evidence
`newman/newman-full.html` → `20_Checkout / C05b`.

---

## Issue 5 — [FR-08] Cart is not cleared after successful checkout

**Labels:** `bug`, `api`, `P2`
**API:** `POST /api/checkout` → `GET /api/cart`

### Summary
After checkout, `GET /api/cart` still returns the purchased items.

### Steps
1. Add an item, checkout.
2. `GET /api/cart`.

### Expected
`[]`.

### Actual
```json
[{"id":1,"name":"iPhone 15 Pro Max","price":1000000,"quantity":1}]
```

### Evidence
`newman/newman-full.html` → `20_Checkout / C06`.

---

## Issue 6 — [SEC-03] Admin order-status endpoint has no role check

**Labels:** `bug`, `security`, `P0`
**API:** `PUT /api/admin/orders/:id/status`

### Summary
A normal user token can update any order status.

### Steps
1. Login as `test@eshop.com`.
2. `PUT /api/admin/orders/3/status` with `{"status":"confirmed"}` and the user token.

### Expected
`403 Forbidden`.

### Actual
```json
{"message":"Order status updated"}
```

### Evidence
`newman/newman-full.html` → `30_Admin_Order_Status / A01` and `40_Security_Chains / S03`.

---

## Issue 7 — [FR-10] Canceled order can transition to delivered

**Labels:** `bug`, `api`, `P1`
**API:** `PUT /api/admin/orders/:id/status`

### Summary
`canceled → delivered` is accepted although `canceled` is a final state.

### Steps
1. Create order, set `canceled`.
2. `PUT .../status` with `{"status":"delivered"}`.

### Expected
`400 Bad Request`.

### Actual
`200 OK`, order becomes `delivered`.

### Evidence
`newman/newman-full.html` → `30_Admin_Order_Status / A02`.

---

## Issue 8 — [SEC-06] Role escalation via PUT /api/users/me

**Labels:** `bug`, `security`, `P0`
**API:** `PUT /api/users/me`

### Summary
A user can set `role = "admin"` on their own profile, then use admin APIs.

### Steps
1. Login as user.
2. `PUT /api/users/me` with `{"role":"admin",...}`.
3. `GET /api/users/me` → role is `admin`.
4. Call admin API with the re-issued token.

### Expected
`role` is ignored or rejected; role remains `user`.

### Actual
`role = "admin"`; admin API returns `200`.

### Evidence
`newman/newman-full.html` → `40_Security_Chains / S01b`, `S03`.

---

## Issue 9 — [SEC-02] IDOR: GET /api/orders/:id has no authentication

**Labels:** `bug`, `security`, `P0`
**API:** `GET /api/orders/:id`

### Summary
Anyone can read any order without a token.

### Steps
1. `GET /api/orders/2` with no `Authorization` header.

### Expected
`401` / `403`.

### Actual
`200 OK` with full order data.

### Evidence
`newman/newman-full.html` → `40_Security_Chains / S04`.

---

## Issue 10 — [FR-02] Login lockout triggers after 2 attempts and lasts 180s

**Labels:** `bug`, `api`, `P1`
**API:** `POST /api/login`

### Summary
`login_attempts` grows by 2 per failure, lock starts after the 2nd failure, and lasts 180s instead of 30s.

### Steps
1. Register a fresh user.
2. Send 3 wrong passwords.
3. Inspect `login_attempts` and `locked_until`.

### Expected
Lock after the 3rd failure for 30 seconds; counter +1 per failure.

### Actual
Lock after the 2nd failure for 180 seconds; counter jumps 0 → 2 → 4.

### Evidence
`eshop-sut/backend/server.js:54` (`+ 2`) and `:57` (`180000`); probe output in `reports/Bug_Report.md#bug-10`.

---

## Sau khi tạo issue

```bash
# Kiểm tra danh sách issue
gh issue list --repo tinphan247/-KTPM-2026-HW06-API-Testing
```
