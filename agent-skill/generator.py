#!/usr/bin/env python3
"""EShop API test generator.

This is the executable part of the `eshop-api-test-generator` skill. It reads a
curated domain model (derived from the SUT specification and requirements),
expands parameter partitions / state transitions / security cases, and emits:

  - testcases.csv
  - testcases.md
  - postman_collection.json

The generator is deterministic. It does not call an LLM at runtime and does not
fabricate execution results: every generated case is marked `PENDING` until a
human audits it and runs it against the SUT.

Usage:
  python generator.py --list-apis
  python generator.py --api "POST /api/login" --out out/login
  python generator.py --api "PUT /api/admin/orders/:id/status" --out out/admin
"""
from __future__ import annotations

import argparse
import copy
import csv
import json
import re
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent
DEFAULT_MODEL = ROOT / "models" / "eshop.json"

CSV_COLUMNS = [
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


def load_model(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def api_meta(model: dict[str, Any], api: str) -> dict[str, Any]:
    if api not in model["apis"]:
        raise SystemExit(
            f"Unknown API: {api}\nAvailable:\n  - "
            + "\n  - ".join(model["apis"].keys())
        )
    return model["apis"][api]


def split_api(api: str) -> tuple[str, str]:
    method, path = api.split(" ", 1)
    return method.upper(), path


def token_for(path: str) -> str | None:
    if path.startswith("/api/login"):
        return None
    if path.startswith("/api/checkout"):
        return "{{userToken}}"
    if path.startswith("/api/admin/"):
        return "{{adminToken}}"
    return "{{userToken}}"


def case(
    *,
    tc_id: str,
    api: str,
    meta: dict[str, Any],
    title: str,
    technique: str,
    priority: str,
    method: str,
    path: str,
    body: Any = None,
    raw_body: str | None = None,
    token: str | None = None,
    content_type: str = "application/json",
    expected_status: int | str,
    expected_assertion: str = "",
    preconditions: str = "",
    note: str = "",
) -> dict[str, Any]:
    return {
        "TC_ID": tc_id,
        "API": api,
        "FR": ",".join(meta.get("fr", [])),
        "SEC": ",".join(meta.get("sec", [])),
        "Title": title,
        "Technique": technique,
        "Priority": priority,
        "Preconditions": preconditions or meta.get("auth", ""),
        "Method": method,
        "Endpoint": path,
        "Token": token or "",
        "ContentType": content_type,
        "RequestBody": raw_body
        if raw_body is not None
        else (json.dumps(body, ensure_ascii=False) if body is not None else ""),
        "ExpectedStatus": str(expected_status),
        "ExpectedAssertion": expected_assertion,
        "Origin": "AI-generated",
        "AuditLabel": "PENDING",
        "AuditReason": "",
        "Notes": note,
    }


def generate_cases(api: str, model: dict[str, Any], min_cases: int = 35) -> list[dict]:
    meta = api_meta(model, api)
    method, path = split_api(api)
    path_template = meta.get("path_template", path)
    base_body = copy.deepcopy(meta.get("base_body", {}))
    token = token_for(path)
    cases: list[dict] = []
    seen: set[tuple] = set()

    def add(c: dict) -> None:
        key = (
            c["Method"],
            c["Endpoint"],
            c["RequestBody"],
            c["ExpectedStatus"],
            c["Title"],
        )
        if key not in seen:
            seen.add(key)
            cases.append(c)

    # 1. Parameter partitions / boundaries / type variants.
    for param in meta.get("params", []):
        if param.get("location", "body") != "body":
            continue
        for value in param.get("values", []):
            body = copy.deepcopy(base_body)
            if value.get("omit"):
                body.pop(param["name"], None)
            else:
                body[param["name"]] = value.get("value")
            add(
                case(
                    tc_id="",
                    api=api,
                    meta=meta,
                    title=f"{param['name']} = {value['label']}",
                    technique=value.get("technique", "EP"),
                    priority=value.get("priority", "P1"),
                    method=method,
                    path=path_template,
                    body=body,
                    token=token,
                    expected_status=value["status"],
                    note=value.get("note", ""),
                )
            )

    # 2. Whole-body variants (malformed JSON, wrong content type, extra fields).
    for variant in meta.get("body_variants", []):
        raw = variant.get("raw_body")
        body = variant.get("body")
        add(
            case(
                tc_id="",
                api=api,
                meta=meta,
                title=f"body: {variant['label']}",
                technique=variant.get("technique", "Error Guessing"),
                priority=variant.get("priority", "P2"),
                method=method,
                path=path_template,
                body=body,
                raw_body=raw,
                token=token,
                content_type=variant.get("content_type", "application/json"),
                expected_status=variant["status"],
                note=variant.get("note", ""),
            )
        )

    # 3. State transitions (admin order status).
    for transition in meta.get("transitions", []):
        add(
            case(
                tc_id="",
                api=api,
                meta=meta,
                title=f"transition {transition['from']} -> {transition['to']}",
                technique="State Transition",
                priority="P0" if transition["status"] >= 400 else "P1",
                method=method,
                path=path_template,
                body={"status": transition["to"]},
                token=token,
                expected_status=transition["status"],
                preconditions=(
                    f"Fixture order in state '{transition['from']}' "
                    f"(orderId in environment)."
                ),
                note=f"FR-10: {transition['from']} -> {transition['to']}",
            )
        )

    # 4. Explicit semantic / security / schema / concurrency cases.
    for extra in meta.get("extra_cases", []):
        req = extra.get("request", {})
        add(
            case(
                tc_id="",
                api=api,
                meta=meta,
                title=extra["title"],
                technique=extra.get("technique", "Error Guessing"),
                priority=extra.get("priority", "P1"),
                method=req.get("method", method).upper(),
                path=req.get("path", path_template),
                body=req.get("body"),
                raw_body=req.get("raw_body"),
                token=extra.get("token", token),
                content_type=req.get("content_type", "application/json"),
                expected_status=extra["expected"]["status"],
                expected_assertion=extra["expected"].get("assert", ""),
                preconditions=extra.get("preconditions", ""),
                note=extra.get("note", ""),
            )
        )

    # 5. Generic error-guessing cases to reach the minimum count.
    generic = [
        (
            f"{method} with empty body",
            {"raw_body": "", "status": 400},
            "BVA",
            "P2",
        ),
        (
            f"{method} with wrong content type",
            {"raw_body": "{}", "content_type": "text/plain", "status": 415},
            "Error Guessing",
            "P2",
        ),
        (
            f"{method} with extra unknown field",
            {"body": {**base_body, "__unknown": "x"}, "status": "200 or 400"},
            "Error Guessing",
            "P2",
        ),
        (
            f"{method} with very large body",
            {"raw_body": json.dumps({"padding": "x" * 20000}), "status": "400 or 413"},
            "BVA",
            "P2",
        ),
        (
            f"{method} with null body",
            {"raw_body": "null", "status": 400},
            "BVA",
            "P2",
        ),
    ]
    for title, payload, technique, priority in generic:
        if len(cases) >= min_cases:
            break
        add(
            case(
                tc_id="",
                api=api,
                meta=meta,
                title=title,
                technique=technique,
                priority=priority,
                method=method,
                path=path_template,
                body=payload.get("body"),
                raw_body=payload.get("raw_body"),
                token=token,
                content_type=payload.get("content_type", "application/json"),
                expected_status=payload["status"],
            )
        )

    for index, c in enumerate(cases, start=1):
        c["TC_ID"] = f"{meta['id_prefix']}-{index:03d}"

    return cases


def write_csv(cases: list[dict], out: Path) -> None:
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", newline="", encoding="utf-8-sig") as fh:
        writer = csv.DictWriter(fh, fieldnames=CSV_COLUMNS)
        writer.writeheader()
        writer.writerows(cases)


def write_markdown(cases: list[dict], out: Path, api: str) -> None:
    lines = [
        f"# Generated test cases — {api}",
        "",
        f"Total: **{len(cases)}** cases. All cases are `PENDING` until human audit.",
        "",
        "| TC_ID | Title | Technique | Priority | Expected |",
        "|---|---|---|---|---|",
    ]
    for c in cases:
        lines.append(
            f"| {c['TC_ID']} | {c['Title']} | {c['Technique']} | "
            f"{c['Priority']} | {c['ExpectedStatus']} |"
        )
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")


def postman_item(c: dict) -> dict:
    headers = [{"key": "Content-Type", "value": c["ContentType"]}]
    if c["Token"]:
        headers.append({"key": "Authorization", "value": f"Bearer {c['Token']}"})

    request: dict[str, Any] = {
        "method": c["Method"],
        "header": headers,
        "url": {
            "raw": "{{baseUrl}}" + c["Endpoint"],
            "host": ["{{baseUrl}}"],
            "path": [p for p in c["Endpoint"].strip("/").split("/") if p],
        },
    }
    if c["RequestBody"]:
        request["body"] = {
            "mode": "raw",
            "raw": c["RequestBody"],
            "options": {"raw": {"language": "json"}},
        }

    tests = [
        f'pm.test("expected status {c["ExpectedStatus"]}", () => {{',
        f'  pm.expect(pm.response.code).to.be.oneOf([{_status_list(c["ExpectedStatus"])}]);',
        "});",
    ]
    if c["ExpectedAssertion"]:
        tests.append(f'// TODO(human): {c["ExpectedAssertion"]}')

    return {
        "name": f'{c["TC_ID"]} - {c["Title"]}',
        "event": [
            {
                "listen": "test",
                "script": {"type": "text/javascript", "exec": tests},
            }
        ],
        "request": request,
    }


def _status_list(expected: str) -> str:
    numbers = [int(n) for n in re.findall(r"\d{3}", expected)]
    return ", ".join(str(n) for n in numbers) if numbers else "200"


def write_postman(cases: list[dict], out: Path, api: str) -> None:
    collection = {
        "info": {
            "name": f"Generated - {api}",
            "schema": "https://schema.getpostman.com/json/collection/v2.1.0/collection.json",
            "description": (
                "Generated by agent-skill/generator.py. Cases are PENDING "
                "human audit; expected statuses come from the domain model."
            ),
        },
        "event": [
            {
                "listen": "prerequest",
                "script": {
                    "type": "text/javascript",
                    "exec": [
                        'const studentId = pm.environment.get("studentId");',
                        'if (!studentId) { throw new Error("Missing studentId"); }',
                        "pm.request.headers.upsert({",
                        '  key: "X-Student-Id",',
                        "  value: String(studentId)",
                        "});",
                    ],
                },
            }
        ],
        "item": [
            {
                "name": api,
                "item": [postman_item(c) for c in cases],
            }
        ],
    }
    out.write_text(json.dumps(collection, ensure_ascii=False, indent=2), encoding="utf-8")


def check_spec(spec: Path, api: str) -> None:
    if not spec.exists():
        print(f"[warn] Spec not found: {spec}")
        return
    text = spec.read_text(encoding="utf-8", errors="replace")
    _, path = split_api(api)
    if path not in text:
        print(f"[warn] Endpoint {path} not found in {spec}; generated from model.")


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate EShop API test cases.")
    parser.add_argument("--model", type=Path, default=DEFAULT_MODEL)
    parser.add_argument("--spec", type=Path, default=Path("api_specification.md"))
    parser.add_argument("--requirements", type=Path, default=Path("README.md"))
    parser.add_argument("--api", help='e.g. "POST /api/login"')
    parser.add_argument("--out", type=Path, default=Path("out"))
    parser.add_argument("--format", default="csv,md,postman")
    parser.add_argument("--min-cases", type=int, default=35)
    parser.add_argument("--list-apis", action="store_true")
    args = parser.parse_args()

    model = load_model(args.model)
    if args.list_apis:
        for name in model["apis"]:
            print(name)
        return
    if not args.api:
        parser.error("--api is required (or use --list-apis)")

    check_spec(args.spec, args.api)
    cases = generate_cases(args.api, model, min_cases=args.min_cases)
    if len(cases) < args.min_cases:
        raise SystemExit(
            f"Only {len(cases)} cases generated, below minimum {args.min_cases}. "
            "Add more partitions/extra cases to the model."
        )

    args.out.mkdir(parents=True, exist_ok=True)
    formats = {f.strip().lower() for f in args.format.split(",") if f.strip()}
    if "csv" in formats:
        write_csv(cases, args.out / "testcases.csv")
    if "md" in formats:
        write_markdown(cases, args.out / "testcases.md", args.api)
    if "postman" in formats:
        write_postman(cases, args.out / "postman_collection.json", args.api)

    print(f"Generated {len(cases)} cases for {args.api} -> {args.out}")
    print(f"  CSV:     {args.out / 'testcases.csv'}")
    print(f"  Markdown:{args.out / 'testcases.md'}")
    print(f"  Postman: {args.out / 'postman_collection.json'}")
    print("All cases are PENDING human audit.")


if __name__ == "__main__":
    main()
