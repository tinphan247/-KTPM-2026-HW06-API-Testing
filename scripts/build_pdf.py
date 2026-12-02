#!/usr/bin/env python3
"""Convert the HW06 Markdown report to a Vietnamese-safe PDF.

Uses ReportLab directly (Arial TTF) instead of xhtml2pdf so that Vietnamese
diacritics render correctly. Supports the subset of Markdown used by the
report: headings, paragraphs, bullet/numbered lists, fenced code, blockquotes
and pipe tables.

Usage:
  python scripts/build_pdf.py
  python scripts/build_pdf.py reports/HW06_Report.md reports/HW06_Report.pdf
"""
from __future__ import annotations

import html
import re
import sys
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import cm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    BaseDocTemplate,
    Frame,
    PageTemplate,
    Paragraph,
    Preformatted,
    Spacer,
    Table,
    TableStyle,
)

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_MD = ROOT / "reports" / "HW06_Report.md"
DEFAULT_PDF = ROOT / "reports" / "HW06_Report.pdf"

FONT_DIR = Path("C:/Windows/Fonts")
FONTS = {
    "Arial": FONT_DIR / "arial.ttf",
    "Arial-Bold": FONT_DIR / "arialbd.ttf",
    "Arial-Italic": FONT_DIR / "ariali.ttf",
    "Arial-BoldItalic": FONT_DIR / "arialbi.ttf",
}

PRIMARY = colors.HexColor("#1F4E78")
LIGHT = colors.HexColor("#F2F2F2")
GRID = colors.HexColor("#BBBBBB")


def register_fonts() -> None:
    for name, path in FONTS.items():
        if path.exists():
            pdfmetrics.registerFont(TTFont(name, str(path)))
    if not FONTS["Arial"].exists():
        raise SystemExit("Arial.ttf not found; cannot embed Vietnamese font")
    pdfmetrics.registerFontFamily(
        "Arial",
        normal="Arial",
        bold="Arial-Bold",
        italic="Arial-Italic",
        boldItalic="Arial-BoldItalic",
    )


def inline(text: str) -> str:
    """Escape XML then apply the inline Markdown we use."""
    text = html.escape(text.strip(), quote=False)
    text = re.sub(r"`([^`]+)`", r"<font face='Arial'>\1</font>", text)
    text = re.sub(r"\*\*([^*]+)\*\*", r"<b>\1</b>", text)
    text = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r"\1", text)
    text = text.replace("—", "-").replace("–", "-")
    return text


def styles() -> dict[str, ParagraphStyle]:
    base = ParagraphStyle(
        "base", fontName="Arial", fontSize=9.5, leading=13.5,
        alignment=TA_LEFT, spaceAfter=3,
    )
    return {
        "body": base,
        "h1": ParagraphStyle(
            "h1", parent=base, fontName="Arial-Bold", fontSize=18,
            leading=22, textColor=PRIMARY, spaceAfter=10,
        ),
        "h2": ParagraphStyle(
            "h2", parent=base, fontName="Arial-Bold", fontSize=13,
            leading=17, textColor=PRIMARY, spaceBefore=12, spaceAfter=6,
        ),
        "h3": ParagraphStyle(
            "h3", parent=base, fontName="Arial-Bold", fontSize=11,
            leading=14, textColor=colors.HexColor("#333333"),
            spaceBefore=8, spaceAfter=3,
        ),
        "bullet": ParagraphStyle(
            "bullet", parent=base, leftIndent=14, bulletIndent=4, spaceAfter=1,
            bulletFontName="Arial",
        ),
        "code": ParagraphStyle(
            "code", parent=base, fontName="Arial", fontSize=7.5,
            leading=9.5, backColor=LIGHT, borderColor=GRID, borderWidth=0.5,
            borderPadding=4, spaceBefore=3, spaceAfter=6,
        ),
        "quote": ParagraphStyle(
            "quote", parent=base, leftIndent=10, textColor=colors.HexColor("#444444"),
        ),
        "cell": ParagraphStyle(
            "cell", parent=base, fontSize=8, leading=10, spaceAfter=0,
        ),
        "head": ParagraphStyle(
            "head", parent=base, fontName="Arial-Bold", fontSize=8,
            leading=10, textColor=colors.white, spaceAfter=0,
        ),
    }


def split_table_row(line: str) -> list[str]:
    return [c.strip() for c in line.strip().strip("|").split("|")]


def is_separator(line: str) -> bool:
    return bool(re.match(r"^\s*\|?[\s:|-]+\|[\s:|-]*$", line)) and "-" in line


