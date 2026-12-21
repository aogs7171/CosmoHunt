"""Shared formatting, OOXML helpers, typography, tables, figures, code/algorithm boxes,
and vertical height tracking for CosmoHunt_Major_Project_Report.docx.

Enforces all JECRC University rules from JU_Sample_Major_Project_Report.docx:
- A4 (210mm x 297mm), Left 1.5 in (3.81 cm), Top/Bottom/Right 1.0 in (2.54 cm)
- Section-level pagination (Unnumbered Cover, lowercase Roman Front Matter, Arabic Body)
- Chapter Title: TNR 18pt Bold Uppercase Centered
- H1: TNR 16pt Bold, 12pt before
- H2: TNR 14pt Bold, 12pt before
- H3: TNR 12pt Bold, 12pt before
- Body: TNR 12pt Regular, 1.5 line spacing, Justified
- Abstract: Heading TNR 16pt Bold Italic (24pt after), Body TNR 12pt Italic Justified
- Captions: Garamond 10pt Bold Centered (Table ABOVE, Figure BELOW)
"""

from __future__ import annotations

import math
from pathlib import Path
from typing import Dict, List, Optional, Tuple

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT, WD_TAB_LEADER
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Cm, Inches, Mm, Pt, RGBColor
from PIL import Image

ROOT_DIR = Path(__file__).resolve().parent.parent.parent
DIAGRAMS_DIR = ROOT_DIR / "docs" / "diagrams"
SCREENSHOTS_DIR = ROOT_DIR / "docs" / "screenshots"

# Colors
NAVY_HEX = "1E3A5F"
SLATE_HEADER_HEX = "D9E2EC"
ALT_ROW_HEX = "F8FAFC"
BORDER_HEX = "94A3B8"
CODE_BG_HEX = "F1F5F9"
ALGO_BG_HEX = "F8FAFC"
ALGO_BORDER_HEX = "1E3A5F"


class PageTracker:
    """Tracks estimated page numbers for TOC, List of Tables, and List of Figures,
    and records actual sections/tables/figures for clean dot-leader generation."""

    def __init__(self) -> None:
        # Printable area on A4 (297mm = 841.9pt) with 1in top/bottom (144pt) = ~697pt
        self.page_height_pt = 690.0
        self.printable_width_in = 5.77  # 8.27in - 1.5in - 1.0in
        self.current_section = "body"   # 'front' or 'body'
        self.page_num = 1
        self.y_pt = 0.0
        self.toc_entries: List[Tuple[int, str, int]] = []  # (level, title, page)
        self.lot_entries: List[Tuple[str, int]] = []       # (caption, page)
        self.lof_entries: List[Tuple[str, int]] = []       # (caption, page)

    def reset_for_body(self) -> None:
        self.current_section = "body"
        self.page_num = 1
        self.y_pt = 0.0

    def new_page(self) -> None:
        self.page_num += 1
        self.y_pt = 0.0

    def advance(self, height_pt: float) -> int:
        if self.y_pt + height_pt > self.page_height_pt and self.y_pt > 0:
            self.new_page()
        start_page = self.page_num
        self.y_pt += height_pt
        while self.y_pt > self.page_height_pt:
            self.y_pt -= self.page_height_pt
            self.page_num += 1
        return start_page

    def estimate_text_height(self, text: str, font_pt: float = 12.0, line_mult: float = 1.5,
                             chars_per_line: int = 76, before_pt: float = 0.0, after_pt: float = 6.0) -> float:
        lines = max(1, math.ceil(max(1, len(text)) / chars_per_line))
        return before_pt + lines * font_pt * line_mult + after_pt


def set_run_font(run, name: str = "Times New Roman", size_pt: float = 12.0,
                 bold: bool = False, italic: bool = False, color: Optional[RGBColor] = None) -> None:
    run.font.name = name
    run.font.size = Pt(size_pt)
    run.bold = bold
    run.italic = italic
    if color is not None:
        run.font.color.rgb = color
    rPr = run._element.get_or_add_rPr()
    rFonts = rPr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = OxmlElement("w:rFonts")
        rPr.insert(0, rFonts)
    rFonts.set(qn("w:ascii"), name)
    rFonts.set(qn("w:hAnsi"), name)
    rFonts.set(qn("w:cs"), name)
    rFonts.set(qn("w:eastAsia"), name)


