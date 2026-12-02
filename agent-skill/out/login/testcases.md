# Generated test cases — POST /api/login

Total: **35** cases. All cases are `PENDING` until human audit.

| TC_ID | Title | Technique | Priority | Expected |
|---|---|---|---|---|
| A-LOGIN-001 | email = registered email | EP | P1 | 200 |
| A-LOGIN-002 | email = unregistered email | EP | P1 | 401 |
| A-LOGIN-003 | email = malformed email | EP | P1 | 401 |
| A-LOGIN-004 | email = empty email | BVA | P2 | 401 |
| A-LOGIN-005 | email = null email | BVA | P2 | 401 |
| A-LOGIN-006 | email = missing email | BVA | P2 | 401 |
| A-LOGIN-007 | email = email with leading/trailing spaces | BVA | P2 | 401 |
| A-LOGIN-008 | email = Unicode email | EP | P2 | 401 |
| A-LOGIN-009 | email = uppercase registered email | EP | P2 | 401 |
| A-LOGIN-010 | email = very long email | BVA | P2 | 401 |
| A-LOGIN-011 | password = correct password | EP | P1 | 200 |
| A-LOGIN-012 | password = wrong password | EP | P1 | 401 |
| A-LOGIN-013 | password = empty password | BVA | P2 | 401 |
| A-LOGIN-014 | password = null password | BVA | P2 | 401 |
| A-LOGIN-015 | password = missing password | BVA | P2 | 401 |
| A-LOGIN-016 | password = wrong password case | EP | P2 | 401 |
| A-LOGIN-017 | password = Unicode password | EP | P2 | 401 |
| A-LOGIN-018 | password = very long password | BVA | P2 | 401 |
| A-LOGIN-019 | body: extra fields are ignored | Error Guessing | P2 | 200 |
| A-LOGIN-020 | body: empty JSON object | BVA | P2 | 401 |
| A-LOGIN-021 | body: malformed JSON | Error Guessing | P2 | 400 |
| A-LOGIN-022 | body: wrong content type | Error Guessing | P2 | 415 |
| A-LOGIN-023 | body: JSON array instead of object | Error Guessing | P2 | 400 |
| A-LOGIN-024 | SQL injection in email | Security | P0 | 401 |
| A-LOGIN-025 | SQL injection in password | Security | P0 | 401 |
| A-LOGIN-026 | Stored XSS in email field | Security | P1 | 401 |
| A-LOGIN-027 | Login response must not leak password or reset_token | Security | P0 | 200 |
| A-LOGIN-028 | JWT token has three segments and user role | Schema | P1 | 200 |
| A-LOGIN-029 | Lockout after 3 consecutive failures | State Transition | P0 | 403 |
| A-LOGIN-030 | Login during lockout is rejected | State Transition | P0 | 403 |
| A-LOGIN-031 | Successful login resets failed-attempt counter | State Transition | P1 | 200 |
| A-LOGIN-032 | Lockout expires after 30 seconds | State Transition | P1 | 200 |
| A-LOGIN-033 | POST with empty body | BVA | P2 | 400 |
| A-LOGIN-034 | POST with wrong content type | Error Guessing | P2 | 415 |
| A-LOGIN-035 | POST with extra unknown field | Error Guessing | P2 | 200 or 400 |
