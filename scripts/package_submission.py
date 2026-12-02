#!/usr/bin/env python3
"""Package the submission zip with the required naming convention.

  <StudentID>_HW06_AI_API_<SelfAssessedGrade>.zip

Usage:
  python scripts/package_submission.py --grade 86
"""
from __future__ import annotations

import argparse
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STUDENT_ID = "23120372"

EXCLUDE_DIRS = {
    ".git",
    ".github/workflows/.cache",
    "eshop-sut",
    "node_modules",
    "__pycache__",
    ".venv",
    ".vscode",
    ".idea",
    "dist",
}
EXCLUDE_SUFFIXES = {".sqlite", ".log", ".pyc", ".zip"}
EXCLUDE_NAMES = {"2026.HW06.API Testing_En.pdf", ".DS_Store", "Thumbs.db"}


def should_skip(path: Path) -> bool:
    parts = set(path.parts)
    if parts & EXCLUDE_DIRS:
        return True
    if path.suffix in EXCLUDE_SUFFIXES:
        return True
    if path.name in EXCLUDE_NAMES:
        return True
    return False


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--grade", default="86", help="Self-assessed grade, 3 digits")
    parser.add_argument("--out-dir", type=Path, default=ROOT / "dist")
    args = parser.parse_args()

    grade = str(args.grade).zfill(3)
    zip_name = f"{STUDENT_ID}_HW06_AI_API_{grade}.zip"
    args.out_dir.mkdir(parents=True, exist_ok=True)
    zip_path = args.out_dir / zip_name

    files = []
    for path in ROOT.rglob("*"):
        if path.is_dir():
            continue
        rel = path.relative_to(ROOT)
        if should_skip(rel):
            continue
        files.append((path, rel))

    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
        for path, rel in sorted(files, key=lambda item: str(item[1])):
            zf.write(path, rel.as_posix())

    print(f"Wrote {zip_path} ({zip_path.stat().st_size} bytes)")
    print(f"Files: {len(files)}")
    print(f"Name : {zip_name}")


if __name__ == "__main__":
    main()