def configure_a4_margins(section) -> None:
    section.page_width = Mm(210)
    section.page_height = Mm(297)
    section.left_margin = Inches(1.5)
    section.right_margin = Inches(1.0)
    section.top_margin = Inches(1.0)
    section.bottom_margin = Inches(1.0)
    section.header_distance = Inches(0.5)
    section.footer_distance = Inches(0.5)


def set_section_page_numbering(section, fmt: str = "decimal", start: int = 1, show_number: bool = True) -> None:
    """Configure section page numbering format ('lowerRoman' or 'decimal') and centered footer."""
    sectPr = section._sectPr
    for old in sectPr.findall(qn("w:pgNumType")):
        sectPr.remove(old)
    pgNumType = OxmlElement("w:pgNumType")
    pgNumType.set(qn("w:fmt"), fmt)
    pgNumType.set(qn("w:start"), str(start))
    sectPr.append(pgNumType)

    footer = section.footer
    footer.is_linked_to_previous = False
    p = footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)
    # Clear existing runs
    for child in list(p._element):
        if child.tag != qn("w:pPr"):
            p._element.remove(child)
    if show_number:
        add_field_run(p, "PAGE", font_name="Times New Roman", size_pt=11.0)


def add_field_run(paragraph, field_text: str, font_name: str = "Times New Roman", size_pt: float = 11.0) -> None:
    run_begin = paragraph.add_run()
    set_run_font(run_begin, font_name, size_pt)
    fldChar1 = parse_xml(r'<w:fldChar %s w:fldCharType="begin"/>' % nsdecls("w"))
    run_begin._r.append(fldChar1)

    run_instr = paragraph.add_run()
    set_run_font(run_instr, font_name, size_pt)
    instrText = parse_xml(r'<w:instrText %s xml:space="preserve"> %s </w:instrText>' % (nsdecls("w"), field_text))
    run_instr._r.append(instrText)

    run_sep = paragraph.add_run()
    set_run_font(run_sep, font_name, size_pt)
    fldChar2 = parse_xml(r'<w:fldChar %s w:fldCharType="separate"/>' % nsdecls("w"))
    run_sep._r.append(fldChar2)

    run_val = paragraph.add_run("1")
    set_run_font(run_val, font_name, size_pt)

    run_end = paragraph.add_run()
    set_run_font(run_end, font_name, size_pt)
    fldChar3 = parse_xml(r'<w:fldChar %s w:fldCharType="end"/>' % nsdecls("w"))
    run_end._r.append(fldChar3)


def enable_update_fields_on_open(doc: Document) -> None:
    settings = doc.settings.element
    if settings.find(qn("w:updateFields")) is None:
        uf = OxmlElement("w:updateFields")
        uf.set(qn("w:val"), "true")
        settings.append(uf)


def setup_base_styles(doc: Document) -> None:
    normal = doc.styles["Normal"]
    normal.font.name = "Times New Roman"
    normal.font.size = Pt(12)
    normal.paragraph_format.line_spacing = 1.5
    normal.paragraph_format.space_after = Pt(6)
    normal.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY

    for lvl, sz in [(1, 16), (2, 14), (3, 12)]:
        st = doc.styles[f"Heading {lvl}"]
        st.font.name = "Times New Roman"
        st.font.size = Pt(sz)
        st.font.bold = True
        st.font.color.rgb = RGBColor(0, 0, 0)
        st.paragraph_format.space_before = Pt(12)
        st.paragraph_format.space_after = Pt(6 if lvl == 1 else 4)
        st.paragraph_format.keep_with_next = True


