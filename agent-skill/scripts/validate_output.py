#!/usr/bin/env python3
"""Validate generated test cases before human review."""
from __future__ import annotations

import argparse
import csv
from pathlib import Path

REQUIRED = [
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
    "RequestBody",
    "ExpectedStatus",
    "Origin",
    "AuditLabel",
]


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--csv", type=Path, required=True)
    parser.add_argument("--min", type=int, default=35)
    args = parser.parse_args()

    with args.csv.open(encoding="utf-8-sig", newline="") as fh:
        rows = list(csv.DictReader(fh))

    errors: list[str] = []
    if len(rows) < args.min:
        errors.append(f"only {len(rows)} cases; minimum is {args.min}")

    header = rows[0].keys() if rows else []
    for col in REQUIRED:
        if col not in header:
            errors.append(f"missing column: {col}")

    ids = [r.get("TC_ID", "") for r in rows]
    if len(ids) != len(set(ids)):
        errors.append("duplicate TC_ID values")

    for r in rows:
        tc = r.get("TC_ID", "<no-id>")
        if r.get("AuditLabel") not in {"PENDING", "VALID", "INVALID", "INCOMPLETE"}:
            errors.append(f"{tc}: invalid AuditLabel={r.get('AuditLabel')!r}")
        if not r.get("Title"):
            errors.append(f"{tc}: empty title")
        if not r.get("FR") and not r.get("SEC"):
            errors.append(f"{tc}: no FR/SEC traceability")
        if not r.get("ExpectedStatus"):
            errors.append(f"{tc}: missing expected status")

    if errors:
        print("VALIDATION FAILED")
        for e in errors:
            print(f"  - {e}")
        raise SystemExit(1)

    print(f"OK: {len(rows)} cases, columns and traceability present.")


if __name__ == "__main__":
    main()
