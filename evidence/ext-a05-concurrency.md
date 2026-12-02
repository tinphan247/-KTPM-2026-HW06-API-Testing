# EXT-A05 Concurrency Probe Evidence

- **Order ID:** `1` (created as `pending`)
- **Header:** `X-Student-Id: 23120372`
- **Concurrent calls:** 2x `PUT /api/admin/orders/1/status` with `{"status": "confirmed"}`
- **Worker 1:** `200` — `{"message": "Order status updated"}`
- **Worker 2:** `200` — `{"message": "Order status updated"}`
- **Final order state:** `confirmed`
- **Verdict:** **FAIL (TOCTOU race: both returned 200)**