def add_chapter_title(doc: Document, tracker: PageTracker, title: str, page_break: bool = True, toc_label: Optional[str] = None) -> None:
    p = doc.add_paragraph()
    if page_break and tracker.y_pt > 0:
        p.paragraph_format.page_break_before = True
        tracker.new_page()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(14)
    p.paragraph_format.line_spacing = 1.15
    p.paragraph_format.keep_with_next = True
    r = p.add_run(title.upper())
    set_run_font(r, "Times New Roman", 18.0, bold=True)
    # Also set outlineLvl=0 so Word TOC recognizes it if updated
    pPr = p._p.get_or_add_pPr()
    ol = OxmlElement("w:outlineLvl")
    ol.set(qn("w:val"), "0")
    pPr.append(ol)
    pg = tracker.advance(42.0)
    tracker.toc_entries.append((1, toc_label or title.upper(), pg))


def add_h1(doc: Document, tracker: PageTracker, text: str) -> None:
    p = doc.add_paragraph(style="Heading 1")
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.space_before = Pt(12)
    p.paragraph_format.space_after = Pt(6)
    p.paragraph_format.line_spacing = 1.2
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text)
    set_run_font(r, "Times New Roman", 16.0, bold=True)
    pg = tracker.advance(38.0)
    tracker.toc_entries.append((2, text, pg))


def add_h2(doc: Document, tracker: PageTracker, text: str) -> None:
    p = doc.add_paragraph(style="Heading 2")
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.space_before = Pt(12)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.line_spacing = 1.2
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text)
    set_run_font(r, "Times New Roman", 14.0, bold=True)
    pg = tracker.advance(33.0)
    tracker.toc_entries.append((3, text, pg))


def add_h3(doc: Document, tracker: PageTracker, text: str) -> None:
    p = doc.add_paragraph(style="Heading 3")
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.space_before = Pt(12)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.line_spacing = 1.2
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text)
    set_run_font(r, "Times New Roman", 12.0, bold=True)
    tracker.advance(28.0)


def add_body(doc: Document, tracker: PageTracker, text: str, bold_prefix: Optional[str] = None, space_after: float = 6.0) -> None:
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.line_spacing = 1.5
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(space_after)
    if bold_prefix:
        rb = p.add_run(bold_prefix)
        set_run_font(rb, "Times New Roman", 12.0, bold=True)
    r = p.add_run(text)
    set_run_font(r, "Times New Roman", 12.0, bold=False)
    full = (bold_prefix or "") + text
    tracker.advance(tracker.estimate_text_height(full, 12.0, 1.5, 76, 0.0, space_after))


def add_rich_body(doc: Document, tracker: PageTracker, segments: List[Tuple[str, bool, bool]], space_after: float = 6.0) -> None:
    """Add justified body paragraph with mixed (text, bold, italic) runs."""
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.line_spacing = 1.5
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(space_after)
    total_len = 0
    for txt, is_b, is_i in segments:
        r = p.add_run(txt)
        set_run_font(r, "Times New Roman", 12.0, bold=is_b, italic=is_i)
        total_len += len(txt)
    tracker.advance(tracker.estimate_text_height("x" * total_len, 12.0, 1.5, 76, 0.0, space_after))


def add_bullet(doc: Document, tracker: PageTracker, bold_lead: str, text: str) -> None:
    p = doc.add_paragraph(style="List Bullet")
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.line_spacing = 1.5
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(4)
    if bold_lead:
        rb = p.add_run(bold_lead)
        set_run_font(rb, "Times New Roman", 12.0, bold=True)
    r = p.add_run(text)
    set_run_font(r, "Times New Roman", 12.0, bold=False)
    tracker.advance(tracker.estimate_text_height(bold_lead + text, 12.0, 1.5, 70, 0.0, 4.0))


def add_numbered_item(doc: Document, tracker: PageTracker, num_str: str, bold_lead: str, text: str) -> None:
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.left_indent = Inches(0.35)
    p.paragraph_format.first_line_indent = Inches(-0.25)
    p.paragraph_format.line_spacing = 1.5
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(4)
    rn = p.add_run(f"{num_str} ")
    set_run_font(rn, "Times New Roman", 12.0, bold=True)
    if bold_lead:
        rb = p.add_run(bold_lead)
        set_run_font(rb, "Times New Roman", 12.0, bold=True)
    r = p.add_run(text)
    set_run_font(r, "Times New Roman", 12.0, bold=False)
    tracker.advance(tracker.estimate_text_height(num_str + " " + bold_lead + text, 12.0, 1.5, 72, 0.0, 4.0))


