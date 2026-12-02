#!/usr/bin/env python3
"""Prove that every executed request carried X-Student-Id.

Reads the Newman JSON report and writes a per-request header audit plus a
small CSV that is easy to screenshot for the submission.
"""
from __future__ import annotations

import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT / "newman" / "newman-full.json"
OUT_MD = ROOT / "evidence" / "requests-with-headers.md"
OUT_CSV = ROOT / "evidence" / "requests-with-headers.csv"


def response_code(execution: dict) -> int | None:
    return execution.get("response", {}).get("code")


def main() -> None:
    report = json.loads(REPORT.read_text(encoding="utf-8"))
    executions = report["run"]["executions"]

    rows = []
    for index, execution in enumerate(executions, start=1):
        request = execution.get("request", {})
        headers = request.get("header", [])
        header_map = {h.get("key", "").lower(): h.get("value") for h in headers}
        rows.append(
            {
                "No": index,
                "Folder/Request": execution.get("item", {}).get("name", ""),
                "Method": request.get("method", ""),
                "Host": ".".join(request.get("url", {}).get("host", [])),
                "Path": "/" + "/".join(request.get("url", {}).get("path", [])),
                "X-Student-Id": header_map.get("x-student-id", ""),
                "Authorization": header_map.get("authorization", "(none)"),
                "Response": response_code(execution),
            }
        )

    OUT_CSV.parent.mkdir(parents=True, exist_ok=True)
    with OUT_CSV.open("w", newline="", encoding="utf-8-sig") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)

    missing = [r for r in rows if not r["X-Student-Id"]]
    foreign = [r for r in rows if r["Host"] not in {"localhost", "127.0.0.1"}]

    lines = [
        "# Request header audit",
        "",
        f"- Executed requests: **{len(rows)}**",
        f"- Requests with `X-Student-Id`: **{len(rows) - len(missing)}**",
        f"- Requests missing `X-Student-Id`: **{len(missing)}**",
        f"- Requests not targeting localhost/127.0.0.1: **{len(foreign)}**",
        "",
        "| # | Request | Method | Path | X-Student-Id | Auth | Status |",
        "|---|---|---|---|---|---|---|",
    ]
    for row in rows:
        auth = row["Authorization"]
        if auth and auth != "(none)":
            auth = "Bearer …" if auth.lower().startswith("bearer") else auth
        lines.append(
            f"| {row['No']} | {row['Folder/Request']} | {row['Method']} | "
            f"`{row['Path']}` | `{row['X-Student-Id'] or 'MISSING'}` | {auth} | "
            f"{row['Response']} |"
        )

    OUT_MD.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Wrote {OUT_MD}")
    print(f"Wrote {OUT_CSV}")
    print(f"Missing X-Student-Id: {len(missing)}")


if __name__ == "__main__":
    main()
