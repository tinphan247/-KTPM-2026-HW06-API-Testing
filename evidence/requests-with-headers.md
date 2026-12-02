# Request header audit

- Executed requests: **33**
- Requests with `X-Student-Id`: **33**
- Requests missing `X-Student-Id`: **0**
- Requests not targeting localhost/127.0.0.1: **0**

| # | Request | Method | Path | X-Student-Id | Auth | Status |
|---|---|---|---|---|---|---|
| 1 | G01 Login Admin | POST | `/api/login` | `23120372` | (none) | 200 |
| 2 | G02 Login User | POST | `/api/login` | `23120372` | (none) | 200 |
| 3 | G03 Get Products | GET | `/api/products` | `23120372` | (none) | 200 |
| 4 | G04 Checkout | POST | `/api/checkout` | `23120372` | Bearer … | 200 |
| 5 | G05 Admin Confirm Order | PUT | `/api/admin/orders/2/status` | `23120372` | Bearer … | 200 |
| 6 | G06 Verify Order Status | GET | `/api/orders/2` | `23120372` | (none) | 200 |
| 7 | L00 Register lockout account | POST | `/api/register` | `23120372` | (none) | 200 |
| 8 | L01 Login valid | POST | `/api/login` | `23120372` | (none) | 200 |
| 9 | L02 Login wrong password | POST | `/api/login` | `23120372` | (none) | 401 |
| 10 | L03 Login unknown email | POST | `/api/login` | `23120372` | (none) | 401 |
| 11 | L04 Login SQL injection | POST | `/api/login` | `23120372` | (none) | 401 |
| 12 | L05 Login missing password | POST | `/api/login` | `23120372` | (none) | 401 |
| 13 | C01 Checkout without token | POST | `/api/checkout` | `23120372` | (none) | 401 |
| 14 | C02 Checkout valid | POST | `/api/checkout` | `23120372` | Bearer … | 200 |
| 15 | C03 Checkout negative total | POST | `/api/checkout` | `23120372` | Bearer … | 200 |
| 16 | C04 Checkout empty cart | POST | `/api/checkout` | `23120372` | Bearer … | 200 |
| 17 | C00 Add 1,000,000 item to cart | POST | `/api/cart` | `23120372` | Bearer … | 200 |
| 18 | C05 Checkout with tampered total | POST | `/api/checkout` | `23120372` | Bearer … | 200 |
| 19 | C05b Order total must be recalculated from cart | GET | `/api/orders/6` | `23120372` | (none) | 200 |
| 20 | C06 Cart must be cleared after checkout | GET | `/api/cart` | `23120372` | Bearer … | 200 |
| 21 | A00 Setup canceled order | POST | `/api/checkout` | `23120372` | Bearer … | 200 |
| 22 | A00b Cancel order | PUT | `/api/admin/orders/7/status` | `23120372` | Bearer … | 200 |
| 23 | A01 User token forbidden | PUT | `/api/admin/orders/3/status` | `23120372` | Bearer … | 200 |
| 24 | A02 Canceled to delivered | PUT | `/api/admin/orders/7/status` | `23120372` | Bearer … | 200 |
| 25 | S00 Register escalation user | POST | `/api/register` | `23120372` | (none) | 200 |
| 26 | S00b Login escalation user | POST | `/api/login` | `23120372` | (none) | 200 |
| 27 | S00c Create escalation order | POST | `/api/checkout` | `23120372` | Bearer … | 200 |
| 28 | S01 Try to become admin via profile | PUT | `/api/users/me` | `23120372` | Bearer … | 200 |
| 29 | S01b Verify role was not changed | GET | `/api/users/me` | `23120372` | Bearer … | 200 |
| 30 | S02 Re-login escalation user after profile update | POST | `/api/login` | `23120372` | (none) | 200 |
| 31 | S03 Escalated token must not access admin API | PUT | `/api/admin/orders/8/status` | `23120372` | Bearer … | 200 |
| 32 | S04 IDOR: anonymous read order | GET | `/api/orders/2` | `23120372` | (none) | 200 |
| 33 | K01 Login must not leak password/reset_token | POST | `/api/login` | `23120372` | (none) | 200 |
