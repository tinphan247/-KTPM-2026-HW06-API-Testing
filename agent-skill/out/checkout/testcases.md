# Generated test cases — POST /api/checkout

Total: **35** cases. All cases are `PENDING` until human audit.

| TC_ID | Title | Technique | Priority | Expected |
|---|---|---|---|---|
| B-CHECKOUT-001 | total_amount = valid amount | EP | P1 | 200 |
| B-CHECKOUT-002 | total_amount = zero amount | BVA | P1 | 400 |
| B-CHECKOUT-003 | total_amount = negative amount | BVA | P1 | 400 |
| B-CHECKOUT-004 | total_amount = decimal amount | EP | P2 | 400 |
| B-CHECKOUT-005 | total_amount = numeric string | EP | P2 | 400 |
| B-CHECKOUT-006 | total_amount = non-numeric string | EP | P2 | 400 |
| B-CHECKOUT-007 | total_amount = null amount | BVA | P2 | 400 |
| B-CHECKOUT-008 | total_amount = missing amount | BVA | P2 | 400 |
| B-CHECKOUT-009 | total_amount = very large amount | BVA | P2 | 400 |
| B-CHECKOUT-010 | total_amount = boolean amount | EP | P2 | 400 |
| B-CHECKOUT-011 | total_amount = array amount | EP | P2 | 400 |
| B-CHECKOUT-012 | total_amount = object amount | EP | P2 | 400 |
| B-CHECKOUT-013 | shipping_address = valid address | EP | P1 | 200 |
| B-CHECKOUT-014 | shipping_address = empty address | BVA | P1 | 400 |
| B-CHECKOUT-015 | shipping_address = null address | BVA | P2 | 400 |
| B-CHECKOUT-016 | shipping_address = missing address | BVA | P2 | 400 |
| B-CHECKOUT-017 | shipping_address = whitespace-only address | BVA | P2 | 400 |
| B-CHECKOUT-018 | shipping_address = very long address | BVA | P2 | 400 |
| B-CHECKOUT-019 | shipping_address = address with XSS payload | Security | P1 | 200 |
| B-CHECKOUT-020 | body: mass assignment of status and user_id | Security | P0 | 200 |
| B-CHECKOUT-021 | body: malformed JSON | Error Guessing | P2 | 400 |
| B-CHECKOUT-022 | checkout without token | Security | P0 | 401 |
| B-CHECKOUT-023 | checkout with invalid token | Security | P0 | 403 |
| B-CHECKOUT-024 | server ignores client total and recalculates from cart | Business Rule | P0 | 400 |
| B-CHECKOUT-025 | empty cart cannot checkout | Business Rule | P1 | 400 |
| B-CHECKOUT-026 | cart is cleared after successful checkout | Business Rule | P1 | 200 |
| B-CHECKOUT-027 | IDOR: anonymous can read order by id | Security | P0 | 401 |
| B-CHECKOUT-028 | checkout response schema | Schema | P1 | 200 |
| B-CHECKOUT-029 | new order starts in pending | State Transition | P1 | 200 |
| B-CHECKOUT-030 | double submit creates duplicate orders | Concurrency | P2 | 200 |
| B-CHECKOUT-031 | POST with empty body | BVA | P2 | 400 |
| B-CHECKOUT-032 | POST with wrong content type | Error Guessing | P2 | 415 |
| B-CHECKOUT-033 | POST with extra unknown field | Error Guessing | P2 | 200 or 400 |
| B-CHECKOUT-034 | POST with very large body | BVA | P2 | 400 or 413 |
| B-CHECKOUT-035 | POST with null body | BVA | P2 | 400 |