def _set_cell_shading(cell, fill_hex: str) -> None:
    tcPr = cell._tc.get_or_add_tcPr()
    shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>')
    tcPr.append(shd)


def _set_cell_margins(cell, top=80, bottom=80, left=110, right=110) -> None:
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement("w:tcMar")
    for m, val in [("top", top), ("bottom", bottom), ("left", left), ("right", right)]:
        node = OxmlElement(f"w:{m}")
        node.set(qn("w:w"), str(val))
        node.set(qn("w:type"), "dxa")
        tcMar.append(node)
    tcPr.append(tcMar)


def _set_table_borders(table, color_hex: str = BORDER_HEX) -> None:
    tblPr = table._tbl.tblPr
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        f'<w:top w:val="single" w:sz="6" w:space="0" w:color="{color_hex}"/>'
        f'<w:bottom w:val="single" w:sz="6" w:space="0" w:color="{color_hex}"/>'
        f'<w:left w:val="single" w:sz="4" w:space="0" w:color="{color_hex}"/>'
        f'<w:right w:val="single" w:sz="4" w:space="0" w:color="{color_hex}"/>'
        f'<w:insideH w:val="single" w:sz="4" w:space="0" w:color="{color_hex}"/>'
        f'<w:insideV w:val="single" w:sz="4" w:space="0" w:color="{color_hex}"/>'
        f'</w:tblBorders>'
    )
    tblPr.append(borders)


def add_styled_table(
    doc: Document,
    tracker: PageTracker,
    caption: str,
    headers: List[str],
    rows: List[List[str]],
    col_widths_in: Optional[List[float]] = None,
    font_pt: float = 9.5,
    header_fill: str = NAVY_HEX,
    header_text_white: bool = True,
    register_lot: bool = True,
) -> None:
    """Insert Table caption ABOVE table (Garamond 10pt Bold Centered), then formatted table."""
    # Pre-estimate table height to check page break for caption+header
    est_rows_pt = 28.0
    for row in rows:
        max_lines = 1
        for c_idx, cell_txt in enumerate(row):
            w_in = col_widths_in[c_idx] if col_widths_in else (5.77 / len(headers))
            cpl = max(12, int(w_in * 14.5))
            lines = max(1, math.ceil(len(str(cell_txt)) / cpl))
            max_lines = max(max_lines, lines)
        est_rows_pt += max_lines * (font_pt * 1.25) + 10.0

    # Ensure caption + table header + first row stay together on the same page
    min_keep_pt = 24.0 + min(est_rows_pt, 68.0)
    if tracker.y_pt + min_keep_pt > tracker.page_height_pt and tracker.y_pt > 0:
        tracker.new_page()

    # Caption ABOVE table (Garamond 10pt Bold Centered)
    cp = doc.add_paragraph()
    cp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cp.paragraph_format.space_before = Pt(8)
    cp.paragraph_format.space_after = Pt(4)
    cp.paragraph_format.line_spacing = 1.15
    cp.paragraph_format.keep_with_next = True
    cr = cp.add_run(caption)
    set_run_font(cr, "Garamond", 10.0, bold=True)
    cap_pg = tracker.advance(24.0)
    if register_lot:
        tracker.lot_entries.append((caption, cap_pg))

    tbl = doc.add_table(rows=1 + len(rows), cols=len(headers))
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = False
    _set_table_borders(tbl)

    # Header row
    hdr_row = tbl.rows[0]
    trPr = hdr_row._tr.get_or_add_trPr()
    trPr.append(OxmlElement("w:tblHeader"))
    trPr.append(OxmlElement("w:cantSplit"))

    for i, h_txt in enumerate(headers):
        cell = hdr_row.cells[i]
        if col_widths_in:
            cell.width = Inches(col_widths_in[i])
        _set_cell_shading(cell, header_fill)
        _set_cell_margins(cell, top=85, bottom=85, left=100, right=100)
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.line_spacing = 1.15
        p.paragraph_format.keep_with_next = True
        r = p.add_run(h_txt)
        col = RGBColor(255, 255, 255) if header_text_white else RGBColor(15, 23, 42)
        set_run_font(r, "Times New Roman", font_pt, bold=True, color=col)

    for r_idx, row in enumerate(rows):
        tr = tbl.rows[r_idx + 1]
        tr._tr.get_or_add_trPr().append(OxmlElement("w:cantSplit"))
        bg = ALT_ROW_HEX if r_idx % 2 == 1 else "FFFFFF"
        for c_idx, val in enumerate(row):
            cell = tr.cells[c_idx]
            if col_widths_in:
                cell.width = Inches(col_widths_in[c_idx])
            _set_cell_shading(cell, bg)
            _set_cell_margins(cell, top=70, bottom=70, left=100, right=100)
            cell.vertical_alignment = WD_ALIGN_VERTICAL.TOP
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.15
            r = p.add_run(str(val))
            set_run_font(r, "Times New Roman", font_pt, bold=(c_idx == 0))

    sp = doc.add_paragraph()
    sp.paragraph_format.space_before = Pt(0)
    sp.paragraph_format.space_after = Pt(4)
    sp.paragraph_format.line_spacing = 1.0
    sr = sp.add_run("")
    set_run_font(sr, "Times New Roman", 2.0)
    tracker.advance(est_rows_pt + 6.0)


