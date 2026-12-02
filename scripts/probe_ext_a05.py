#!/usr/bin/env python3
"""EXT-A05 concurrency probe: two admins update the same pending order simultaneously.

Expected by spec/state-machine:
  One request succeeds (200) and transitions pending -> confirmed;
  the second request sees confirmed and fails with 400 (confirmed -> confirmed invalid).

Usage:
  python scripts/probe_ext_a05.py [--base-url http://localhost:3000] [--write-evidence]
"""
from __future__ import annotations

import argparse
import json
import threading
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STUDENT_ID = "23120372"


def request_json(
    method: str,
    url: str,
    body: dict | None = None,
    token: str | None = None,
) -> tuple[int, dict | str]:
    headers = {
        "Content-Type": "application/json",
        "X-Student-Id": STUDENT_ID,
    }
    if token:
        headers["Authorization"] = f"Bearer {token}"
    data = json.dumps(body).encode("utf-8") if body is not None else None
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            raw = resp.read().decode("utf-8", errors="replace")
            try:
                return resp.status, json.loads(raw)
            except json.JSONDecodeError:
                return resp.status, raw
    except urllib.error.HTTPError as exc:
        raw = exc.read().decode("utf-8", errors="replace")
        try:
            return exc.code, json.loads(raw)
        except json.JSONDecodeError:
            return exc.code, raw


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--base-url", default="http://localhost:3000")
    parser.add_argument("--write-evidence", action="store_true")
    args = parser.parse_args()
    base = args.base_url.rstrip("/")

    # 1. Login user & admin
    status_u, user_login = request_json(
        "POST", f"{base}/api/login", {"email": "test@eshop.com", "password": "Test1234!"}
    )
    status_a, admin_login = request_json(
        "POST", f"{base}/api/login", {"email": "admin@eshop.com", "password": "Admin123!"}
    )
    if status_u != 200 or status_a != 200:
        raise SystemExit(f"Login failed: user={status_u}, admin={status_a}")

    user_token = user_login["token"]
    admin_token = admin_login["token"]

    # 2. Create a fresh pending order
    status_co, co = request_json(
        "POST",
        f"{base}/api/checkout",
        {"total_amount": 100000, "shipping_address": "EXT-A05 Concurrency Test"},
        token=user_token,
    )
    if status_co != 200 or "orderId" not in co:
        raise SystemExit(f"Checkout failed: {status_co} {co}")
    order_id = co["orderId"]

    # 3. Fire two simultaneous PUT /api/admin/orders/:id/status -> confirmed
    barrier = threading.Barrier(2)

    def worker(idx: int) -> tuple[int, int, dict | str]:
        barrier.wait(timeout=5)
        st, payload = request_json(
            "PUT",
            f"{base}/api/admin/orders/{order_id}/status",
            {"status": "confirmed"},
            token=admin_token,
        )
        return idx, st, payload

    with ThreadPoolExecutor(max_workers=2) as pool:
        results = sorted([f.result() for f in [pool.submit(worker, 1), pool.submit(worker, 2)]])

    _, order_after = request_json("GET", f"{base}/api/orders/{order_id}")

    statuses = [r[1] for r in results]
    race_detected = statuses == [200, 200]
    verdict = "FAIL (TOCTOU race: both returned 200)" if race_detected else (
        "PASS (1x 200, 1x 400)" if sorted(statuses) == [200, 400] else f"OBSERVED {statuses}"
    )

    lines = [
        "# EXT-A05 Concurrency Probe Evidence",
        "",
        f"- **Order ID:** `{order_id}` (created as `pending`)",
        f"- **Header:** `X-Student-Id: {STUDENT_ID}`",
        f"- **Concurrent calls:** 2x `PUT /api/admin/orders/{order_id}/status` with `{{\"status\": \"confirmed\"}}`",
        f"- **Worker 1:** `{results[0][1]}` — `{json.dumps(results[0][2], ensure_ascii=False)}`",
        f"- **Worker 2:** `{results[1][1]}` — `{json.dumps(results[1][2], ensure_ascii=False)}`",
        f"- **Final order state:** `{order_after.get('status') if isinstance(order_after, dict) else order_after}`",
        f"- **Verdict:** **{verdict}**",
    ]
    report = "\n".join(lines)
    print(report)

    if args.write_evidence:
        out = ROOT / "evidence" / "ext-a05-concurrency.md"
        out.write_text(report + "\n", encoding="utf-8")
        print(f"Wrote {out}")


if __name__ == "__main__":
    main()
