# Generated test cases — PUT /api/admin/orders/:id/status

Total: **35** cases. All cases are `PENDING` until human audit.

| TC_ID | Title | Technique | Priority | Expected |
|---|---|---|---|---|
| C-ORDER-001 | status = valid confirmed | EP | P1 | 200 |
| C-ORDER-002 | status = valid canceled | EP | P1 | 200 |
| C-ORDER-003 | status = valid shipping | EP | P1 | 200 |
| C-ORDER-004 | status = valid delivered | EP | P1 | 200 |
| C-ORDER-005 | status = invalid status | EP | P1 | 400 |
| C-ORDER-006 | status = empty status | BVA | P2 | 400 |
| C-ORDER-007 | status = null status | BVA | P2 | 400 |
| C-ORDER-008 | status = missing status | BVA | P2 | 400 |
| C-ORDER-009 | status = uppercase status | EP | P2 | 400 |
| C-ORDER-010 | status = numeric status | EP | P2 | 400 |
| C-ORDER-011 | transition pending -> confirmed | State Transition | P1 | 200 |
| C-ORDER-012 | transition pending -> canceled | State Transition | P1 | 200 |
| C-ORDER-013 | transition pending -> shipping | State Transition | P0 | 400 |
| C-ORDER-014 | transition pending -> delivered | State Transition | P0 | 400 |
| C-ORDER-015 | transition confirmed -> shipping | State Transition | P1 | 200 |
| C-ORDER-016 | transition confirmed -> canceled | State Transition | P1 | 200 |
| C-ORDER-017 | transition confirmed -> pending | State Transition | P0 | 400 |
| C-ORDER-018 | transition confirmed -> delivered | State Transition | P0 | 400 |
| C-ORDER-019 | transition shipping -> delivered | State Transition | P1 | 200 |
| C-ORDER-020 | transition shipping -> canceled | State Transition | P0 | 400 |
| C-ORDER-021 | transition delivered -> canceled | State Transition | P0 | 400 |
| C-ORDER-022 | transition delivered -> pending | State Transition | P0 | 400 |
| C-ORDER-023 | transition canceled -> delivered | State Transition | P0 | 400 |
| C-ORDER-024 | transition canceled -> pending | State Transition | P0 | 400 |
| C-ORDER-025 | transition pending -> pending | State Transition | P0 | 400 |
| C-ORDER-026 | admin token transitions pending to confirmed | State Transition | P0 | 200 |
| C-ORDER-027 | user token must be forbidden | Security | P0 | 403 |
| C-ORDER-028 | missing token is unauthorized | Security | P0 | 401 |
| C-ORDER-029 | invalid order id returns 404 | EP | P1 | 404 |
| C-ORDER-030 | role escalation through profile update | Security Chain | P0 | 400 |
| C-ORDER-031 | concurrent double transition | Concurrency | P2 | 200 |
| C-ORDER-032 | PUT with empty body | BVA | P2 | 400 |
| C-ORDER-033 | PUT with wrong content type | Error Guessing | P2 | 415 |
| C-ORDER-034 | PUT with extra unknown field | Error Guessing | P2 | 200 or 400 |
| C-ORDER-035 | PUT with very large body | BVA | P2 | 400 or 413 |