def add_figure(
    doc: Document,
    tracker: PageTracker,
    image_path: Path,
    caption: str,
    width_in: float = 5.65,
    max_height_in: float = 6.8,
    keep_caption_with_next: bool = False,
) -> None:
    """Insert centered figure, with Garamond 10pt Bold Centered caption BELOW."""
    with Image.open(image_path) as im:
        iw, ih = im.size
    aspect = ih / max(1, iw)
    draw_w = min(width_in, 5.72)
    draw_h = draw_w * aspect
    if draw_h > max_height_in:
        draw_h = max_height_in
        draw_w = draw_h / aspect

    img_h_pt = draw_h * 72.0 + 40.0
    if tracker.y_pt + img_h_pt > tracker.page_height_pt and tracker.y_pt > 0:
        doc.add_page_break()
        tracker.new_page()

    p_img = doc.add_paragraph()
    p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_img.paragraph_format.space_before = Pt(8)
    p_img.paragraph_format.space_after = Pt(4)
    p_img.paragraph_format.keep_with_next = True
    run = p_img.add_run()
    run.add_picture(str(image_path), width=Inches(draw_w))

    p_cap = doc.add_paragraph()
    p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cap.paragraph_format.space_before = Pt(0)
    p_cap.paragraph_format.space_after = Pt(8)
    p_cap.paragraph_format.line_spacing = 1.15
    if keep_caption_with_next:
        p_cap.paragraph_format.keep_with_next = True
    rc = p_cap.add_run(caption)
    set_run_font(rc, "Garamond", 10.0, bold=True)

    pg = tracker.advance(img_h_pt)
    tracker.lof_entries.append((caption, pg))


