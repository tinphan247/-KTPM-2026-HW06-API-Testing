#!/usr/bin/env python3
"""Build a small data-driven Postman collection for the login API.

Newman runs it with:
  newman run postman/data-driven/login_data_driven.postman_collection.json \
    -d postman/data/login_cases.csv ...
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "postman" / "data-driven" / "login_data_driven.postman_collection.json"

collection = {
    "info": {
        "name": "EShop Login - Data Driven",
        "schema": "https://schema.getpostman.com/json/collection/v2.1.0/collection.json",
        "description": "One request, many rows from postman/data/login_cases.csv.",
    },
    "event": [
        {
            "listen": "prerequest",
            "script": {
                "type": "text/javascript",
                "exec": [
                    'const studentId = pm.environment.get("studentId");',
                    'if (!studentId) { throw new Error("Missing studentId"); }',
                    'pm.request.headers.upsert({ key: "X-Student-Id", value: String(studentId) });',
                ],
            },
        }
    ],
    "item": [
        {
            "name": "DD Login",
            "event": [
                {
                    "listen": "test",
                    "script": {
                        "type": "text/javascript",
                        "exec": [
                            'const expected = Number(pm.iterationData.get("expectedStatus"));',
                            'pm.test(`status ${expected}`, () => pm.response.to.have.status(expected));',
                            'const expectedError = pm.iterationData.get("expectedError");',
                            'if (expectedError) {',
                            '  pm.test("error message", () => {',
                            '    pm.expect(pm.response.json().error).to.include(expectedError);',
                            '  });',
                            '}',
                        ],
                    },
                }
            ],
            "request": {
                "method": "POST",
                "header": [{"key": "Content-Type", "value": "application/json"}],
                "body": {
                    "mode": "raw",
                    "raw": '{\n  "email": "{{email}}",\n  "password": "{{password}}"\n}',
                    "options": {"raw": {"language": "json"}},
                },
                "url": {
                    "raw": "{{baseUrl}}/api/login",
                    "host": ["{{baseUrl}}"],
                    "path": ["api", "login"],
                },
            },
        }
    ],
}

OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_text(json.dumps(collection, ensure_ascii=False, indent=2), encoding="utf-8")
print(f"Wrote {OUT}")
