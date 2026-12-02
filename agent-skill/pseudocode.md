# Agent Skill — Pseudocode

## Mục tiêu

Nhận API specification + requirements của EShop, sinh bộ test case có traceability, kèm Postman collection nháp và checklist audit.

## Dữ liệu vào

```text
spec        : api_specification.md
requirements: README.md (FR-01…FR-24, SEC-01…SEC-07)
model       : domain model cho 3 API (params, partitions, transitions, security)
api         : "POST /api/login" | "POST /api/checkout" | "PUT /api/admin/orders/:id/status"
minCases    : 35
```

## Pseudocode

```text
FUNCTION generate(spec, requirements, model, api, minCases):
    ASSERT api IN model.apis
    meta = model.apis[api]
    method, path = split(api)

    // 1. Đọc và kiểm tra spec
    specText = read(spec)
    IF path NOT IN specText:
        WARN "endpoint not found; use model with ASSUMPTION"

    // 2. Parameter partitions
    cases = []
    FOR param IN meta.params:
        FOR value IN param.values:
            body = baseBody(meta)
            IF value.omit: REMOVE body[param.name]
            ELSE: body[param.name] = value.value
            cases.add(
                title      = param.name + " = " + value.label,
                technique  = value.technique OR "EP",
                priority   = value.priority OR "P1",
                request    = { method, path, body },
                expected   = { status: value.status },
                note       = value.note
            )

    // 3. Whole-body variants
    FOR variant IN meta.bodyVariants:
        cases.add(variant as case)

    // 4. State transitions
    FOR t IN meta.transitions:
        cases.add(
            title     = "transition " + t.from + " -> " + t.to,
            technique = "State Transition",
            priority  = IF t.status >= 400 THEN "P0" ELSE "P1",
            request   = { method, path, body: { status: t.to } },
            expected  = { status: t.status },
            precondition = "fixture order in state " + t.from
        )

    // 5. Security / schema / business / concurrency
    FOR extra IN meta.extraCases:
        cases.add(extra)

    // 6. Generic error guessing
    WHILE len(cases) < minCases:
        cases.add(nextGenericCase(method, baseBody))

    // 7. Deduplicate + ID + audit state
    cases = deduplicate(cases by method+path+body+expected+title)
    FOR i, c IN cases:
        c.id = meta.prefix + "-" + pad(i, 3)
        c.origin = "AI-generated"
        c.auditLabel = "PENDING"

    // 8. Emit
    WRITE csv(cases)
    WRITE markdown(cases)
    WRITE postman(cases, collectionLevelPrerequest = addXStudentId)

    RETURN summary(count, byTechnique, byPriority)
```

## Thuật toán chính

### Partition expansion

```text
FOR each parameter p:
    classes = valid(p) ∪ invalid(p)
    boundaries = min-1, min, min+1, max-1, max, max+1
    typeVariants = null, missing, string, number, boolean, array, object
    FOR each class/boundary/type:
        emit case with expected status from model
```

### State transition coverage

```text
states = [pending, confirmed, shipping, delivered, canceled]
FOR from IN states:
    FOR to IN states:
        expected = transitionTable[from][to]   // 200 or 400
        emit case
```

Bảng `transitionTable` lấy từ FR-10; `delivered` và `canceled` là final states.

### Security mutations

```text
payloads = {
    SQLi: ["' OR 1=1 --", "' OR '1'='1", "1; DROP TABLE users"],
    XSS:  ["<script>alert(1)</script>", "<img src=x onerror=alert(1)>"],
    IDOR: ["/api/orders/1", "/api/orders/2"],
    role: ["admin", "ADMIN", "role=admin"],
    massAssignment: ["role", "status", "user_id", "total_amount"]
}
FOR each param string:
    emit injection cases with expected "not bypass / not 500"
```

### Schema validation

```text
schema = {
    success: required fields + types + enums,
    error:   { error: string } OR { message: string },
    forbidden: [password, reset_token]
}
emit schema cases using pm.response.to.have.jsonSchema
```

## Độ phức tạp

- Parameter cases: `O(P × V)`.
- State cases: `O(S²)` (5×5 = 25; thực tế 15 transition có ý nghĩa).
- Security cases: `O(P × K)` với K payload.
- Tổng với 3 API: ~120 case.

## Metrics

| Metric | Cách tính |
|---|---|
| Parameter coverage | % param có ≥1 valid + invalid + boundary |
| State coverage | % transition FR-10 có case |
| SEC coverage | % SEC-01…07 có ≥1 case |
| Schema coverage | % response field được assert |
| Traceability | % case có FR/SEC |
| Audit coverage | % case có nhãn VALID/INVALID/INCOMPLETE |

## Human review gate

```text
FOR each generated case:
    reviewer đối chiếu spec/README
    IF đúng:      label = VALID
    IF sai:       label = INVALID + sửa/loại
    IF thiếu:     label = INCOMPLETE + bổ sung
    IF chưa chạy: result = NOT RUN
    IF chạy:      result = PASSED/FAILED + evidence
```

## Output

- `testcases.csv` — nguồn cho Excel.
- `testcases.md` — review nhanh.
- `postman_collection.json` — nháp, có `X-Student-Id`.
- `summary.json` — count theo technique/priority (tùy chọn).
