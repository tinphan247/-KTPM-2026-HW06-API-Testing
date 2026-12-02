#!/usr/bin/env python3
"""Extract failed assertions and request/response evidence from a Newman JSON report."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT / "newman" / "newman-full.json"
OUT_MD = ROOT / "reports" / "newman-failures.md"
OUT_JSON = ROOT / "evidence" / "newman-failures.json"
HEADER_AUDIT = ROOT / "evidence" / "header-audit.txt"


def response_body(execution: dict) -> str:
    stream = execution.get("response", {}).get("stream", {})
    data = stream.get("data")
    if isinstance(data, list):
        try:
            return bytes(data).decode("utf-8", errors="replace")
        except Exception:
            return "<unable to decode>"
    return ""


def request_url(request: dict) -> str:
    url = request.get("url", {})
    if isinstance(url, str):
        return url
    if url.get("raw"):
        return url["raw"]
    protocol = url.get("protocol", "http")
    host = ".".join(url.get("host", []))
    port = url.get("port")
    path = "/".join(url.get("path", []))
    authority = f"{host}:{port}" if port else host
    return f"{protocol}://{authority}/{path}"


def header_value(headers: list[dict], name: str) -> str | None:
    for h in headers or []:
        if h.get("key", "").lower() == name.lower():
            return h.get("value")
    return None


def main() -> None:
    report = json.loads(REPORT.read_text(encoding="utf-8"))
    executions = report["run"]["executions"]

    failures = []
    missing_header = []
    for execution in executions:
        request = execution.get("request", {})
        headers = request.get("header", [])
        student_id = header_value(headers, "X-Student-Id")
        if not student_id:
            missing_header.append(execution.get("item", {}).get("name", "?"))

        failed = [
            a
            for a in execution.get("assertions", [])
            if a.get("error")
        ]
        if not failed:
            continue

        failures.append(
            {
                "request": execution.get("item", {}).get("name"),
                "method": request.get("method"),
                "url": request_url(request),
                "x_student_id": student_id,
                "request_body": request.get("body", {}).get("raw", ""),
                "response_code": execution.get("response", {}).get("code"),
                "response_body": response_body(execution),
                "failed_assertions": [
                    {
                        "assertion": a.get("assertion"),
                        "message": a.get("error", {}).get("message"),
                    }
                    for a in failed
                ],
            }
        )

    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(
        json.dumps(
            {
                "total_requests": len(executions),
                "missing_x_student_id": missing_header,
                "failures": failures,
            },
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )

    lines = [
        "# Newman failures — request/response evidence",
        "",
        f"- Total requests: **{len(executions)}**",
        f"- Requests missing `X-Student-Id`: **{len(missing_header)}**",
        f"- Failed requests: **{len(failures)}**",
        "",
    ]
    for index, failure in enumerate(failures, start=1):
        lines += [
            f"## {index}. {failure['request']}",
            "",
            f"- **Request:** `{failure['method']} {failure['url']}`",
            f"- **X-Student-Id:** `{failure['x_student_id']}`",
            f"- **Response code:** `{failure['response_code']}`",
            "",
            "**Failed assertions**",
            "",
        ]
        for assertion in failure["failed_assertions"]:
            lines.append(
                f"- `{assertion['assertion']}` — {assertion['message']}"
            )
        lines += [
            "",
            "**Request body**",
            "",
            "```json",
            failure["request_body"] or "<empty>",
            "```",
            "",
            "**Response body**",
            "",
            "```json",
            failure["response_body"] or "<empty>",
            "```",
            "",
        ]

    OUT_MD.parent.mkdir(parents=True, exist_ok=True)
    OUT_MD.write_text("\n".join(lines), encoding="utf-8")

    HEADER_AUDIT.write_text(
        "\n".join(
            [
                f"total_requests={len(executions)}",
                f"missing_x_student_id={len(missing_header)}",
                "missing=" + ", ".join(missing_header) if missing_header else "missing=none",
            ]
        )
        + "\n",
        encoding="utf-8",
    )

    print(f"Wrote {OUT_MD}")
    print(f"Wrote {OUT_JSON}")
    print(f"Missing X-Student-Id: {len(missing_header)}")


if __name__ == "__main__":
    main()
