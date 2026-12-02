# API Selection — HW06

**Sinh viên:** 23120372 — Phan Trung Tín  
**Lớp:** Kiểm thử phần mềm — CQ2023/31  
**Hình thức:** Bài cá nhân; không trùng bộ ba API với thành viên khác.

| Pool | API | FR | Lý do chọn | Security/state focus |
|---|---|---|---|---|
| A | `POST /api/login` | FR-02 | Có lockout state machine, JWT, nguy cơ lộ dữ liệu nhạy cảm, SQLi, schema user | SEC-01, SEC-02, SEC-05 |
| B | `POST /api/checkout` | FR-08 | Kiểm tra server-side total, cart, order creation, coupon, IDOR | SEC-02, SEC-05 |
| C | `PUT /api/admin/orders/:id/status` | FR-18, FR-10 | State machine 5 trạng thái, role admin, final states, transition sai | SEC-03, FR-10 |

## Luồng tích hợp

```text
Login admin/user
      ↓
Checkout tạo order (pending)
      ↓
Admin chuyển trạng thái: pending → confirmed → shipping → delivered
      ↓
Kiểm tra state persistence + final states
```

## Ghi chú

- Base URL: `http://localhost:3000`.
- SUT commit: `85af3ba875c88283615e22cb108f13e2fccaf0e9`.
- Oracle chính: `README.md` của SUT (FR-01…FR-24, SEC-01…SEC-07) + `api_specification.md`.
- Các bug trong `SPEC.md` mục 7.4 là giả thuyết, chỉ báo cáo sau khi tái hiện.