def build_table(lines: list[str], st: dict[str, ParagraphStyle], width: float):
    rows = [split_table_row(line) for line in lines if not is_separator(line)]
    if not rows:
        return None
    cols = max(len(r) for r in rows)
    rows = [r + [""] * (cols - len(r)) for r in rows]
    data = []
    for r_index, row in enumerate(rows):
        style = st["head"] if r_index == 0 else st["cell"]
        data.append([Paragraph(inline(cell), style) for cell in row])
    col_width = width / cols
    table = Table(data, colWidths=[col_width] * cols, repeatRows=1)
    table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), PRIMARY),
                ("GRID", (0, 0), (-1, -1), 0.4, GRID),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("LEFTPADDING", (0, 0), (-1, -1), 3),
                ("RIGHTPADDING", (0, 0), (-1, -1), 3),
                ("TOPPADDING", (0, 0), (-1, -1), 2),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 2),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F7F9FC")]),
            ]
        )
    )
    return table


def parse(md_text: str, st: dict[str, ParagraphStyle], width: float) -> list:
    flow = []
    lines = md_text.splitlines()
    i = 0
    while i < len(lines):
        line = lines[i]
        stripped = line.strip()

        if not stripped or stripped in {"---", "***", "___"}:
            i += 1
            continue

        if stripped.startswith("```"):
            i += 1
            block = []
            while i < len(lines) and not lines[i].strip().startswith("```"):
                block.append(lines[i])
                i += 1
            i += 1
            flow.append(Preformatted("\n".join(block), st["code"]))
            continue

        if stripped.startswith("|") and i + 1 < len(lines) and is_separator(lines[i + 1]):
            table_lines = [stripped]
            i += 2
            while i < len(lines) and lines[i].strip().startswith("|"):
                table_lines.append(lines[i].strip())
                i += 1
            table = build_table(table_lines, st, width)
            if table is not None:
                flow.append(table)
                flow.append(Spacer(1, 6))
            continue

        if stripped.startswith("#"):
            level = len(stripped) - len(stripped.lstrip("#"))
            text = stripped[level:].strip()
            key = {1: "h1", 2: "h2", 3: "h3"}.get(level, "h3")
            flow.append(Paragraph(inline(text), st[key]))
            i += 1
            continue

        if stripped.startswith(">"):
            flow.append(Paragraph(inline(stripped.lstrip("> ")), st["quote"]))
            i += 1
            continue

        if re.match(r"^[-*]\s+", stripped):
            flow.append(Paragraph(inline(re.sub(r"^[-*]\s+", "", stripped)), st["bullet"], bulletText="•"))
            i += 1
            continue

        if re.match(r"^\d+\.\s+", stripped):
            number, text = stripped.split(".", 1)
            flow.append(Paragraph(inline(text.strip()), st["bullet"], bulletText=f"{number}."))
            i += 1
            continue

        # Paragraph: gather consecutive non-special lines.
        para = [stripped]
        i += 1
        while i < len(lines):
            nxt = lines[i].strip()
            if (
                not nxt
                or nxt.startswith("#")
                or nxt.startswith("```")
                or nxt.startswith("|")
                or nxt.startswith(">")
                or re.match(r"^[-*]\s+", nxt)
                or re.match(r"^\d+\.\s+", nxt)
            ):
                break
            para.append(nxt)
            i += 1
        flow.append(Paragraph(inline(" ".join(para)), st["body"]))

    return flow


def add_page_number(canvas, doc) -> None:
    canvas.saveState()
    canvas.setFont("Arial", 7.5)
    canvas.setFillColor(colors.HexColor("#666666"))
    canvas.drawString(1.4 * cm, 0.8 * cm, "HW06 - 23120372 - Phan Trung Tin")
    canvas.drawRightString(A4[0] - 1.4 * cm, 0.8 * cm, f"Page {doc.page}")
    canvas.restoreState()


def convert(md_path: Path, pdf_path: Path) -> None:
    register_fonts()
    st = styles()
    doc = BaseDocTemplate(
        str(pdf_path),
        pagesize=A4,
        leftMargin=1.4 * cm,
        rightMargin=1.4 * cm,
        topMargin=1.4 * cm,
        bottomMargin=1.5 * cm,
        title="HW06 API Testing Report - 23120372",
        author="Phan Trung Tin",
    )
    frame = Frame(doc.leftMargin, doc.bottomMargin, doc.width, doc.height, id="main")
    doc.addPageTemplates(
        [PageTemplate(id="page", frames=[frame], onPage=add_page_number)]
    )
    flow = parse(md_path.read_text(encoding="utf-8"), st, doc.width)
    doc.build(flow)
    print(f"Wrote {pdf_path} ({pdf_path.stat().st_size} bytes)")


def main() -> None:
    md_path = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_MD
    pdf_path = Path(sys.argv[2]) if len(sys.argv) > 2 else DEFAULT_PDF
    convert(md_path, pdf_path)


if __name__ == "__main__":
    main()
