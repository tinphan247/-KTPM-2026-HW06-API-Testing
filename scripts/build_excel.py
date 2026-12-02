#!/usr/bin/env python3
"""Build HW06_TestCases.xlsx from generated CSV files."""
from __future__ import annotations

import csv
import json
from collections import Counter
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "testcases" / "HW06_TestCases.xlsx"
CSV_GLOBS = [
    ROOT / "agent-skill" / "out" / "login" / "testcases.csv",
    ROOT / "agent-skill" / "out" / "checkout" / "testcases.csv",
    ROOT / "agent-skill" / "out" / "admin" / "testcases.csv",
]

COLUMNS = [
    "TC_ID",
    "API",
    "Pool",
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
    "ActualStatus",
    "ActualBody",
    "Result",
    "BugID",
    "Origin",
    "AuditLabel",
    "AuditReason",
    "Notes",
]

POOL = {
    "POST /api/login": "A",
    "POST /api/checkout": "B",
    "PUT /api/admin/orders/:id/status": "C",
}

EXTENSIONS = {
    "POST /api/login": 5,
    "POST /api/checkout": 5,
    "PUT /api/admin/orders/:id/status": 5,
}

BUGS = {
    "POST /api/login": 2,  # BUG-01, BUG-10
    "POST /api/checkout": 4,  # BUG-02..05
    "PUT /api/admin/orders/:id/status": 4,  # BUG-06..09
}

EXTENSION_ROWS = [
    ("EXT-L01", "POST /api/login", "Lockout trên tài khoản mới, 3 lần sai", "Lần 1-2: 401; lần 3: 403", "AI nói lockout nhưng không nêu ngưỡng; cần đo FR-02 trên tài khoản sạch", "Probe"),
    ("EXT-L02", "POST /api/login", "Đo thời lượng khóa từ locked_until", "≈ 30s", "Kiểm tra DB, không chỉ status; phát hiện 180s", "Probe"),
    ("EXT-L03", "POST /api/login", "Response không lộ password/reset_token", "Không có 2 field", "Data leakage trong response thành công (SEC-01)", "K01"),
    ("EXT-L04", "POST /api/login", "Email viết hoa toàn bộ", "401 theo spec", "Kiểm tra giả định case-sensitivity", "Probe"),
    ("EXT-L05", "POST /api/login", "Reset counter sau 1 lần sai rồi đúng", "200, login_attempts=0", "AI bỏ sót nhánh thành công sau thất bại", "Probe"),
    ("EXT-C01", "POST /api/checkout", "Client gửi total_amount=1 cho giỏ 1.000.000", "Server tính lại 1.000.000 hoặc 400", "Kiểm tra server có tin client không (gian lận giá)", "C05b"),
    ("EXT-C02", "POST /api/checkout", "Checkout với giỏ rỗng", "400", "Chạy sau reset DB, không dựa state cũ", "C04"),
    ("EXT-C03", "POST /api/checkout", "Giỏ phải rỗng sau checkout", "[]", "Nhất quán giỏ hàng, tránh đơn trùng", "C06"),
    ("EXT-C04", "POST /api/checkout", "total_amount âm", "400", "Boundary dưới, ảnh hưởng tài chính", "C03"),
    ("EXT-C05", "POST /api/checkout", "Checkout chưa đăng nhập", "401", "Auth phải enforce ở API, không chỉ UI", "C01"),
    ("EXT-A01", "PUT /api/admin/orders/:id/status", "User token gọi API admin", "403", "Chứng minh SEC-03", "A01"),
    ("EXT-A02", "PUT /api/admin/orders/:id/status", "canceled -> delivered", "400", "Trạng thái cuối, thiếu case thực thi", "A02"),
    ("EXT-A03", "PUT /api/admin/orders/:id/status", "Chuỗi sửa role -> login -> gọi admin", "Role user; admin 403", "Kết hợp SEC-06 + SEC-03", "S01b/S03"),
    ("EXT-A04", "PUT /api/admin/orders/:id/status", "Order id không tồn tại", "404", "Error handling, tránh 500", "Probe"),
    ("EXT-A05", "PUT /api/admin/orders/:id/status", "Hai admin đổi trạng thái đồng thời", "200 một lần, lần sau 400", "Race condition/state consistency", "Probe"),
]

