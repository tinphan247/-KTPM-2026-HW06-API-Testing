#!/usr/bin/env python3
"""Apply the student audit to the AI-generated test cases.

Labels:
  VALID       - expectation is grounded in the SUT specification/README and the
                case is unique and executable.
  INVALID     - the case is wrong, duplicated, or asserts something the spec
                does not require.
  INCOMPLETE  - the case is useful but its oracle/assertion is too vague or
                depends on an unspecified assumption.

The audit is deliberately conservative: a plausible case is not VALID just
because it looks reasonable.
"""
from __future__ import annotations

import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FILES = [
    ROOT / "agent-skill" / "out" / "login" / "testcases.csv",
    ROOT / "agent-skill" / "out" / "checkout" / "testcases.csv",
    ROOT / "agent-skill" / "out" / "admin" / "testcases.csv",
]

AUDIT: dict[str, tuple[str, str]] = {
    # ---- LOGIN ----
    "A-LOGIN-009": ("INVALID", "Spec không quy định email phải case-insensitive; oracle 401 là giả định."),
    "A-LOGIN-010": ("INCOMPLETE", "Không có giới hạn độ dài email trong spec; cần chốt oracle."),
    "A-LOGIN-011": ("INVALID", "Trùng A-LOGIN-001 (cùng body, cùng expected)."),
    "A-LOGIN-019": ("INCOMPLETE", "Spec không nói field lạ bị bỏ qua hay bị từ chối."),
    "A-LOGIN-022": ("INCOMPLETE", "Spec không quy định mã lỗi cho sai Content-Type."),
    "A-LOGIN-028": ("INCOMPLETE", "Chỉ kiểm tra status; chưa assert cấu trúc JWT/role."),
    "A-LOGIN-033": ("INVALID", "Body rỗng thực tế trả 401 (không tìm thấy user), không phải 400."),
    "A-LOGIN-034": ("INVALID", "Trùng A-LOGIN-022."),
    "A-LOGIN-035": ("INCOMPLETE", "Oracle '200 or 400' không xác định; không dùng để kết luận."),
    # ---- CHECKOUT ----
    "B-CHECKOUT-004": ("INCOMPLETE", "Spec không cấm số thập phân; cần chốt trước khi assert 400."),
    "B-CHECKOUT-009": ("INCOMPLETE", "Không có ngưỡng tối đa trong spec; oracle 400 là giả định."),
    "B-CHECKOUT-018": ("INCOMPLETE", "Không có max length địa chỉ trong spec."),
    "B-CHECKOUT-019": ("INCOMPLETE", "Chỉ assert 200; chưa kiểm tra escaping/XSS khi hiển thị."),
    "B-CHECKOUT-020": ("INCOMPLETE", "Mass assignment cần assert field bị bỏ qua, không chỉ status 200."),
    "B-CHECKOUT-026": ("INCOMPLETE", "Expected 200 nhưng thiếu assert giỏ rỗng sau checkout."),
    "B-CHECKOUT-030": ("INCOMPLETE", "Concurrency chỉ assert 200; chưa kiểm tra duplicate/idempotency."),
    "B-CHECKOUT-033": ("INCOMPLETE", "Oracle '200 or 400' không xác định."),
    "B-CHECKOUT-034": ("INCOMPLETE", "Oracle '400 or 413' không xác định."),
    # ---- ADMIN ----
    "C-ORDER-003": ("INVALID", "pending -> shipping là transition không hợp lệ theo FR-10; expected 200 sai."),
    "C-ORDER-004": ("INVALID", "pending -> delivered là transition không hợp lệ theo FR-10; expected 200 sai."),
    "C-ORDER-026": ("INVALID", "Trùng C-ORDER-001."),
    "C-ORDER-031": ("INCOMPLETE", "Concurrency chỉ assert 200; chưa kiểm tra state cuối."),
    "C-ORDER-033": ("INCOMPLETE", "Spec không quy định mã lỗi cho sai Content-Type."),
    "C-ORDER-034": ("INCOMPLETE", "Oracle '200 or 400' không xác định."),
    "C-ORDER-035": ("INCOMPLETE", "Oracle '400 or 413' không xác định."),
}

COLUMNS = [
    "TC_ID",
    "API",
    "FR",
    "SEC",
    "Title",
    "Technique",
    "Priority",
    "Preconditions",
    "Method",
    "Endpoint",
    "Token",
    "ContentType",
    "RequestBody",
    "ExpectedStatus",
    "ExpectedAssertion",
    "Origin",
    "AuditLabel",
    "AuditReason",
    "Notes",
]


