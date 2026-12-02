#!/usr/bin/env python3
"""Enrich EShop_HW06.postman_collection.json with collection/folder documentation and saved response examples."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
COLL_PATH = ROOT / "postman" / "EShop_HW06.postman_collection.json"

COLLECTION_DESC = (
    "HW06 API Testing Suite for EShop (Student 23120372 — Phan Trung Tin).\n"
    "Covers 3 APIs across different pools:\n"
    "- Pool A: POST /api/login (FR-02, SEC-01/02/05)\n"
    "- Pool B: POST /api/checkout (FR-08, SEC-02/05)\n"
    "- Pool C: PUT /api/admin/orders/:id/status (FR-18/FR-10, SEC-03)\n\n"
    "Every request automatically receives `X-Student-Id: {{studentId}}` via collection pre-request script.\n"
    "Run `00_Gate` for the all-pass smoke/contract gate, or run the full collection to reproduce the 10 verified bugs."
)

FOLDER_DESCS = {
    "00_Gate": "Smoke/contract gate (6 requests, 14 assertions). Must pass 100% in CI and local runs.",
    "10_Login": "Pool A: POST /api/login functional, validation, and lockout counter reset tests.",
    "20_Checkout": "Pool B: POST /api/checkout auth, boundary, negative/empty cart, price tampering, and cart clearing.",
    "30_Admin_Order_Status": "Pool C: PUT /api/admin/orders/:id/status RBAC, state machine transitions, and auth checks.",
    "40_Security_Chains": "Cross-endpoint security chains: role escalation via PUT /api/users/me and IDOR on GET /api/orders/:id.",
    "50_Known_Bugs": "Dedicated regression checks for known security/spec bugs (e.g. K01 password/reset_token leak).",
}


def make_example(item: dict, name: str, status_text: str, code: int, body_obj: dict) -> dict:
    return {
        "name": name,
        "originalRequest": json.loads(json.dumps(item["request"])),
        "status": status_text,
        "code": code,
        "_postman_previewlanguage": "json",
        "header": [{"key": "Content-Type", "value": "application/json; charset=utf-8"}],
        "cookie": [],
        "body": json.dumps(body_obj, indent=2, ensure_ascii=False),
    }


EXAMPLES_BY_NAME: dict[str, list[tuple[str, str, int, dict]]] = {
    "G01 Login Admin": [
        (
            "200 OK - Admin Login",
            "OK",
            200,
            {
                "message": "Login successful",
                "token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpZCI6MSwicm9sZSI6ImFkbWluIn0.signature",
                "user": {"id": 1, "name": "Admin", "email": "admin@eshop.com", "role": "admin"},
            },
        ),
        ("401 Unauthorized - Wrong Password", "Unauthorized", 401, {"error": "Invalid email or password"}),
    ],
    "G02 Login User": [
        (
            "200 OK - User Login",
            "OK",
            200,
            {
                "message": "Login successful",
                "token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpZCI6Miwicm9sZSI6InVzZXIifQ.signature",
                "user": {"id": 2, "name": "Test User", "email": "test@eshop.com", "role": "user"},
            },
        ),
        ("403 Forbidden - Account Locked", "Forbidden", 403, {"error": "Tài khoản đã bị khóa. Vui lòng thử lại sau."}),
    ],
    "G04 Checkout": [
        ("200 OK - Order Created", "OK", 200, {"message": "Checkout successful", "orderId": 1}),
        ("400 Bad Request - Empty Cart or Invalid Amount", "Bad Request", 400, {"error": "Invalid total_amount or empty cart"}),
        ("401 Unauthorized - Missing Token", "Unauthorized", 401, {"error": "Access denied. No token provided."}),
    ],
    "G05 Admin Confirm Order": [
        ("200 OK - Status Updated", "OK", 200, {"message": "Order status updated"}),
        ("400 Bad Request - Invalid State Transition", "Bad Request", 400, {"error": "Invalid state transition from canceled to delivered"}),
        ("403 Forbidden - Non-Admin Role", "Forbidden", 403, {"error": "Admin access required"}),
    ],
}


def main() -> None:
    coll = json.loads(COLL_PATH.read_text(encoding="utf-8"))
    coll["info"]["description"] = COLLECTION_DESC

    updated_examples = 0
    for folder in coll.get("item", []):
        fname = folder.get("name", "")
        if fname in FOLDER_DESCS:
            folder["description"] = FOLDER_DESCS[fname]
        for item in folder.get("item", []):
            iname = item.get("name", "")
            req = item.get("request", {})
            if not req.get("description"):
                method = req.get("method", "GET")
                raw_url = req.get("url", {}).get("raw", "") if isinstance(req.get("url"), dict) else str(req.get("url", ""))
                req["description"] = f"{fname} — {method} {raw_url}"
            if iname in EXAMPLES_BY_NAME:
                item["response"] = [
                    make_example(item, ex_name, st_text, code, body)
                    for ex_name, st_text, code, body in EXAMPLES_BY_NAME[iname]
                ]
                updated_examples += len(item["response"])

    COLL_PATH.write_text(json.dumps(coll, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Updated {COLL_PATH} with collection/folder docs and {updated_examples} saved response examples.")


if __name__ == "__main__":
    main()