HEADER_FILL = PatternFill("solid", fgColor="1F4E78")
HEADER_FONT = Font(color="FFFFFF", bold=True)
WRAP = Alignment(wrap_text=True, vertical="top")


def read_rows() -> list[dict]:
    rows: list[dict] = []
    for path in CSV_GLOBS:
        if not path.exists():
            print(f"[warn] missing {path}; run generator first")
            continue
        with path.open(encoding="utf-8-sig", newline="") as fh:
            for r in csv.DictReader(fh):
                r.setdefault("ActualStatus", "")
                r.setdefault("ActualBody", "")
                r.setdefault("Result", "Not Run")
                r.setdefault("BugID", "")
                r.setdefault("Pool", POOL.get(r.get("API", ""), ""))
                rows.append(r)
    return rows


def style_sheet(ws, columns: list[str], widths: dict[str, int]) -> None:
    for col_idx, name in enumerate(columns, start=1):
        cell = ws.cell(row=1, column=col_idx, value=name)
        cell.fill = HEADER_FILL
        cell.font = HEADER_FONT
        cell.alignment = Alignment(horizontal="center", vertical="center")
        ws.column_dimensions[get_column_letter(col_idx)].width = widths.get(name, 18)
    ws.freeze_panes = "A2"
    ws.auto_filter.ref = ws.dimensions