def add_algorithm_box(
    doc: Document,
    tracker: PageTracker,
    caption: str,
    algo_title: str,
    lines: List[str],
) -> None:
    """Insert formal shaded ALGORITHM pseudocode box matching RECALL_ERP_AI_Report.pdf."""
    # Caption / label above algorithm box
    p_lbl = doc.add_paragraph()
    p_lbl.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_lbl.paragraph_format.space_before = Pt(8)
    p_lbl.paragraph_format.space_after = Pt(4)
    p_lbl.paragraph_format.keep_with_next = True
    rl = p_lbl.add_run(caption)
    set_run_font(rl, "Garamond", 10.0, bold=True)

    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = False
    cell = tbl.rows[0].cells[0]
    cell.width = Inches(5.72)
    _set_cell_shading(cell, ALGO_BG_HEX)
    _set_cell_margins(cell, top=110, bottom=110, left=140, right=140)
    _set_table_borders(tbl, color_hex=ALGO_BORDER_HEX)
    tbl.rows[0]._tr.get_or_add_trPr().append(OxmlElement("w:cantSplit"))

    p0 = cell.paragraphs[0]
    p0.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p0.paragraph_format.space_before = Pt(0)
    p0.paragraph_format.space_after = Pt(4)
    p0.paragraph_format.line_spacing = 1.15
    rt = p0.add_run(algo_title)
    set_run_font(rt, "Courier New", 9.5, bold=True, color=RGBColor(30, 58, 95))

    for ln in lines:
        pl = cell.add_paragraph()
        pl.alignment = WD_ALIGN_PARAGRAPH.LEFT
        pl.paragraph_format.space_before = Pt(0)
        pl.paragraph_format.space_after = Pt(1.5)
        pl.paragraph_format.line_spacing = 1.12
        r = pl.add_run(ln)
        set_run_font(r, "Courier New", 9.0, bold=False, color=RGBColor(15, 23, 42))

    sp = doc.add_paragraph()
    sp.paragraph_format.space_after = Pt(6)
    sp.paragraph_format.line_spacing = 1.0
    est_pt = 30.0 + (len(lines) + 2) * 12.5 + 16.0
    tracker.advance(est_pt)


def add_code_box(doc: Document, tracker: PageTracker, heading: str, code_text: str) -> None:
    """Insert shaded source code listing box (Courier New 9pt single-spaced) for Appendix C."""
    add_h2(doc, tracker, heading)
    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = False
    cell = tbl.rows[0].cells[0]
    cell.width = Inches(5.77)
    _set_cell_shading(cell, CODE_BG_HEX)
    _set_cell_margins(cell, top=100, bottom=100, left=100, right=100)
    _set_table_borders(tbl, color_hex=BORDER_HEX)

    code_lines = code_text.rstrip().splitlines()
    p0 = cell.paragraphs[0]
    p0.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p0.paragraph_format.space_before = Pt(0)
    p0.paragraph_format.space_after = Pt(0)
    p0.paragraph_format.line_spacing = 1.0
    r0 = p0.add_run(code_lines[0] if code_lines else "")
    set_run_font(r0, "Courier New", 9.0, bold=False, color=RGBColor(15, 23, 42))

    for ln in code_lines[1:]:
        pl = cell.add_paragraph()
        pl.alignment = WD_ALIGN_PARAGRAPH.LEFT
        pl.paragraph_format.space_before = Pt(0)
        pl.paragraph_format.space_after = Pt(0)
        pl.paragraph_format.line_spacing = 1.0
        r = pl.add_run(ln)
        set_run_font(r, "Courier New", 9.0, bold=False, color=RGBColor(15, 23, 42))

    sp = doc.add_paragraph()
    sp.paragraph_format.space_before = Pt(0)
    sp.paragraph_format.space_after = Pt(4)
    sp.paragraph_format.line_spacing = 1.0
    sr = sp.add_run("")
    set_run_font(sr, "Times New Roman", 2.0)
    tracker.advance(20.0 + len(code_lines) * 10.5)


def add_dot_leader_line(doc: Document, label: str, page_str: str, indent_in: float = 0.0, bold: bool = False, font_pt: float = 10.5) -> None:
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.left_indent = Inches(indent_in)
    p.paragraph_format.space_before = Pt(0.5)
    p.paragraph_format.space_after = Pt(1.5)
    p.paragraph_format.line_spacing = 1.15
    p.paragraph_format.tab_stops.add_tab_stop(Inches(5.75), WD_TAB_ALIGNMENT.RIGHT, WD_TAB_LEADER.DOTS)
    r1 = p.add_run(f"{label}\t{page_str}")
    set_run_font(r1, "Times New Roman", font_pt, bold=bold)