RESOLVED_NOTES: dict[str, str] = {
    "A-LOGIN-010": "Resolved oracle: 401 (spec khong gioi han do dai email; khong khop DB tra 401).",
    "A-LOGIN-019": "Resolved oracle: 200 neu credentials hop le (bo qua field la), 401 neu sai.",
    "A-LOGIN-022": "Resolved oracle: 415/400 theo HTTP chuan; SUT thuc te bo qua text/plain -> 500 TypeError khi destructure req.body.",
    "A-LOGIN-028": "Resolved assertion: token khop /^[A-Za-z0-9-_]+\\.[A-Za-z0-9-_]+\\.[A-Za-z0-9-_]+$/, user.role in ['user','admin'], khong co password/reset_token.",
    "A-LOGIN-035": "Resolved oracle: 200 khi body co credentials hop le (field __unknown bi bo qua).",
    "B-CHECKOUT-004": "Resolved oracle: 200 (spec khong cam so thap phan; SQLite luu REAL). Can chot voi PM neu chi dung VND nguyen.",
    "B-CHECKOUT-009": "Resolved oracle: 200 (spec khong quy dinh max total_amount; thuc te tinh tu gio hang se chan neu vuot ton/han muc).",
    "B-CHECKOUT-018": "Resolved oracle: 200 (spec khong quy dinh max length shipping_address).",
    "B-CHECKOUT-019": "Resolved assertion: 200 khi tao don; GET /api/orders/:id & Admin UI phai escape HTML (<script>) khong thuc thi XSS.",
    "B-CHECKOUT-020": "Resolved assertion: 200 va GET /api/orders/:id phai co status='pending', user_id=currentUser.id (bo qua mass assignment).",
    "B-CHECKOUT-026": "Resolved assertion: sau POST /api/checkout 200, GET /api/cart phai tra [] (da chay o 20_Checkout/C06 -> FAIL, BUG-04).",
    "B-CHECKOUT-030": "Resolved assertion: gui 2 request dong thoi -> chi tao toi da 1 order, request thu 2 tra 400 (gio da rong).",
    "B-CHECKOUT-033": "Resolved oracle: 200 (field __unknown bi bo qua; order tao voi status='pending').",
    "B-CHECKOUT-034": "Resolved oracle: 413 Payload Too Large neu body > 100KB (gioi han mac dinh bodyParser.json), nguoc lai 200/400.",
    "C-ORDER-031": "Resolved assertion: EXT-A05 — 2 request dong thoi pending->confirmed: 1 request 200, 1 request 400, state cuoi 'confirmed'.",
    "C-ORDER-033": "Resolved oracle: 415/400 theo HTTP chuan; SUT thuc te tra 500 TypeError khi req.body undefined.",
    "C-ORDER-034": "Resolved oracle: 200 (field __unknown bi bo qua; status cap nhat thanh 'confirmed').",
    "C-ORDER-035": "Resolved oracle: 413 Payload Too Large neu body > 100KB (bodyParser.json limit), nguoc lai 400/200.",
}


def main() -> None:
    for path in FILES:
        with path.open(encoding="utf-8-sig", newline="") as fh:
            rows = list(csv.DictReader(fh))
        for row in rows:
            label, reason = AUDIT.get(
                row["TC_ID"],
                ("VALID", "Đối chiếu spec/README: endpoint, input, expected status phù hợp."),
            )
            row["AuditLabel"] = label
            row["AuditReason"] = reason
            if row["TC_ID"] in RESOLVED_NOTES:
                existing = (row.get("Notes") or "").strip()
                resolved = RESOLVED_NOTES[row["TC_ID"]]
                if resolved not in existing:
                    row["Notes"] = f"{existing} | {resolved}".strip(" |")
        with path.open("w", newline="", encoding="utf-8-sig") as fh:
            writer = csv.DictWriter(fh, fieldnames=COLUMNS)
            writer.writeheader()
            writer.writerows(rows)
        counts = {}
        for row in rows:
            counts[row["AuditLabel"]] = counts.get(row["AuditLabel"], 0) + 1
        print(f"{path.parent.name}: {len(rows)} cases -> {counts}")


if __name__ == "__main__":
    main()