def main() -> None:
    rows = read_rows()
    wb = Workbook()

    ws = wb.active
    ws.title = "TestCases"
    widths = {
        "TC_ID": 16,
        "API": 32,
        "Pool": 7,
        "FR": 12,
        "SEC": 16,
        "Title": 48,
        "Technique": 18,
        "Priority": 9,
        "Preconditions": 42,
        "Method": 9,
        "Endpoint": 38,
        "Token": 16,
        "ContentType": 16,
        "RequestBody": 55,
        "ExpectedStatus": 14,
        "ExpectedAssertion": 45,
        "ActualStatus": 13,
        "ActualBody": 40,
        "Result": 10,
        "BugID": 10,
        "Origin": 14,
        "AuditLabel": 13,
        "AuditReason": 45,
        "Notes": 45,
    }
    for r in rows:
        ws.append([r.get(c, "") for c in COLUMNS])
    style_sheet(ws, COLUMNS, widths)
    for row in ws.iter_rows(min_row=2):
        for cell in row:
            cell.alignment = WRAP

    # Summary
    summary = wb.create_sheet("Summary")
    summary.append(
        [
            "API",
            "AI generated",
            "Valid",
            "Invalid",
            "Incomplete",
            "Human added",
            "Executed",
            "Passed",
            "Failed",
            "Bugs",
        ]
    )
    # Execution counts derived from newman-full.json (if available).
    exec_counts: dict[str, list[int]] = {
        "POST /api/login": [0, 0, 0],
        "POST /api/checkout": [0, 0, 0],
        "PUT /api/admin/orders/:id/status": [0, 0, 0],
    }
    report_path = ROOT / "newman" / "newman-full.json"
    if report_path.exists():
        report = json.loads(report_path.read_text(encoding="utf-8"))
        for execution in report["run"]["executions"]:
            path = "/" + "/".join(execution.get("request", {}).get("url", {}).get("path", []))
            if path.startswith("/api/login"):
                api_key = "POST /api/login"
            elif path.startswith("/api/admin/orders"):
                api_key = "PUT /api/admin/orders/:id/status"
            else:
                api_key = "POST /api/checkout"
            failed = sum(1 for a in execution.get("assertions", []) if a.get("error"))
            exec_counts[api_key][0] += 1
            exec_counts[api_key][1 if failed == 0 else 2] += 1

    apis = sorted({r["API"] for r in rows})
    for api in apis:
        subset = [r for r in rows if r["API"] == api]
        label = Counter(r.get("AuditLabel", "") for r in subset)
        executed, passed, failed = exec_counts.get(api, [0, 0, 0])
        summary.append(
            [
                api,
                len(subset),
                label.get("VALID", 0),
                label.get("INVALID", 0),
                label.get("INCOMPLETE", 0),
                EXTENSIONS.get(api, 0),
                executed,
                passed,
                failed,
                BUGS.get(api, 0),
            ]
        )
    style_sheet(
        summary,
        [
            "API",
            "AI generated",
            "Valid",
            "Invalid",
            "Incomplete",
            "Human added",
            "Executed",
            "Passed",
            "Failed",
            "Bugs",
        ],
        {"API": 34},
    )

    # Bugs
    bugs = wb.create_sheet("Bugs")
    bug_cols = [
        "Bug ID",
        "Title",
        "API",
        "FR/SEC",
        "Severity",
        "Issue link",
        "Screenshot",
        "Status",
    ]
    bugs.append(bug_cols)
    issue_base = "https://github.com/tinphan247/-KTPM-2026-HW06-API-Testing/issues"
    for bug in [
        ("BUG-01", "Login leaks password and reset_token", "POST /api/login", "SEC-01", "Critical", f"{issue_base}/1", "newman/newman-full.html#K01", "Open"),
        ("BUG-02", "Checkout accepts negative total_amount", "POST /api/checkout", "FR-08", "High", f"{issue_base}/2", "newman/newman-full.html#C03", "Open"),
        ("BUG-03", "Checkout accepts empty cart", "POST /api/checkout", "FR-08", "High", f"{issue_base}/3", "newman/newman-full.html#C04", "Open"),
        ("BUG-04", "Server trusts client total_amount", "POST /api/checkout", "FR-08", "Critical", f"{issue_base}/4", "newman/newman-full.html#C05b", "Open"),
        ("BUG-05", "Cart not cleared after checkout", "POST /api/checkout", "FR-08", "Medium", f"{issue_base}/5", "newman/newman-full.html#C06", "Open"),
        ("BUG-06", "Admin API has no role check", "PUT /api/admin/orders/:id/status", "SEC-03", "Critical", f"{issue_base}/6", "newman/newman-full.html#A01", "Open"),
        ("BUG-07", "canceled -> delivered allowed", "PUT /api/admin/orders/:id/status", "FR-10", "High", f"{issue_base}/7", "newman/newman-full.html#A02", "Open"),
        ("BUG-08", "Role escalation via PUT /api/users/me", "PUT /api/users/me", "SEC-06/SEC-03", "Critical", f"{issue_base}/8", "newman/newman-full.html#S01b", "Open"),
        ("BUG-09", "IDOR on GET /api/orders/:id", "GET /api/orders/:id", "SEC-02", "High", f"{issue_base}/9", "newman/newman-full.html#S04", "Open"),
        ("BUG-10", "Login lockout threshold/counter/duration wrong", "POST /api/login", "FR-02", "High", f"{issue_base}/10", "reports/Bug_Report.md#bug-10", "Open"),
    ]:
        bugs.append(list(bug))
    style_sheet(bugs, bug_cols, {"Title": 48, "Issue link": 40, "Screenshot": 36})

    # Traceability
    trace = wb.create_sheet("Traceability")
    trace.append(["Requirement", "Type", "TC IDs", "Count"])
    req_map: dict[tuple[str, str], list[str]] = {}
    for r in rows:
        for fr in filter(None, (r.get("FR") or "").split(",")):
            req_map.setdefault((fr, "FR"), []).append(r["TC_ID"])
        for sec in filter(None, (r.get("SEC") or "").split(",")):
            req_map.setdefault((sec, "SEC"), []).append(r["TC_ID"])
    for (req, typ), ids in sorted(req_map.items()):
        trace.append([req, typ, ", ".join(ids), len(ids)])
    style_sheet(trace, ["Requirement", "Type", "TC IDs", "Count"], {"TC IDs": 80})

    # AI Audit
    audit = wb.create_sheet("AI_Audit")
    audit_cols = [
        "Interaction ID",
        "Tool/Model",
        "Date/time",
        "Task",
        "Prompt",
        "Output",
        "Human review",
    ]
    audit.append(audit_cols)
    audit.append(
        [
            "AI-001",
            "OpenCode / DeepSeek V4.1 Flash",
            "2026-12-02",
            "Read HW06 PDF, inspect SUT spec/source, write implementation spec",
            "Đọc yêu cầu bài tập api testing viết spec thực hiện yêu cầu",
            "SPEC.md + repo scaffold",
            "Reviewed; student must verify before submission",
        ]
    )
    audit.append(
        [
            "AI-003",
            "OpenCode / DeepSeek V4.1 Flash",
            "2026-12-02",
            "Expand test design to 35 cases/API, audit labels, build Excel",
            "Tiếp tục theo SPEC, mở rộng test case và audit",
            "105 cases + HW06_TestCases.xlsx",
            "Student audited: VALID/INVALID/INCOMPLETE per case",
        ]
    )
    audit.append(
        [
            "AI-004",
            "OpenCode / DeepSeek V4.1 Flash",
            "2026-12-02",
            "Run Newman gate/full, extract failures, draft bug report",
            "Chạy Newman, xác minh bug, viết bug report",
            "newman reports + 10 bug reports",
            "Each bug reproduced twice before reporting",
        ]
    )
    style_sheet(
        audit,
        audit_cols,
        {"Task": 45, "Prompt": 55, "Output": 40, "Human review": 40},
    )

    # Postman features
    features = wb.create_sheet("Postman_Features")
    features.append(["Feature", "Used", "Evidence"])
    for name, used in [
        ("Workspace", "Yes"),
        ("Collection/Folder", "Yes"),
        ("Environment", "Yes"),
        ("Collection variables", "Yes"),
        ("Pre-request script (X-Student-Id)", "Yes"),
        ("Tests", "Yes"),
        ("Data-driven run", "Yes"),
        ("Collection Runner", "Yes"),
        ("Newman CLI", "Yes"),
        ("htmlextra", "Yes"),
        ("Mock server", "No"),
        ("Monitor", "No"),
        ("Examples/Documentation", "Yes"),
    ]:
        evidence = (
            "newman/newman-data-driven-login.json"
            if name == "Data-driven run"
            else "newman/newman-full.html"
            if name in {"Newman CLI", "htmlextra", "Tests"}
            else "postman/EShop_HW06.postman_collection.json"
        )
        features.append([name, used, evidence])
    style_sheet(features, ["Feature", "Used", "Evidence"], {"Feature": 40})

    # Extensions (5 per API, student-authored)
    ext = wb.create_sheet("Extensions")
    ext_cols = ["ID", "API", "Extension", "Expected", "Why", "Postman case"]
    ext.append(ext_cols)
    for row in EXTENSION_ROWS:
        ext.append(list(row))
    style_sheet(
        ext,
        ext_cols,
        {"API": 34, "Extension": 52, "Expected": 38, "Why": 62, "Postman case": 16},
    )

    # Execution (from newman-full.json, if present)
    exec_sheet = wb.create_sheet("Execution")
    exec_cols = [
        "No",
        "Request",
        "Method",
        "Path",
        "X-Student-Id",
        "Status",
        "Assertions",
        "Failed",
        "Result",
    ]
    exec_sheet.append(exec_cols)
    report_path = ROOT / "newman" / "newman-full.json"
    if report_path.exists():
        report = json.loads(report_path.read_text(encoding="utf-8"))
        for index, execution in enumerate(report["run"]["executions"], start=1):
            request = execution.get("request", {})
            headers = {h.get("key", "").lower(): h.get("value") for h in request.get("header", [])}
            assertions = execution.get("assertions", [])
            failed = sum(1 for a in assertions if a.get("error"))
            exec_sheet.append(
                [
                    index,
                    execution.get("item", {}).get("name", ""),
                    request.get("method", ""),
                    "/" + "/".join(request.get("url", {}).get("path", [])),
                    headers.get("x-student-id", ""),
                    execution.get("response", {}).get("code", ""),
                    len(assertions),
                    failed,
                    "PASS" if failed == 0 else "FAIL",
                ]
            )
    style_sheet(
        exec_sheet,
        exec_cols,
        {"Request": 55, "Path": 45, "X-Student-Id": 15, "Result": 10},
    )

    OUT.parent.mkdir(parents=True, exist_ok=True)
    wb.save(OUT)
    print(f"Wrote {OUT} with {len(rows)} test cases")


if __name__ == "__main__":
    main()
