# AI Critique — 250 words

I used AI as a test-design assistant, not as an oracle. Its strongest contribution was breadth: from the SUT specification and source it produced a structured matrix of partitions, boundaries, state transitions, security mutations, and schema checks, then converted that matrix into Postman requests. That saved time on boilerplate and made coverage gaps visible. AI was also useful for cross-checking my reading of FR-02, FR-08, FR-10, and SEC-01–SEC-07, and for drafting reproducible steps from failing assertions.

The weaknesses were significant. First, AI repeatedly stated confident hypotheses that were only partly correct. It predicted lockout after two failed logins; in reality the second failure sets `locked_until`, while the visible 403 appears on the third request, because the counter increments by two. Without reading `server.js` and probing a fresh account I would have reported the wrong root cause. Second, AI-generated cases often had vague oracles such as “200 or 400” and assumed constraints the specification never states, for example rejecting decimal totals or very long addresses. Those cases had to be marked INCOMPLETE or INVALID rather than counted as coverage. Third, AI initially wrote stateful tests that depended on leftover database state and a user token that had already been escalated, producing false failures. I had to add isolated fixtures, reset the database, and separate the smoke gate from the full suite.

The main lesson is that AI accelerates enumeration but does not replace requirement reading, source inspection, or execution. Every bug in this report was reproduced with Newman or a dedicated probe before being reported; nothing is accepted solely because the model said so.

---

**Word count:** 252 (body, excluding heading).
