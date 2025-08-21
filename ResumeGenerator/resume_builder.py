from reportlab.lib.pagesizes import A4
from reportlab.lib import utils
from reportlab.pdfgen import canvas
from reportlab.lib.units import cm
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.colors import HexColor, black
from docx import Document
from docx.shared import Pt, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
from PIL import Image
import os, io, html

from data_model import ResumeData

PRIMARY = HexColor("#1f2937")  # slate-800
ACCENT = HexColor("#2563eb")   # blue-600

def _img_for_pdf(path, width=3*cm):
    try:
        img = utils.ImageReader(path)
        iw, ih = img.getSize()
        aspect = ih/float(iw)
        return img, width, width*aspect
    except Exception:
        return None, 0, 0

def export_pdf(data: ResumeData, out_path: str):
    doc = SimpleDocTemplate(out_path, pagesize=A4, leftMargin=2*cm, rightMargin=2*cm, topMargin=2*cm, bottomMargin=2*cm)
    story = []
    styles = getSampleStyleSheet()
    title_style = styles["Heading1"]
    title_style.textColor = PRIMARY
    title_style.fontSize = 20
    title_style.spaceAfter = 6

    subtitle = styles["Heading2"]
    subtitle.textColor = ACCENT
    subtitle.fontSize = 12
    subtitle.spaceAfter = 4

    normal = styles["BodyText"]
    normal.fontSize = 10
    normal.leading = 14

    # Header
    header_tbl_data = []
    left = [[Paragraph(f"<b>{html.escape(data.name)}</b>", title_style),
             Paragraph(html.escape(data.title), normal),
             Paragraph(f"{html.escape(data.email)} | {html.escape(data.phone)} | {html.escape(data.address)}", normal)]]
    if data.photo_path and os.path.exists(data.photo_path):
        img, w, h = _img_for_pdf(data.photo_path, width=3*cm)
        if img:
            header_tbl_data = [[left, img]]
            tbl = Table(header_tbl_data, colWidths=[12*cm, 3*cm])
        else:
            tbl = Table([left], colWidths=[15*cm])
    else:
        tbl = Table([left], colWidths=[15*cm])
    tbl.setStyle(TableStyle([("VALIGN",(0,0),(-1,-1),"TOP")]))
    story.append(tbl)
    story.append(Spacer(1, 10))

    # Summary
    if data.summary:
        story.append(Paragraph("Summary", subtitle))
        story.append(Paragraph(html.escape(data.summary), normal))
        story.append(Spacer(1, 6))

    # Skills
    if data.skills:
        story.append(Paragraph("Skills", subtitle))
        story.append(Paragraph(", ".join([html.escape(s) for s in data.skills]), normal))
        story.append(Spacer(1, 6))

    # Projects
    if data.projects:
        story.append(Paragraph("Projects", subtitle))
        for p in data.projects:
            story.append(Paragraph(f"• {html.escape(p)}", normal))
        story.append(Spacer(1, 6))

    # Experience
    if data.experience:
        story.append(Paragraph("Experience", subtitle))
        for e in data.experience:
            head = f"<b>{html.escape(e.role)}</b> — {html.escape(e.company)} ({html.escape(e.start)}–{html.escape(e.end)})"
            story.append(Paragraph(head, normal))
            if e.desc:
                story.append(Paragraph(html.escape(e.desc), normal))
            story.append(Spacer(1, 4))

    # Education
    if data.education:
        story.append(Paragraph("Education", subtitle))
        for ed in data.education:
            head = f"<b>{html.escape(ed.degree)}</b> — {html.escape(ed.institution)} ({html.escape(ed.start)}–{html.escape(ed.end)})"
            story.append(Paragraph(head, normal))
            if ed.desc:
                story.append(Paragraph(html.escape(ed.desc), normal))
            story.append(Spacer(1, 4))

    doc.build(story)

def export_docx(data: ResumeData, out_path: str):
    doc = Document()
    # Title
    t = doc.add_heading(data.name or "Your Name", level=0)
    t.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p = doc.add_paragraph()
    p.add_run(data.title or "").italic = True
    doc.add_paragraph(f"{data.email} | {data.phone} | {data.address}")

    # Photo (optional)
    if data.photo_path and os.path.exists(data.photo_path):
        try:
            doc.add_picture(data.photo_path, width=Inches(1.2))
        except Exception:
            pass

    # Summary
    if data.summary:
        doc.add_heading("Summary", level=1)
        doc.add_paragraph(data.summary)

    # Skills
    if data.skills:
        doc.add_heading("Skills", level=1)
        doc.add_paragraph(", ".join(data.skills))

    # Projects
    if data.projects:
        doc.add_heading("Projects", level=1)
        for pr in data.projects:
            doc.add_paragraph(pr, style="List Bullet")

    # Experience
    if data.experience:
        doc.add_heading("Experience", level=1)
        for e in data.experience:
            doc.add_paragraph(f"{e.role} — {e.company} ({e.start}–{e.end})").bold = False
            if e.desc:
                doc.add_paragraph(e.desc)

    # Education
    if data.education:
        doc.add_heading("Education", level=1)
        for ed in data.education:
            doc.add_paragraph(f"{ed.degree} — {ed.institution} ({ed.start}–{ed.end})")
            if ed.desc:
                doc.add_paragraph(ed.desc)

    doc.save(out_path)

def export_html(data: ResumeData, out_path: str, tmpl_path: str):
    # Simple inline templating without extra dependency
    safe = lambda s: html.escape(s or "")
    with open(tmpl_path, "r", encoding="utf-8") as f:
        tmpl = f.read()

    def li(items):
        return "".join([f"<li>{html.escape(x)}</li>" for x in items])

    exp_html = "".join([
        f"<div class='item'><div class='head'><b>{safe(e.role)}</b> — {safe(e.company)} <span class='time'>({safe(e.start)}–{safe(e.end)})</span></div>"
        f"<div class='desc'>{safe(e.desc)}</div></div>" for e in data.experience
    ])
    edu_html = "".join([
        f"<div class='item'><div class='head'><b>{safe(ed.degree)}</b> — {safe(ed.institution)} <span class='time'>({safe(ed.start)}–{safe(ed.end)})</span></div>"
        f"<div class='desc'>{safe(ed.desc)}</div></div>" for ed in data.education
    ])

    html_out = tmpl.format(
        name=safe(data.name),
        title=safe(data.title),
        contact=f"{safe(data.email)} | {safe(data.phone)} | {safe(data.address)}",
        summary=safe(data.summary),
        skills=", ".join([safe(s) for s in data.skills]),
        projects="".join([f"<li>{safe(p)}</li>" for p in data.projects]),
        experience=exp_html,
        education=edu_html,
        photo = data.photo_path if (data.photo_path and os.path.exists(data.photo_path)) else ""
    )
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(html_out)
