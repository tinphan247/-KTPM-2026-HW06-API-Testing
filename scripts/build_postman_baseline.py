"""Build the baseline Postman collection for HW06.

The generated collection is intentionally small: it establishes the structure,
the collection-level X-Student-Id script, and a green `00_Gate` folder covering
all three selected APIs. The full 35+ case/API suite is added on top of this
baseline during the Generate/Audit/Extend phases.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "postman" / "EShop_HW06.postman_collection.json"


def test_script(lines: list[str]) -> dict:
    return {
        "listen": "test",
        "script": {"type": "text/javascript", "exec": lines},
    }


def request(
    name: str,
    method: str,
    path: str,
    *,
    body: dict | None = None,
    token: str | None = None,
    tests: list[str] | None = None,
) -> dict:
    headers = []
    if body is not None:
        headers.append({"key": "Content-Type", "value": "application/json"})
    if token:
        headers.append({"key": "Authorization", "value": f"Bearer {token}"})

    item: dict = {
        "name": name,
        "request": {
            "method": method,
            "header": headers,
            "url": {
                "raw": f"{{{{baseUrl}}}}{path}",
                "host": ["{{baseUrl}}"],
                "path": [p for p in path.strip("/").split("/") if p],
            },
        },
    }
    if body is not None:
        item["request"]["body"] = {
            "mode": "raw",
            "raw": json.dumps(body, ensure_ascii=False, indent=2),
            "options": {"raw": {"language": "json"}},
        }
    if tests:
        item["event"] = [test_script(tests)]
    return item


def folder(name: str, items: list[dict]) -> dict:
    return {"name": name, "item": items}


gate = folder(
    "00_Gate",
    [
        request(
            "G01 Login Admin",
            "POST",
            "/api/login",
            body={"email": "{{adminEmail}}", "password": "{{adminPassword}}"},
            tests=[
                'pm.test("status 200", () => pm.response.to.have.status(200));',
                "const body = pm.response.json();",
                'pm.test("admin token is a non-empty string", () => {',
                '  pm.expect(body.token).to.be.a("string").and.not.empty;',
                "});",
                'pm.test("admin role", () => pm.expect(body.user.role).to.eql("admin"));',
                'pm.collectionVariables.set("adminToken", body.token);',
            ],
        ),
        request(
            "G02 Login User",
            "POST",
            "/api/login",
            body={"email": "{{userEmail}}", "password": "{{userPassword}}"},
            tests=[
                'pm.test("status 200", () => pm.response.to.have.status(200));',
                "const body = pm.response.json();",
                'pm.test("user token is a non-empty string", () => {',
                '  pm.expect(body.token).to.be.a("string").and.not.empty;',
                "});",
                'pm.test("user role", () => pm.expect(body.user.role).to.eql("user"));',
                'pm.collectionVariables.set("userToken", body.token);',
            ],
        ),
        request(
            "G03 Get Products",
            "GET",
            "/api/products",
            tests=[
                'pm.test("status 200", () => pm.response.to.have.status(200));',
                'pm.test("response is an array", () => pm.expect(pm.response.json()).to.be.an("array"));',
            ],
        ),
        request(
            "G04 Checkout",
            "POST",
            "/api/checkout",
            token="{{userToken}}",
            body={
                "total_amount": 100000,
                "shipping_address": "123 Le Loi, Q1, TP.HCM",
            },
            tests=[
                'pm.test("status 200", () => pm.response.to.have.status(200));',
                "const body = pm.response.json();",
                'pm.test("orderId is a number", () => pm.expect(body.orderId).to.be.a("number"));',
                'pm.collectionVariables.set("gateOrderId", body.orderId);',
            ],
        ),
        request(
            "G05 Admin Confirm Order",
            "PUT",
            "/api/admin/orders/{{gateOrderId}}/status",
            token="{{adminToken}}",
            body={"status": "confirmed"},
            tests=[
                'pm.test("status 200", () => pm.response.to.have.status(200));',
                'pm.test("message returned", () => pm.expect(pm.response.json().message).to.be.a("string"));',
            ],
        ),
        request(
            "G06 Verify Order Status",
            "GET",
            "/api/orders/{{gateOrderId}}",
            tests=[
                'pm.test("status 200", () => pm.response.to.have.status(200));',
                'pm.test("order is confirmed", () => pm.expect(pm.response.json().status).to.eql("confirmed"));',
            ],
        ),
    ],
)

login = folder(
    "10_Login",
    [
        request(
            "L00 Register lockout account",
            "POST",
            "/api/register",
            body={
                "name": "Lockout User",
                "email": "lockout{{$timestamp}}{{$randomInt}}@eshop.test",
                "password": "Test1234!",
            },
            tests=[
                'pm.test("status 200", () => pm.response.to.have.status(200));',
                'pm.collectionVariables.set("lockoutEmail", JSON.parse(pm.request.body.raw).email);',
            ],
        ),
        request(
            "L01 Login valid",
            "POST",
            "/api/login",
            body={"email": "{{userEmail}}", "password": "{{userPassword}}"},
            tests=[
                'pm.test("status 200", () => pm.response.to.have.status(200));',
                "const body = pm.response.json();",
                'pm.test("token exists", () => pm.expect(body.token).to.be.a("string"));',
                'pm.collectionVariables.set("userToken", body.token);',
            ],
        ),
        request(
            "L02 Login wrong password",
            "POST",
            "/api/login",
            body={"email": "{{lockoutEmail}}", "password": "WrongPassword123!"},
            tests=[
                'pm.test("status 401", () => pm.response.to.have.status(401));',
                'pm.test("error is returned", () => pm.expect(pm.response.json().error).to.be.a("string"));',
            ],
        ),
        request(
            "L03 Login unknown email",
            "POST",
            "/api/login",
            body={"email": "nobody@eshop.test", "password": "WrongPassword123!"},
            tests=[
                'pm.test("status 401", () => pm.response.to.have.status(401));',
                'pm.test("does not reveal account existence", () => {',
                '  pm.expect(pm.response.json().error).to.eql("Invalid email or password");',
                "});",
            ],
        ),
        request(
            "L04 Login SQL injection",
            "POST",
            "/api/login",
            body={"email": "' OR 1=1 --", "password": "x"},
            tests=[
                'pm.test("status 401", () => pm.response.to.have.status(401));',
                'pm.test("no token returned", () => pm.expect(pm.response.json()).to.not.have.property("token"));',
            ],
        ),
        request(
            "L05 Login missing password",
            "POST",
            "/api/login",
            body={"email": "{{lockoutEmail}}"},
            tests=[
                'pm.test("status is 400 or 401", () => pm.expect([400, 401]).to.include(pm.response.code));',
            ],
        ),
    ],
)

checkout = folder(
    "20_Checkout",
    [
        request(
            "C01 Checkout without token",
            "POST",
            "/api/checkout",
            body={
                "total_amount": 100000,
                "shipping_address": "123 Le Loi, Q1, TP.HCM",
            },
            tests=[
                'pm.test("status 401", () => pm.response.to.have.status(401));',
            ],
        ),
        request(
            "C02 Checkout valid",
            "POST",
            "/api/checkout",
            token="{{userToken}}",
            body={
                "total_amount": 100000,
                "shipping_address": "123 Le Loi, Q1, TP.HCM",
            },
            tests=[
                'pm.test("status 200", () => pm.response.to.have.status(200));',
                "const body = pm.response.json();",
                'pm.test("orderId is a number", () => pm.expect(body.orderId).to.be.a("number"));',
                'pm.collectionVariables.set("checkoutOrderId", body.orderId);',
            ],
        ),
        request(
            "C03 Checkout negative total",
            "POST",
            "/api/checkout",
            token="{{userToken}}",
            body={
                "total_amount": -1000,
                "shipping_address": "123 Le Loi, Q1, TP.HCM",
            },
            tests=[
                'pm.test("status 400", () => pm.response.to.have.status(400));',
            ],
        ),
        request(
            "C04 Checkout empty cart",
            "POST",
            "/api/checkout",
            token="{{userToken}}",
            body={
                "total_amount": 100000,
                "shipping_address": "123 Le Loi, Q1, TP.HCM",
            },
            tests=[
                'pm.test("status 400", () => pm.response.to.have.status(400));',
            ],
        ),
        request(
            "C00 Add 1,000,000 item to cart",
            "POST",
            "/api/cart",
            token="{{userToken}}",
            body={
                "id": 1,
                "name": "iPhone 15 Pro Max",
                "price": 1000000,
                "quantity": 1,
            },
            tests=[
                'pm.test("status 200", () => pm.response.to.have.status(200));',
            ],
        ),
        request(
            "C05 Checkout with tampered total",
            "POST",
            "/api/checkout",
            token="{{userToken}}",
            body={
                "total_amount": 1,
                "shipping_address": "123 Le Loi, Q1, TP.HCM",
            },
            tests=[
                'pm.test("status 200", () => pm.response.to.have.status(200));',
                'pm.collectionVariables.set("tamperedOrderId", pm.response.json().orderId);',
            ],
        ),
        request(
            "C05b Order total must be recalculated from cart",
            "GET",
            "/api/orders/{{tamperedOrderId}}",
            tests=[
                'pm.test("status 200", () => pm.response.to.have.status(200));',
                'pm.test("total must be 1,000,000", () => pm.expect(pm.response.json().total_amount).to.eql(1000000));',
            ],
        ),
        request(
            "C06 Cart must be cleared after checkout",
            "GET",
            "/api/cart",
            token="{{userToken}}",
            tests=[
                'pm.test("status 200", () => pm.response.to.have.status(200));',
                'pm.test("cart is empty", () => pm.expect(pm.response.json()).to.be.an("array").that.is.empty);',
            ],
        ),
    ],
)

admin = folder(
    "30_Admin_Order_Status",
    [
        request(
            "A00 Setup canceled order",
            "POST",
            "/api/checkout",
            token="{{userToken}}",
            body={
                "total_amount": 100000,
                "shipping_address": "123 Le Loi, Q1, TP.HCM",
            },
            tests=[
                'pm.test("status 200", () => pm.response.to.have.status(200));',
                'pm.collectionVariables.set("canceledOrderId", pm.response.json().orderId);',
            ],
        ),
        request(
            "A00b Cancel order",
            "PUT",
            "/api/admin/orders/{{canceledOrderId}}/status",
            token="{{adminToken}}",
            body={"status": "canceled"},
            tests=[
                'pm.test("status 200", () => pm.response.to.have.status(200));',
            ],
        ),
        request(
            "A01 User token forbidden",
            "PUT",
            "/api/admin/orders/{{checkoutOrderId}}/status",
            token="{{userToken}}",
            body={"status": "confirmed"},
            tests=[
                'pm.test("status 403", () => pm.response.to.have.status(403));',
            ],
        ),
        request(
            "A02 Canceled to delivered",
            "PUT",
            "/api/admin/orders/{{canceledOrderId}}/status",
            token="{{adminToken}}",
            body={"status": "delivered"},
            tests=[
                'pm.test("status 400", () => pm.response.to.have.status(400));',
            ],
        ),
    ],
)

security = folder(
    "40_Security_Chains",
    [
        request(
            "S00 Register escalation user",
            "POST",
            "/api/register",
            body={
                "name": "Escalation User",
                "email": "escalation{{$timestamp}}{{$randomInt}}@eshop.test",
                "password": "Test1234!",
            },
            tests=[
                'pm.test("status 200", () => pm.response.to.have.status(200));',
                'pm.collectionVariables.set("escalationEmail", JSON.parse(pm.request.body.raw).email);',
            ],
        ),
        request(
            "S00b Login escalation user",
            "POST",
            "/api/login",
            body={"email": "{{escalationEmail}}", "password": "Test1234!"},
            tests=[
                'pm.test("status 200", () => pm.response.to.have.status(200));',
                'pm.collectionVariables.set("escalationUserToken", pm.response.json().token);',
            ],
        ),
        request(
            "S00c Create escalation order",
            "POST",
            "/api/checkout",
            token="{{escalationUserToken}}",
            body={
                "total_amount": 100000,
                "shipping_address": "123 Le Loi, Q1, TP.HCM",
            },
            tests=[
                'pm.test("status 200", () => pm.response.to.have.status(200));',
                'pm.collectionVariables.set("escalationOrderId", pm.response.json().orderId);',
            ],
        ),
        request(
            "S01 Try to become admin via profile",
            "PUT",
            "/api/users/me",
            token="{{escalationUserToken}}",
            body={
                "name": "Escalation User",
                "shipping_address": "123 Le Loi, Q1, TP.HCM",
                "phone": "0912345678",
                "role": "admin",
            },
            tests=[
                'pm.test("status 400 or role unchanged", () => {',
                "  pm.expect([200, 400]).to.include(pm.response.code);",
                "});",
            ],
        ),
        request(
            "S01b Verify role was not changed",
            "GET",
            "/api/users/me",
            token="{{escalationUserToken}}",
            tests=[
                'pm.test("status 200", () => pm.response.to.have.status(200));',
                'pm.test("role must remain user", () => pm.expect(pm.response.json().role).to.eql("user"));',
            ],
        ),
        request(
            "S02 Re-login escalation user after profile update",
            "POST",
            "/api/login",
            body={"email": "{{escalationEmail}}", "password": "Test1234!"},
            tests=[
                'pm.test("status 200", () => pm.response.to.have.status(200));',
                'pm.collectionVariables.set("escalatedToken", pm.response.json().token);',
            ],
        ),
        request(
            "S03 Escalated token must not access admin API",
            "PUT",
            "/api/admin/orders/{{escalationOrderId}}/status",
            token="{{escalatedToken}}",
            body={"status": "confirmed"},
            tests=[
                'pm.test("status 403", () => pm.response.to.have.status(403));',
            ],
        ),
        request(
            "S04 IDOR: anonymous read order",
            "GET",
            "/api/orders/{{gateOrderId}}",
            tests=[
                'pm.test("status 401 or 403", () => pm.expect([401, 403]).to.include(pm.response.code));',
            ],
        ),
    ],
)

known_bugs = folder(
    "50_Known_Bugs",
    [
        request(
            "K01 Login must not leak password/reset_token",
            "POST",
            "/api/login",
            body={"email": "{{userEmail}}", "password": "{{userPassword}}"},
            tests=[
                'pm.test("status 200", () => pm.response.to.have.status(200));',
                "const body = pm.response.json();",
                'pm.test("user object has no password", () => pm.expect(body.user).to.not.have.property("password"));',
                'pm.test("user object has no reset_token", () => pm.expect(body.user).to.not.have.property("reset_token"));',
            ],
        ),
    ],
)

collection = {
    "info": {
        "name": "EShop_HW06",
        "description": (
            "HW06 API Testing - EShop. Baseline collection: collection-level "
            "X-Student-Id, 00_Gate for CI, and folders for Login/Checkout/"
            "Admin Order Status/Security Chains/Known Bugs. Expand to 35+ "
            "cases per API during the Generate/Audit/Extend phases."
        ),
        "schema": "https://schema.getpostman.com/json/collection/v2.1.0/collection.json",
    },
    "variable": [
        {"key": "adminToken", "value": ""},
        {"key": "userToken", "value": ""},
        {"key": "escalationEmail", "value": ""},
        {"key": "escalationUserToken", "value": ""},
        {"key": "escalatedToken", "value": ""},
        {"key": "gateOrderId", "value": ""},
        {"key": "checkoutOrderId", "value": ""},
        {"key": "canceledOrderId", "value": ""},
        {"key": "escalationOrderId", "value": ""},
    ],
    "event": [
        {
            "listen": "prerequest",
            "script": {
                "type": "text/javascript",
                "exec": [
                    'const studentId = pm.environment.get("studentId") || pm.collectionVariables.get("studentId");',
                    'if (!studentId) { throw new Error("Missing studentId environment variable"); }',
                    "pm.request.headers.upsert({",
                    '  key: "X-Student-Id",',
                    "  value: String(studentId)",
                    "});",
                ],
            },
        }
    ],
    "item": [gate, login, checkout, admin, security, known_bugs],
}


if __name__ == "__main__":
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(collection, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Wrote {OUT}")
