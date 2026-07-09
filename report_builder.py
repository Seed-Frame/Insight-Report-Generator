"""
Turns the structured report dict returned by Claude into a formatted,
client-ready Word document (.docx).

Only used for its export function, build_docx(). Kept separate from
app.py so you can test/tweak formatting without touching the UI code.
"""

from io import BytesIO
from datetime import date

from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH

ACCENT_COLOR = RGBColor(0x1F, 0x3A, 0x5F)  # dark navy, generic "professional report" accent


def _add_heading(doc, text, size=16, color=ACCENT_COLOR, space_before=18, space_after=8):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(space_before)
    p.paragraph_format.space_after = Pt(space_after)
    run = p.add_run(text)
    run.bold = True
    run.font.size = Pt(size)
    run.font.color.rgb = color
    return p


def _add_body(doc, text, size=11):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(8)
    run = p.add_run(text)
    run.font.size = Pt(size)
    return p


def _add_bullets(doc, items, size=11):
    for item in items:
        p = doc.add_paragraph(style="List Bullet")
        run = p.add_run(item)
        run.font.size = Pt(size)


def build_docx(report: dict, client_name: str = "", industry: str = "") -> BytesIO:
    """
    report: dict matching the schema in prompts.py (title, executive_summary,
    key_findings, insights, recommendations, methodology).
    Returns an in-memory BytesIO of the finished .docx file.
    """
    doc = Document()

    # Cover-style title block
    title_p = doc.add_paragraph()
    title_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    title_run = title_p.add_run(report.get("title", "Market Research Report"))
    title_run.bold = True
    title_run.font.size = Pt(24)
    title_run.font.color.rgb = ACCENT_COLOR

    subtitle_bits = [b for b in [client_name, industry] if b]
    if subtitle_bits:
        sub_p = doc.add_paragraph()
        sub_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        sub_run = sub_p.add_run(" | ".join(subtitle_bits))
        sub_run.font.size = Pt(12)
        sub_run.italic = True

    date_p = doc.add_paragraph()
    date_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    date_run = date_p.add_run(date.today().strftime("%B %d, %Y"))
    date_run.font.size = Pt(10)
    date_run.font.color.rgb = RGBColor(0x66, 0x66, 0x66)

    doc.add_paragraph()  # spacer

    # Executive summary
    _add_heading(doc, "Executive Summary")
    _add_body(doc, report.get("executive_summary", ""))

    # Key findings
    if report.get("key_findings"):
        _add_heading(doc, "Key Findings")
        _add_bullets(doc, report["key_findings"])

    # Insights (each with its own sub-heading)
    if report.get("insights"):
        _add_heading(doc, "Insights")
        for item in report["insights"]:
            _add_heading(doc, item.get("heading", ""), size=13, space_before=10, space_after=4)
            _add_body(doc, item.get("body", ""))

    # Recommendations
    if report.get("recommendations"):
        _add_heading(doc, "Recommendations")
        _add_bullets(doc, report["recommendations"])

    # Methodology
    if report.get("methodology"):
        _add_heading(doc, "Methodology")
        _add_body(doc, report["methodology"])

    # Footer note
    doc.add_paragraph()
    footer_p = doc.add_paragraph()
    footer_run = footer_p.add_run("Prepared using AI-assisted analysis of client-supplied research material.")
    footer_run.font.size = Pt(8)
    footer_run.italic = True
    footer_run.font.color.rgb = RGBColor(0x99, 0x99, 0x99)

    buffer = BytesIO()
    doc.save(buffer)
    buffer.seek(0)
    return buffer
