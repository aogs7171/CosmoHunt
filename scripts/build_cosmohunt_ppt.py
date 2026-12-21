#!/usr/bin/env python3
"""
CosmoHunt Major Project Presentation Generator (JECRC University Standard)
Generates a 25-slide Times New Roman PowerPoint deck directly from
`PPT Format for Major Project.pptx` and existing report diagrams/screenshots.
"""

import argparse
import io
from pathlib import Path
from typing import List, Optional, Tuple

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE, MSO_SHAPE_TYPE
from pptx.enum.text import MSO_ANCHOR, MSO_AUTO_SIZE, PP_ALIGN
from pptx.util import Emu, Inches, Pt


# ---------------------------------------------------------------------------
# JECRC University Color Palette & Typography Constants
# ---------------------------------------------------------------------------
FONT_FAMILY = "Times New Roman"

JECRC_RED = RGBColor(200, 16, 46)       # #C8102E Primary Crimson
NAVY_DARK = RGBColor(23, 37, 63)        # #17253F Deep Slate Navy
TEXT_DARK = RGBColor(30, 41, 59)        # #1E293B Body Ink
TEXT_MUTED = RGBColor(71, 85, 105)      # #475569 Secondary Ink
WHITE = RGBColor(255, 255, 255)
CARD_BG = RGBColor(248, 250, 252)       # #F8FAFC Soft Card Fill
CARD_RED_BG = RGBColor(254, 242, 242)   # #FEF2F2 Soft Tint Fill
CARD_BLUE_BG = RGBColor(239, 246, 255)  # #EFF6FF Soft Blue Tint
BORDER_GRAY = RGBColor(203, 213, 225)   # #CBD5E1 Hairline Border
ROW_ALT = RGBColor(241, 245, 249)       # #F1F5F9 Table Zebra Row


# ---------------------------------------------------------------------------
# Asset Discovery Helpers
# ---------------------------------------------------------------------------
def find_template(repo_root: Path) -> Path:
    candidates = [
        repo_root / "PPT Format for Major Project.pptx",
        repo_root / "docs" / "PPT Format for Major Project.pptx",
        repo_root / "docs" / "report_inputs" / "PPT Format for Major Project.pptx",
    ]
    for c in candidates:
        if c.exists():
            return c
    for p in repo_root.rglob("*PPT Format*.pptx"):
        return p
    raise FileNotFoundError(
        "Could not find 'PPT Format for Major Project.pptx'. "
        "Place it in the project root folder or inside docs/report_inputs/."
    )


def find_image(repo_root: Path, exact_names: List[str], keywords: List[str]) -> Optional[Path]:
    search_roots = [
        repo_root / "docs" / "screenshots",
        repo_root / "docs" / "diagrams",
        repo_root / "docs" / "report_diagrams",
        repo_root / "docs",
        repo_root / "scripts",
    ]
    all_imgs: List[Path] = []
    seen = set()
    for base in search_roots:
        if base.exists():
            for ext in ("*.png", "*.jpg", "*.jpeg"):
                for f in base.rglob(ext):
                    if f not in seen:
                        seen.add(f)
                        all_imgs.append(f)

    lower_exact = {n.lower() for n in exact_names}
    for f in all_imgs:
        if f.name.lower() in lower_exact:
            return f

    for kw in keywords:
        kw_l = kw.lower()
        for f in all_imgs:
            if kw_l in f.name.lower():
                return f
    return None


# ---------------------------------------------------------------------------
# Slide & Shape Formatting Helpers
# ---------------------------------------------------------------------------
def set_run_font(run, size_pt: float, bold: bool = False, italic: bool = False,
                 color: RGBColor = TEXT_DARK):
    run.font.name = FONT_FAMILY
    run.font.size = Pt(size_pt)
    run.font.bold = bold
    run.font.italic = italic
    run.font.color.rgb = color


def add_textbox(slide, left, top, width, height, text: str = "",
                size_pt: float = 12, bold: bool = False, italic: bool = False,
                color: RGBColor = TEXT_DARK, align=PP_ALIGN.LEFT,
                anchor=MSO_ANCHOR.TOP, line_spacing: float = 1.12):
    tb = slide.shapes.add_textbox(left, top, width, height)
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = Emu(45000)
    tf.margin_right = Emu(45000)
    tf.margin_top = Emu(25000)
    tf.margin_bottom = Emu(25000)
    if text:
        p = tf.paragraphs[0]
        p.alignment = align
        p.line_spacing = line_spacing
        r = p.add_run()
        r.text = text
        set_run_font(r, size_pt, bold=bold, italic=italic, color=color)
    return tb


def add_card(slide, left, top, width, height, fill: RGBColor = CARD_BG,
             border: RGBColor = BORDER_GRAY, border_pt: float = 1.0,
             rounded: bool = True):
    shape_type = MSO_SHAPE.ROUNDED_RECTANGLE if rounded else MSO_SHAPE.RECTANGLE
    shp = slide.shapes.add_shape(shape_type, left, top, width, height)
    if rounded and len(shp.adjustments) > 0:
        shp.adjustments[0] = 0.04
    shp.fill.solid()
    shp.fill.fore_color.rgb = fill
    if border is not None:
        shp.line.color.rgb = border
        shp.line.width = Pt(border_pt)
    else:
        shp.line.fill.background()
    return shp


def add_picture_fit(slide, img_path: Optional[Path], box_left, box_top,
                    box_width, box_height, fallback_label: str = ""):
    if img_path is None or not img_path.exists():
        add_card(slide, box_left, box_top, box_width, box_height,
                 fill=CARD_BG, border=JECRC_RED, border_pt=1.0)
        add_textbox(
            slide, box_left, box_top, box_width, box_height,
            text=f"[Image Placeholder: {fallback_label}]",
            size_pt=11, bold=True, color=JECRC_RED,
            align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE
        )
        return

    with Image.open(img_path) as im:
        iw, ih = im.size

    box_ratio = box_width / float(box_height)
    img_ratio = iw / float(ih)
    if img_ratio > box_ratio:
        final_w = box_width
        final_h = int(box_width / img_ratio)
    else:
        final_h = box_height
        final_w = int(box_height * img_ratio)

    final_l = box_left + (box_width - final_w) // 2
    final_t = box_top + (box_height - final_h) // 2
    slide.shapes.add_picture(str(img_path), final_l, final_t, width=final_w, height=final_h)


def add_bullets(slide, left, top, width, height, items: List[Tuple[str, str]],
                size_pt: float = 12, space_after_pt: float = 6,
                bullet_char: str = "• "):
    tb = slide.shapes.add_textbox(left, top, width, height)
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = Emu(45000)
    tf.margin_right = Emu(45000)
    tf.margin_top = Emu(25000)
    tf.margin_bottom = Emu(25000)
    for idx, (lead, body) in enumerate(items):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.space_after = Pt(space_after_pt)
        p.line_spacing = 1.12
        if bullet_char:
            rb = p.add_run()
            rb.text = bullet_char
            set_run_font(rb, size_pt, bold=True, color=JECRC_RED)
        if lead:
            rl = p.add_run()
            rl.text = lead + " "
            set_run_font(rl, size_pt, bold=True, color=NAVY_DARK)
        r = p.add_run()
        r.text = body
        set_run_font(r, size_pt, bold=False, color=TEXT_DARK)
    return tb


def style_table(table, col_widths: List[int], headers: List[str],
                rows: List[List[str]], header_pt: float = 10.5,
                body_pt: float = 9.5, v_margin_emu: int = 20000,
                row_heights: Optional[List[int]] = None):
    for i, w in enumerate(col_widths):
        table.columns[i].width = w

    if row_heights is not None:
        for r_i, rh in enumerate(row_heights):
            if r_i < len(table.rows):
                table.rows[r_i].height = rh

    for c_idx, h_text in enumerate(headers):
        cell = table.cell(0, c_idx)
        cell.fill.solid()
        cell.fill.fore_color.rgb = JECRC_RED
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        cell.margin_left = Emu(50000)
        cell.margin_right = Emu(50000)
        cell.margin_top = Emu(v_margin_emu)
        cell.margin_bottom = Emu(v_margin_emu)
        p = cell.text_frame.paragraphs[0]
        p.alignment = PP_ALIGN.LEFT
        p.line_spacing = 1.05
        r = p.add_run()
        r.text = h_text
        set_run_font(r, header_pt, bold=True, color=WHITE)

    for r_idx, row_vals in enumerate(rows):
        bg = WHITE if r_idx % 2 == 0 else ROW_ALT
        for c_idx, val in enumerate(row_vals):
            cell = table.cell(r_idx + 1, c_idx)
            cell.fill.solid()
            cell.fill.fore_color.rgb = bg
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            cell.margin_left = Emu(50000)
            cell.margin_right = Emu(50000)
            cell.margin_top = Emu(v_margin_emu)
            cell.margin_bottom = Emu(v_margin_emu)
            p = cell.text_frame.paragraphs[0]
            p.alignment = PP_ALIGN.LEFT
            p.line_spacing = 1.05
            r = p.add_run()
            r.text = val
            set_run_font(
                r, body_pt,
                bold=(c_idx == 0),
                color=NAVY_DARK if c_idx == 0 else TEXT_DARK
            )


# ---------------------------------------------------------------------------
# Benchmark Chart Generator for Slide 21
# ---------------------------------------------------------------------------
def render_benchmark_charts() -> Tuple[io.BytesIO, io.BytesIO]:
    plt.rcParams["font.family"] = "serif"
    plt.rcParams["font.serif"] = ["Times New Roman", "DejaVu Serif"]

    # Chart 1: Measured Latencies (ms)
    fig1, ax1 = plt.subplots(figsize=(5.6, 3.4), dpi=300)
    labels1 = [
        "TIC-99812041 (S3 Reject)",
        "OGLE-2026-BLG-0412 (BH)",
        "WS /ws/sandbox (Baseline)",
        "WS /ws/sandbox (Rogue)",
        "TOI-270 (3-Planet)",
        "K2-138 (3:2 Chain)",
    ]
    vals1 = [68.68, 158.61, 167.48, 190.75, 240.87, 298.61]
    colors1 = ["#17253F", "#C8102E", "#475569", "#C8102E", "#C8102E", "#C8102E"]
    y_pos = range(len(labels1))
    bars1 = ax1.barh(y_pos, vals1, color=colors1, height=0.58)
    ax1.set_yticks(list(y_pos))
    ax1.set_yticklabels(labels1, fontsize=9.5, color="#1E293B")
    ax1.invert_yaxis()
    ax1.set_xlim(0, 355)
    ax1.set_xlabel("Execution Latency (ms)", fontsize=9.5, color="#1E293B")
    ax1.set_title("Local Physics & WebSocket Latency (ms)", fontsize=11, fontweight="bold", color="#17253F", pad=8)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)
    ax1.grid(axis="x", linestyle="--", alpha=0.35)
    for bar, v in zip(bars1, vals1):
        ax1.text(v + 5, bar.get_y() + bar.get_height() / 2, f"{v:.1f} ms",
                 va="center", ha="left", fontsize=8.8, fontweight="bold", color="#1E293B")
    fig1.tight_layout()
    buf1 = io.BytesIO()
    fig1.savefig(buf1, format="png", dpi=300)
    plt.close(fig1)
    buf1.seek(0)

    # Chart 2: Multi-Level Verification Suite (L1-L5)
    fig2, ax2 = plt.subplots(figsize=(5.4, 3.4), dpi=300)
    cats = ["Benchmark\nCases", "FastAPI & WS\nChecks", "Verified UI\nCaptures", "Stage 3\nSpeedup (×)"]
    vals2 = [5, 9, 6, 4.3]
    bar_colors = ["#C8102E", "#17253F", "#C8102E", "#475569"]
    bars2 = ax2.bar(cats, vals2, color=bar_colors, width=0.48)
    ax2.set_ylim(0, 11)
    ax2.set_ylabel("Verified Count / Factor", fontsize=9.5, color="#1E293B")
    ax2.set_title("Verification Coverage & Early-Exit Speedup", fontsize=11, fontweight="bold", color="#17253F", pad=8)
    ax2.tick_params(axis="x", labelsize=9)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)
    ax2.grid(axis="y", linestyle="--", alpha=0.35)
    labels_top = ["5 / 5", "9 / 9", "6 / 6", "4.3×"]
    for bar, txt in zip(bars2, labels_top):
        h = bar.get_height()
        ax2.text(bar.get_x() + bar.get_width() / 2, h + 0.3, txt,
                 ha="center", va="bottom", fontsize=9.5, fontweight="bold", color="#1E293B")
    fig2.tight_layout()
    buf2 = io.BytesIO()
    fig2.savefig(buf2, format="png", dpi=300)
    plt.close(fig2)
    buf2.seek(0)

    return buf1, buf2


# ---------------------------------------------------------------------------
# Main Presentation Builder
# ---------------------------------------------------------------------------
def build_presentation(
    repo_root: Path,
    output_path: Path,
    reg_no: str,
    guide_name: str,
    guide_desig: str,
):
    template_path = find_template(repo_root)
    prs = Presentation(str(template_path))
    W = prs.slide_width
    H = prs.slide_height

    def sx(frac: float) -> int:
        return int(W * frac)

    def sy(frac: float) -> int:
        return int(H * frac)

    content_layout = prs.slides[1].slide_layout

    def reset_shape_text(shp, lines, anchor=MSO_ANCHOR.TOP, line_spacing: float = 1.12):
        tf = shp.text_frame
        tf.word_wrap = True
        tf.auto_size = MSO_AUTO_SIZE.NONE
        tf.vertical_anchor = anchor
        tf.margin_left = Emu(40000)
        tf.margin_right = Emu(40000)
        tf.margin_top = Emu(15000)
        tf.margin_bottom = Emu(15000)
        # Remove all paragraphs after the first
        txBody = tf._txBody
        p_elems = list(txBody.p_lst)
        for p_el in p_elems[1:]:
            txBody.remove(p_el)
        for idx, spec in enumerate(lines):
            txt, size_pt, bold, italic, color, align, space_after = spec
            p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
            p.clear()
            p.alignment = align
            p.line_spacing = line_spacing
            p.space_before = Pt(0)
            p.space_after = Pt(space_after)
            r = p.add_run()
            r.text = txt
            set_run_font(r, size_pt, bold=bold, italic=italic, color=color)

    # -----------------------------------------------------------------------
    # SLIDE 1: Update Official JECRC Title Slide In-Place (Zero Overlaps)
    # -----------------------------------------------------------------------
    title_slide = prs.slides[0]
    project_title = (
        "“COSMOHUNT: THE COSMIC SEISMOMETER — A NEURO-SYMBOLIC "
        "ASTROPHYSICAL ANOMALY DISCOVERY, N-BODY DYNAMICAL FORENSICS, "
        "AND ABDUCTIVE SYNTHESIS PLATFORM”"
    )
    for shp in title_slide.shapes:
        if shp.name == "Rectangle 11":
            shp.left = Inches(1.50)
            shp.top = Inches(1.35)
            shp.width = Inches(10.333)
            shp.height = Inches(0.65)
            shp.fill.background()
            shp.line.fill.background()
            reset_shape_text(
                shp,
                [
                    ("DEPARTMENT OF", 14, True, False, JECRC_RED, PP_ALIGN.CENTER, 1),
                    ("Computer Science and Engineering", 18, True, False, NAVY_DARK, PP_ALIGN.CENTER, 0),
                ],
                anchor=MSO_ANCHOR.MIDDLE,
                line_spacing=1.05,
            )
        elif shp.name == "Subtitle 2":
            shp.left = Inches(0.55)
            shp.top = Inches(2.02)
            shp.width = Inches(12.233)
            shp.height = Inches(1.20)
            reset_shape_text(
                shp,
                [
                    ("Major Project Presentation", 16, True, False, JECRC_RED, PP_ALIGN.CENTER, 2),
                    ("On", 11.5, True, False, NAVY_DARK, PP_ALIGN.CENTER, 2),
                    (project_title, 13.5, True, False, NAVY_DARK, PP_ALIGN.CENTER, 0),
                ],
                anchor=MSO_ANCHOR.TOP,
                line_spacing=1.08,
            )
        elif shp.name == "Picture 12":
            pic_h = Inches(1.70)
            pic_w = int(pic_h * (4.065 / 2.070))
            shp.height = pic_h
            shp.width = pic_w
            shp.top = Inches(3.35)
            shp.left = int((W - pic_w) // 2)
        elif shp.name == "TextBox 6":
            shp.left = Inches(0.55)
            shp.top = Inches(3.70)
            shp.width = Inches(4.00)
            shp.height = Inches(1.50)
            reset_shape_text(
                shp,
                [
                    ("Presented By:-", 15, True, False, JECRC_RED, PP_ALIGN.LEFT, 3),
                    ("Gagnesh", 16, True, False, NAVY_DARK, PP_ALIGN.LEFT, 2),
                    (reg_no, 15, True, False, TEXT_DARK, PP_ALIGN.LEFT, 2),
                    ("B.Tech. CSE (VII Semester)", 12, False, True, TEXT_MUTED, PP_ALIGN.LEFT, 0),
                ],
                anchor=MSO_ANCHOR.TOP,
                line_spacing=1.10,
            )
        elif shp.name == "TextBox 10":
            shp.left = Inches(8.78)
            shp.top = Inches(3.70)
            shp.width = Inches(4.00)
            shp.height = Inches(1.50)
            reset_shape_text(
                shp,
                [
                    ("Guide:-", 15, True, False, JECRC_RED, PP_ALIGN.RIGHT, 3),
                    (guide_name, 16, True, False, NAVY_DARK, PP_ALIGN.RIGHT, 2),
                    (guide_desig, 14, True, False, TEXT_DARK, PP_ALIGN.RIGHT, 2),
                    ("Dept. of CSE, JECRC University", 12, False, True, TEXT_MUTED, PP_ALIGN.RIGHT, 0),
                ],
                anchor=MSO_ANCHOR.TOP,
                line_spacing=1.10,
            )
        elif shp.name == "TextBox 9":
            shp.left = Inches(4.667)
            shp.top = Inches(5.15)
            shp.width = Inches(4.00)
            shp.height = Inches(0.40)
            reset_shape_text(
                shp,
                [("2026-2027", 18, True, False, NAVY_DARK, PP_ALIGN.CENTER, 0)],
                anchor=MSO_ANCHOR.MIDDLE,
            )
        elif shp.name == "Picture 8":
            strip_h = Inches(1.40)
            strip_w = int(strip_h * (10.772 / 1.569))
            shp.height = strip_h
            shp.width = strip_w
            shp.top = Inches(5.65)
            shp.left = Inches(0.45)

    def new_content_slide(title_text: str):
        sld = prs.slides.add_slide(content_layout)
        for shp in list(sld.shapes):
            if shp.is_placeholder:
                sld.shapes._spTree.remove(shp._element)

        add_textbox(
            sld, Inches(0.50), Inches(1.30), Inches(12.333), Inches(0.40),
            text=title_text, size_pt=18.5, bold=True, color=JECRC_RED,
            anchor=MSO_ANCHOR.MIDDLE
        )
        rule = sld.shapes.add_shape(
            MSO_SHAPE.RECTANGLE, Inches(0.50), Inches(1.72), Inches(12.333), Emu(14000)
        )
        rule.fill.solid()
        rule.fill.fore_color.rgb = BORDER_GRAY
        rule.line.fill.background()
        return sld

    # Locate all report diagrams & screenshots automatically
    fig_3_1 = find_image(repo_root, ["fig3_1_architecture.png", "figure_3_1.png"], ["3_1", "architecture"])
    fig_3_2 = find_image(repo_root, ["fig3_2_use_case.png", "figure_3_2.png"], ["3_2", "use_case"])
    fig_3_3 = find_image(repo_root, ["fig3_3_activity.png", "figure_3_3.png"], ["3_3", "activity"])
    fig_3_4 = find_image(repo_root, ["fig3_4_sequence.png", "figure_3_4.png"], ["3_4", "sequence"])
    fig_3_6 = find_image(repo_root, ["fig3_6_dfd_level1.png", "figure_3_6.png"], ["3_6", "dfd_level1", "dfd1"])
    fig_3_7 = find_image(repo_root, ["fig3_7_er_diagram.png", "figure_3_7.png"], ["3_7", "er_diagram", "erd"])

    ss_1 = find_image(repo_root, ["01_dashboard_overview.png"], ["01_dashboard"])
    ss_2 = find_image(repo_root, ["02_guardrail_reject.png"], ["02_guardrail"])
    ss_3 = find_image(repo_root, ["03_stage4_rebound_megno.png"], ["03_stage4"])
    ss_4 = find_image(repo_root, ["04_microlensing_bh.png"], ["04_microlensing"])
    ss_5 = find_image(repo_root, ["05_rogue_injection_3d.png"], ["05_rogue"])
    ss_6 = find_image(repo_root, ["06_executive_report_and_chat.png"], ["06_executive"])

    # -----------------------------------------------------------------------
    # SLIDE 2: Contents (Balanced 2-Column Grid inside y = 1.85"–6.35")
    # -----------------------------------------------------------------------
    s2 = new_content_slide("Contents")
    toc_left = [
        ("1", "Introduction & Problem Statement", "Slides 3 – 6"),
        ("2", "Literature Review & System Design", "Slides 7 – 13"),
        ("3", "Methodology & Core Algorithms", "Slides 14 – 15"),
        ("4", "Tools, Technology & Requirements", "Slide 16"),
        ("5", "Roles and Responsibilities", "Slide 17"),
    ]
    toc_right = [
        ("6", "Implementation: Modules Built", "Slide 18"),
        ("7", "Results: UI Captures & Benchmarks", "Slides 19 – 21"),
        ("8", "Conclusion & Future Scope", "Slides 22 – 23"),
        ("9", "References & Discussion", "Slides 24 – 25"),
    ]
    for col_idx, entries in enumerate([toc_left, toc_right]):
        x = Inches(0.55) if col_idx == 0 else Inches(6.83)
        card_w = Inches(5.95)
        for idx, (num, sec, rng) in enumerate(entries):
            y = Inches(1.85) + idx * Inches(0.90)
            add_card(s2, x, y, card_w, Inches(0.76), fill=CARD_BG, border=BORDER_GRAY)
            add_card(s2, x + Inches(0.14), y + Inches(0.14), Inches(0.48), Inches(0.48),
                     fill=JECRC_RED, border=None)
            add_textbox(s2, x + Inches(0.14), y + Inches(0.14), Inches(0.48), Inches(0.48),
                        text=num, size_pt=13, bold=True, color=WHITE,
                        align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
            add_textbox(s2, x + Inches(0.72), y + Inches(0.10), Inches(3.75), Inches(0.56),
                        text=sec, size_pt=13, bold=True, color=NAVY_DARK, anchor=MSO_ANCHOR.MIDDLE)
            add_textbox(s2, x + Inches(4.50), y + Inches(0.10), Inches(1.32), Inches(0.56),
                        text=rng, size_pt=11.5, bold=True, color=JECRC_RED,
                        align=PP_ALIGN.RIGHT, anchor=MSO_ANCHOR.MIDDLE)

    # Balanced summary card in right column slot 5 (y = 5.45"–6.21")
    y_sum = Inches(1.85) + 4 * Inches(0.90)
    add_card(s2, Inches(6.83), y_sum, Inches(5.95), Inches(0.76), fill=CARD_RED_BG, border=JECRC_RED)
    add_textbox(
        s2, Inches(6.98), y_sum + Inches(0.08), Inches(5.65), Inches(0.60),
        text="Deck Scope: 25 Slides  •  6-Stage Neuro-Symbolic Pipeline  •  5 Benchmark Targets  •  Live REBOUND & 3D WebGL Twin",
        size_pt=11, bold=True, color=JECRC_RED, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE
    )

    # -----------------------------------------------------------------------
    # SLIDE 3: Introduction: Background of Study (y = 1.80"–6.52")
    # -----------------------------------------------------------------------
    s3 = new_content_slide("Introduction: Background of Study")
    add_bullets(s3, Inches(0.55), Inches(1.82), Inches(12.23), Inches(2.65), [
        ("Wide-Field Photometric Deluge:",
         "NASA Kepler/K2, TESS, ESA Gaia DR3, and OGLE monitor millions of stars, embedding planetary transits (10⁻⁴–10⁻² dips), Transit Timing Variations (O − C), and dark compact-object microlensing spikes."),
        ("Single-Purpose Pipeline Tunnel Vision:",
         "Conventional transit pipelines discard non-periodic upward excursions and reject dynamically unstable candidates without diagnosing unseen resonant companions."),
        ("Layer 0 Cosmic Memory Paradigm:",
         "CosmoHunt acts as a Cosmic Seismometer—subtracting known NASA Exoplanet Archive ephemerides and Gaia DR3 diluted baselines (R(t) = F_obs(t) − F_pred(t)) to isolate true gravitational residuals."),
        ("Neuro-Symbolic Verification:",
         "Deterministic Astropy conservation laws and two-tier REBOUND (IAS15) N-body dynamics hold strict veto power before reproducibility-gated Gemini AI synthesis."),
    ], size_pt=12, space_after_pt=5)

    cols_s3 = [
        ("Classical Transit Filters", "Hunt box-shaped dips only; clip upward microlensing & drop TTV outliers.", CARD_BG, BORDER_GRAY, NAVY_DARK),
        ("Unconstrained ML / LLMs", "Approve unphysical densities (> 25 g/cm³) and hallucinate on isolated noise.", CARD_BG, BORDER_GRAY, NAVY_DARK),
        ("CosmoHunt Seismometer", "Unified MoE triage, Astropy veto, 500-orbit IAS15 MEGNO & 3D Digital Twin.", CARD_RED_BG, JECRC_RED, JECRC_RED),
    ]
    for i, (ctitle, cdesc, cfill, cborder, hcol) in enumerate(cols_s3):
        x = Inches(0.55) + i * Inches(4.15)
        add_card(s3, x, Inches(4.62), Inches(3.93), Inches(1.86), fill=cfill, border=cborder, border_pt=1.5)
        add_textbox(s3, x + Inches(0.16), Inches(4.72), Inches(3.61), Inches(0.42),
                    text=ctitle, size_pt=13, bold=True, color=hcol)
        add_textbox(s3, x + Inches(0.16), Inches(5.16), Inches(3.61), Inches(1.18),
                    text=cdesc, size_pt=11.2, color=TEXT_DARK)

    # -----------------------------------------------------------------------
    # SLIDE 4: Problem Statement (All 5 Bottlenecks + Need Banner, y = 1.80"–6.52")
    # -----------------------------------------------------------------------
    s4 = new_content_slide("Problem Statement")
    probs_top = [
        ("1", "Upward-Signal & Microlensing Blindness",
         "Symmetric sigma-clipping prior to BLS deletes upward Paczyński microlensing peaks generated by isolated stellar-mass black holes."),
        ("2", "Unphysical ML False Positives",
         "Statistical vetters score grazing eclipsing binaries and Gaia-diluted blends highly even when a < d_roche or ρ_p > 25 g/cm³."),
        ("3", "Mindless Discard of Hidden-Body Clues",
         "Dropping Hill-spacing or TTV (O − C) outliers without attribution loses dynamical signatures of unseen 2:1 or 3:2 MMR companions."),
    ]
    for idx, (num, ptitle, pdesc) in enumerate(probs_top):
        x = Inches(0.50) + idx * Inches(4.15)
        y = Inches(1.82)
        add_card(s4, x, y, Inches(4.02), Inches(1.86), fill=CARD_BG, border=BORDER_GRAY)
        add_card(s4, x + Inches(0.12), y + Inches(0.12), Inches(0.36), Inches(0.36), fill=JECRC_RED, border=None)
        add_textbox(s4, x + Inches(0.12), y + Inches(0.12), Inches(0.36), Inches(0.36),
                    text=num, size_pt=12, bold=True, color=WHITE,
                    align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
        add_textbox(s4, x + Inches(0.56), y + Inches(0.08), Inches(3.36), Inches(0.46),
                    text=ptitle, size_pt=12, bold=True, color=NAVY_DARK, anchor=MSO_ANCHOR.MIDDLE)
        add_textbox(s4, x + Inches(0.14), y + Inches(0.58), Inches(3.74), Inches(1.20),
                    text=pdesc, size_pt=10.5, color=TEXT_DARK)

    probs_mid = [
        ("4", "N-Body Latency vs. Real-Time Browser Forensics",
         "Validating 10⁵-year multi-planet stability takes minutes to hours, blocking interactive browser 'what-if' testing without two-tier 500-orbit MEGNO screening."),
        ("5", "LLM Hallucination on Single-Target Telemetry Noise",
         "Ungrounded LLMs fabricate physical explanations for single-sector instrumental jitter unless gated by multi-sector 8D vector reproducibility and deterministic equations."),
    ]
    for idx, (num, ptitle, pdesc) in enumerate(probs_mid):
        x = Inches(0.50) + idx * Inches(6.25)
        y = Inches(3.80)
        add_card(s4, x, y, Inches(6.08), Inches(1.74), fill=CARD_BG, border=BORDER_GRAY)
        add_card(s4, x + Inches(0.14), y + Inches(0.14), Inches(0.38), Inches(0.38), fill=JECRC_RED, border=None)
        add_textbox(s4, x + Inches(0.14), y + Inches(0.14), Inches(0.38), Inches(0.38),
                    text=num, size_pt=12, bold=True, color=WHITE,
                    align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
        add_textbox(s4, x + Inches(0.60), y + Inches(0.10), Inches(5.36), Inches(0.46),
                    text=ptitle, size_pt=12.5, bold=True, color=NAVY_DARK, anchor=MSO_ANCHOR.MIDDLE)
        add_textbox(s4, x + Inches(0.16), y + Inches(0.60), Inches(5.76), Inches(1.04),
                    text=pdesc, size_pt=10.8, color=TEXT_DARK)

    add_card(s4, Inches(0.50), Inches(5.66), Inches(12.33), Inches(0.82), fill=JECRC_RED, border=None)
    add_textbox(
        s4, Inches(0.65), Inches(5.70), Inches(12.03), Inches(0.74),
        text="Need: A unified neuro-symbolic Cosmic Seismometer combining multi-stream triage, deterministic Astropy vetoes, < 300 ms REBOUND MEGNO forensics, reproducibility-gated AI, and a 3D WebGL twin.",
        size_pt=11.5, bold=True, color=WHITE, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE
    )

    # -----------------------------------------------------------------------
    # SLIDE 5: Objectives of the Project (Primary + All 8 Objectives, y = 1.80"–6.52")
    # -----------------------------------------------------------------------
    s5 = new_content_slide("Objectives of the Project")
    add_card(s5, Inches(0.50), Inches(1.82), Inches(3.85), Inches(4.66), fill=JECRC_RED, border=None)
    add_textbox(s5, Inches(0.70), Inches(2.02), Inches(3.45), Inches(0.48),
                text="Primary Objective", size_pt=17, bold=True, color=WHITE)
    add_textbox(
        s5, Inches(0.70), Inches(2.58), Inches(3.45), Inches(3.65),
        text="Design, build, and benchmark an interactive neuro-symbolic astrophysical discovery and N-body dynamical forensics platform where deterministic Astropy conservation laws and REBOUND IAS15 chaos integration govern reproducibility-gated AI synthesis—accessible to researchers and non-physics evaluators alike.",
        size_pt=12.5, color=WHITE, line_spacing=1.18
    )

    objs = [
        ("1", "Stage 1 & Layer 0 Detrending: 3-MAD Savitzky-Golay filter with < 0.05 px centroid guard & R(t) residual framing."),
        ("2", "Stage 2 MoE Triage: Parallel BLS transits (TLS*/MCMC roadmap), upward microlensing (Z_up > 6.5σ), IsolationForest & TTV."),
        ("3", "Stage 3 Guardrails & 4-Branch Autopsy: Hard Roche, Hill (> 3.5 r_H), & < 25 g/cm³ vetoes + Failure Autopsy Router."),
        ("4", "Stage 4 Two-Tier REBOUND IAS15: 500-orbit MEGNO ⟨Y⟩ screening (< 300 ms) + 2:1 MMR injection & 10⁵-yr MC baselines."),
        ("5", "Stage 5 8D Vault & Grounded AI: ≥ 3-sector reproducibility trigger unlocking Gemini Flash with deterministic fallback."),
        ("6", "Stage 6 3D WebGL Twin & Sandbox: Interactive Three.js rogue-body injector (/ws/sandbox) & Plotly light curves."),
        ("7", "Explainability & Accessibility: Zero-spoiler reveal, clickable Execution Dossiers, metric tooltips & PDF Discovery Report."),
        ("8", "Honest L1–L6 Verification & Blueprinting: Empirical REST/WS/Vite checks alongside explicit simulated & v2.0 status labels."),
    ]
    for idx, (num, otext) in enumerate(objs):
        y = Inches(1.82) + idx * Inches(0.590)
        add_card(s5, Inches(4.55), y, Inches(8.28), Inches(0.53), fill=CARD_BG, border=BORDER_GRAY)
        add_card(s5, Inches(4.67), y + Inches(0.095), Inches(0.36), Inches(0.34), fill=NAVY_DARK, border=None)
        add_textbox(s5, Inches(4.67), y + Inches(0.095), Inches(0.36), Inches(0.34),
                    text=num, size_pt=11, bold=True, color=WHITE,
                    align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
        add_textbox(s5, Inches(5.12), y + Inches(0.04), Inches(7.60), Inches(0.45),
                    text=otext, size_pt=10.0, color=TEXT_DARK, anchor=MSO_ANCHOR.MIDDLE, line_spacing=1.05)

    # -----------------------------------------------------------------------
    # SLIDE 6: Scope of the Project (y = 1.80"–6.52")
    # -----------------------------------------------------------------------
    s6 = new_content_slide("Scope of the Project")
    scope_left = [
        ("✓", "6-stage FastAPI + Astropy + REBOUND IAS15 pipeline across 5 curated benchmark targets"),
        ("✓", "Sigma-clipped deg-3 Savitzky-Golay detrending & < 0.05 px spacecraft centroid gate"),
        ("✓", "Parallel MoE triage: BoxLeastSquares, upward microlensing spike, & IsolationForest"),
        ("✓", "Deterministic Roche tidal limit, mutual Hill (> 3.5 r_H), & < 25 g/cm³ density vetoes"),
        ("✓", "Two-tier dynamics: live 500-orbit IAS15 MEGNO (< 300 ms) + 10⁵-yr MC baselines"),
    ]
    scope_right = [
        ("✓", "Cold Case Anomaly Vault (≥ 3 match trigger) + Gemini 2.5 Flash & offline fallback"),
        ("✓", "React 19 + Three.js WebGL 3D Digital Twin, Plotly light curves & WebSocket sandbox"),
        ("✓", "Zero-spoiler progressive reveal, clickable Execution Dossiers & PDF Discovery Report"),
        ("○", "Planned v2.0: Layer 0 SQLite WAL sky_memory.db + NASA Archive / Gaia DR3 TAP cone search"),
        ("○", "Planned v2.0: TLS + batman + emcee MCMC posteriors & wired 4-branch Autopsy Router"),
    ]
    for col_idx, items in enumerate([scope_left, scope_right]):
        x = Inches(0.50) + col_idx * Inches(6.25)
        for r_idx, (mark, txt) in enumerate(items):
            y = Inches(1.82) + r_idx * Inches(0.72)
            is_impl = (mark == "✓")
            add_card(s6, x, y, Inches(6.08), Inches(0.64),
                     fill=CARD_BG if is_impl else CARD_BLUE_BG,
                     border=BORDER_GRAY)
            add_textbox(s6, x + Inches(0.12), y + Inches(0.08), Inches(0.42), Inches(0.48),
                        text=mark, size_pt=13, bold=True,
                        color=JECRC_RED if is_impl else NAVY_DARK,
                        align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
            add_textbox(s6, x + Inches(0.58), y + Inches(0.05), Inches(5.38), Inches(0.54),
                        text=txt, size_pt=10.5, color=TEXT_DARK, anchor=MSO_ANCHOR.MIDDLE)

    add_card(s6, Inches(0.50), Inches(5.48), Inches(12.33), Inches(1.00), fill=CARD_RED_BG, border=JECRC_RED)
    add_bullets(s6, Inches(0.65), Inches(5.54), Inches(12.03), Inches(0.88), [
        ("Stakeholders:", "Astrophysics Researchers (dossier audit & sandbox), Students/Educators (plain-English explainers & tooltips), System Operators."),
        ("Evaluation Boundary:", "Uses 5 deterministic synthetic/benchmark curves (seed 42); live MAST/ZTF/Rubin Kafka streams remain in v2.0 roadmap."),
    ], size_pt=10.8, space_after_pt=4)

    # -----------------------------------------------------------------------
    # SLIDE 7: Literature Review: Related Work (y = 1.80"–6.52")
    # -----------------------------------------------------------------------
    s7 = new_content_slide("Literature Review: Related Work")
    lit_cards = [
        ("Kepler, TESS & TRICERATOPS [1–4]",
         "All-sky 21 arcsec TESS pixels suffer Background Eclipsing Binary dilution δ_obs = δ_true/(1 + D); Gaia DR3 RUWE > 1.4 flags unresolved stellar multiplicity."),
        ("BLS & Transit Least Squares [5–6]",
         "Kovács et al. BLS detects box-shaped periodic dips rapidly; Hippke & Heller TLS refines sensitivity using Mandel-Agol limb-darkened ingress templates."),
        ("batman & emcee MCMC [7–8]",
         "Analytical transit light-curve modeling (Kreidberg) paired with affine-invariant MCMC sampling constrains radius ratio and impact parameter posteriors."),
        ("Paczyński Microlensing [10–11]",
         "Point-source point-lens magnification A(u) = (u² + 2)/[u√(u² + 4)] enables detection of isolated stellar-mass black holes (OGLE-2011-BLG-0462)."),
        ("REBOUND IAS15 & MEGNO [13–15]",
         "15th-order adaptive Gauss-Radau integration + Cincotta-Simó MEGNO converges to ⟨Y⟩ ≈ 2.0 for quasi-periodic orbits and diverges for chaotic resonances."),
        ("CosmoHunt's Synthesis [16–17]",
         "Unifies multi-stream detection with hard Astropy physics vetoes and an 8D ≥ 3-sector Anomaly Vault gate to eliminate LLM telemetry hallucinations."),
    ]
    for idx, (ltitle, lbody) in enumerate(lit_cards):
        col = idx % 3
        row = idx // 3
        x = Inches(0.50) + col * Inches(4.15)
        y = Inches(1.82) + row * Inches(2.40)
        is_last = (idx == 5)
        add_card(s7, x, y, Inches(4.02), Inches(2.24),
                 fill=CARD_RED_BG if is_last else CARD_BG,
                 border=JECRC_RED if is_last else BORDER_GRAY,
                 border_pt=1.5 if is_last else 1.0)
        add_textbox(s7, x + Inches(0.16), y + Inches(0.14), Inches(3.70), Inches(0.48),
                    text=ltitle, size_pt=12.5, bold=True,
                    color=JECRC_RED if is_last else NAVY_DARK)
        add_textbox(s7, x + Inches(0.16), y + Inches(0.66), Inches(3.70), Inches(1.44),
                    text=lbody, size_pt=10.8, color=TEXT_DARK)

    # -----------------------------------------------------------------------
    # SLIDE 8: Comparative Study (All 4 Columns from Report Table 2.1, y = 1.80"–6.52")
    # -----------------------------------------------------------------------
    s8 = new_content_slide("Comparative Study")
    t_shape = s8.shapes.add_table(8, 5, Inches(0.45), Inches(1.82), Inches(12.43), Inches(4.65))
    style_table(
        t_shape.table,
        col_widths=[Inches(1.85), Inches(2.45), Inches(2.50), Inches(2.45), Inches(3.18)],
        headers=[
            "Dimension",
            "Classical BLS Pipeline",
            "Deep-Learning Vetters (Astronet)",
            "Standalone N-Body Suites (Batch REBOUND)",
            "CosmoHunt (Proposed)",
        ],
        rows=[
            ["Primary Signal Scope", "Periodic box-shaped transit dips only", "Fixed transit/EB binary classification", "None (requires pre-fitted orbital elements)", "Multi-stream MoE: BLS/TLS*, upward microlensing, IsolationForest, TTV"],
            ["Telemetry & Layer 0", "Moving median or basic spline", "Pre-processed phase-folded segments", "N/A (numerical initial conditions)", "3-MAD clipped deg-3 SG + < 0.05 px guard; Layer 0 R(t) = F_obs − F_pred*"],
            ["Deterministic Physics Gate", "Post-hoc manual check", "Probabilistic softmax; no hard veto", "Manual energy/angular momentum checks", "Mandatory Stage 3 Astropy Roche, Hill (> 3.5 r_H), & < 25 g/cm³ gate"],
            ["Rejected Candidates", "Silently dropped as non-planet", "Low-score drop without root cause", "Simulation crashes or diverges", "Audit log + 4-branch Failure Autopsy & Escalation Router"],
            ["Orbital Chaos Check", "Not integrated", "Not integrated", "High-precision batch CLI scripts", "Two-tier: live 500-orbit IAS15 MEGNO (< 0.3 s) + 10⁵-yr MC baselines"],
            ["AI & Hallucination Gate", "None", "Black-box saliency maps only", "None", "8D Vault ≥ 3 sectors (cosine ≥ 0.85) + Gemini Flash / offline fallback"],
            ["Interactive 3D Twin", "Static matplotlib PNG plots", "Static phase-fold plots", "Offline post-processing plots", "Three.js WebGL 3D Twin + live WebSocket rogue-body sandbox"],
        ],
        header_pt=9.6, body_pt=8.7, v_margin_emu=14000,
        row_heights=[Inches(0.53)] + [Inches(0.588)] * 7,
    )

    # -----------------------------------------------------------------------
    # SLIDE 9: Feasibility Study (y = 1.80"–6.52")
    # -----------------------------------------------------------------------
    s9 = new_content_slide("Feasibility Study")
    feas = [
        ("Technical Feasibility", [
            ("Zero GPU Dependency:", "Astropy BLS + scikit-learn IsolationForest run in 62–82 ms on CPU."),
            ("C-Compiled REBOUND:", "IAS15 500-orbit integration completes in 88–282 ms on Apple ARM64 / x86_64."),
            ("Lightweight Persistence:", "Local JSON benchmarks + planned SQLite WAL TAP cache fit on a single SSD."),
        ]),
        ("Economic Feasibility", [
            ("Zero License Cost:", "100% open-source stack (FastAPI, Astropy, REBOUND, React 19, Three.js, Plotly)."),
            ("Free-Tier LLM Usage:", "Gemini 2.5 Flash triggers only on ≥ 3 Vault matches; offline heuristic avoids API cost."),
            ("Commodity Hardware:", "Runs locally on 8–16 GB RAM student/lab laptops without cloud GPU clusters."),
        ]),
        ("Operational Feasibility", [
            ("Air-Gapped Resilience:", "Pre-seeded benchmark targets guarantee 100% deterministic responsiveness during offline vivas."),
            ("Evaluator Accessibility:", "Clickable Stage Execution Dossiers, plain-English summaries, and tooltips bridge domain gaps."),
            ("Single-Command Launch:", "./start_demo.sh starts FastAPI (:8000) and Vite (:5173) simultaneously."),
        ]),
    ]
    for i, (ftitle, fitems) in enumerate(feas):
        x = Inches(0.50) + i * Inches(4.15)
        add_card(s9, x, Inches(1.82), Inches(4.02), Inches(3.75), fill=CARD_BG, border=BORDER_GRAY)
        add_card(s9, x, Inches(1.82), Inches(4.02), Inches(0.50), fill=NAVY_DARK if i != 1 else JECRC_RED, border=None)
        add_textbox(s9, x + Inches(0.12), Inches(1.82), Inches(3.78), Inches(0.50),
                    text=ftitle, size_pt=13.5, bold=True, color=WHITE,
                    align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
        add_bullets(s9, x + Inches(0.12), Inches(2.40), Inches(3.78), Inches(3.08), fitems, size_pt=10.5, space_after_pt=6)

    add_card(s9, Inches(0.50), Inches(5.70), Inches(12.33), Inches(0.78), fill=CARD_RED_BG, border=JECRC_RED)
    add_textbox(
        s9, Inches(0.65), Inches(5.74), Inches(12.03), Inches(0.70),
        text="Conclusion: CosmoHunt satisfies all technical, economic, and operational feasibility criteria for local university deployment and live demonstration.",
        size_pt=11.8, bold=True, color=JECRC_RED, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE
    )

    # -----------------------------------------------------------------------
    # SLIDE 10: System Design: Architecture (y = 1.80"–6.52")
    # -----------------------------------------------------------------------
    s10 = new_content_slide("System Design: Multi-Tier Architecture")
    add_picture_fit(s10, fig_3_1, Inches(0.45), Inches(1.82), Inches(7.65), Inches(4.66), "Figure 3.1: System Architecture")
    tiers = [
        ("1", "Tier 1: Client Presentation", "React 19 + Vite 8 SPA: 6-stage stepper, Execution Dossiers, Plotly light curves, Three.js 3D Twin & AI Copilot."),
        ("2", "Tier 2: FastAPI ASGI Gateway", "Uvicorn (:8000) serving /api/cases, /api/analyze/{id}, /api/chat, and /ws/sandbox WebSocket."),
        ("3", "Tier 3: 6-Stage Physics & AI", "SG detrending, MoE triage, Astropy guardrails, 500-orbit REBOUND IAS15, & Vault-gated Gemini."),
        ("4", "Tier 4: Data, Vault & Layer 0*", "JSON benchmark cases + Cold Case Anomaly Vault; planned SQLite WAL sky_memory.db & TAP feeds."),
    ]
    for idx, (num, ttitle, tbody) in enumerate(tiers):
        y = Inches(1.82) + idx * Inches(1.19)
        add_card(s10, Inches(8.28), y, Inches(4.55), Inches(1.09), fill=CARD_BG, border=BORDER_GRAY)
        add_card(s10, Inches(8.40), y + Inches(0.11), Inches(0.36), Inches(0.34), fill=JECRC_RED, border=None)
        add_textbox(s10, Inches(8.40), y + Inches(0.11), Inches(0.36), Inches(0.34),
                    text=num, size_pt=11, bold=True, color=WHITE,
                    align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
        add_textbox(s10, Inches(8.84), y + Inches(0.08), Inches(3.86), Inches(0.38),
                    text=ttitle, size_pt=11.5, bold=True, color=NAVY_DARK, anchor=MSO_ANCHOR.MIDDLE)
        add_textbox(s10, Inches(8.40), y + Inches(0.46), Inches(4.30), Inches(0.58),
                    text=tbody, size_pt=9.8, color=TEXT_DARK)

    # -----------------------------------------------------------------------
    # SLIDE 11: System Design: Use Case & Activity Diagrams (y = 1.80"–6.52")
    # -----------------------------------------------------------------------
    s11 = new_content_slide("System Design: Use Case & Activity Diagrams")
    add_picture_fit(s11, fig_3_2, Inches(0.50), Inches(1.82), Inches(5.95), Inches(3.55), "Figure 3.2: UML Use Case Diagram")
    add_picture_fit(s11, fig_3_3, Inches(6.88), Inches(1.82), Inches(5.95), Inches(3.55), "Figure 3.3: UML Activity Diagram")
    add_textbox(s11, Inches(0.50), Inches(5.42), Inches(5.95), Inches(0.34),
                text="Figure 3.2: UML Use Case Diagram (Researcher, Student, Operator)",
                size_pt=10.5, bold=True, color=NAVY_DARK, align=PP_ALIGN.CENTER)
    add_textbox(s11, Inches(6.88), Inches(5.42), Inches(5.95), Inches(0.34),
                text="Figure 3.3: 6-Stage Evaluation & Failure Autopsy Activity Flow",
                size_pt=10.5, bold=True, color=NAVY_DARK, align=PP_ALIGN.CENTER)
    add_card(s11, Inches(0.50), Inches(5.82), Inches(12.33), Inches(0.66), fill=CARD_BG, border=BORDER_GRAY)
    add_textbox(
        s11, Inches(0.65), Inches(5.86), Inches(12.03), Inches(0.58),
        text="Control Flow: Guardrail rejections skip Stage 4 to save compute (68.7 ms), while ESC_HIDDEN_BODY escalates into Stage 4's 2:1 MMR solver.",
        size_pt=10.8, bold=True, color=TEXT_DARK, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE
    )

    # -----------------------------------------------------------------------
    # SLIDE 12: System Design: Sequence Diagram (y = 1.80"–6.52")
    # -----------------------------------------------------------------------
    s12 = new_content_slide("System Design: Sequence Diagram")
    add_picture_fit(s12, fig_3_4, Inches(0.45), Inches(1.82), Inches(7.65), Inches(4.66), "Figure 3.4: UML Sequence Diagram")
    seq_steps = [
        ("1", "Researcher selects target & clicks Run Pipeline"),
        ("2", "React sends POST /api/analyze/{case_id}"),
        ("3", "FastAPI invokes run_pipeline(case_id)"),
        ("4", "Stages 1–3 run SG detrending, MoE & Astropy gates"),
        ("5", "Passing / escalated cases run 500-orbit IAS15"),
        ("6", "Stage 5 checks ≥ 3 Vault matches & Gemini/fallback"),
        ("7", "200 OK JSON renders 3D WebGL Twin & Light Curves"),
        ("8", "POST /api/chat answers grounded in active MEGNO"),
    ]
    for idx, (num, stxt) in enumerate(seq_steps):
        y = Inches(1.82) + idx * Inches(0.59)
        add_card(s12, Inches(8.28), y, Inches(4.55), Inches(0.52), fill=CARD_BG, border=BORDER_GRAY)
        add_card(s12, Inches(8.38), y + Inches(0.09), Inches(0.34), Inches(0.34), fill=NAVY_DARK, border=None)
        add_textbox(s12, Inches(8.38), y + Inches(0.09), Inches(0.34), Inches(0.34),
                    text=num, size_pt=10.5, bold=True, color=WHITE,
                    align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
        add_textbox(s12, Inches(8.80), y + Inches(0.04), Inches(3.92), Inches(0.44),
                    text=stxt, size_pt=10.0, color=TEXT_DARK, anchor=MSO_ANCHOR.MIDDLE)

    # -----------------------------------------------------------------------
    # SLIDE 13: System Design: DFD, ER & Failure Autopsy Router (y = 1.80"–6.52")
    # -----------------------------------------------------------------------
    s13 = new_content_slide("System Design: DFD, ER Schema & Failure Autopsy")
    add_picture_fit(s13, fig_3_6, Inches(0.50), Inches(1.82), Inches(5.95), Inches(3.40), "Figure 3.6: Level 1 DFD")
    add_picture_fit(s13, fig_3_7, Inches(6.88), Inches(1.82), Inches(5.95), Inches(3.40), "Figure 3.7: SQLite WAL ER Diagram")
    add_textbox(s13, Inches(0.50), Inches(5.26), Inches(5.95), Inches(0.34),
                text="Figure 3.6: Level 1 Data Flow Diagram (Processes 1.0–6.0)",
                size_pt=10.5, bold=True, color=NAVY_DARK, align=PP_ALIGN.CENTER)
    add_textbox(s13, Inches(6.88), Inches(5.26), Inches(5.95), Inches(0.34),
                text="Figure 3.7: 6-Table SQLite WAL Persistence Schema (v2.0)",
                size_pt=10.5, bold=True, color=NAVY_DARK, align=PP_ALIGN.CENTER)
    add_card(s13, Inches(0.50), Inches(5.66), Inches(12.33), Inches(0.82), fill=CARD_RED_BG, border=JECRC_RED)
    add_textbox(
        s13, Inches(0.65), Inches(5.70), Inches(12.03), Inches(0.74),
        text="4-Branch Stage 3 Failure Autopsy Router: ERR_S1_NOISE_LEAK (re-detrend) | ERR_S2_ML_MISCLASS (τ/T > 0.45, σ_OE > 3.0 → EB) | ESC_HIDDEN_BODY (TTV ≥ 2 min / RUWE > 1.4 → Stage 4) | ESC_EXTREME_PHYS (8D Vault).",
        size_pt=10.2, bold=True, color=TEXT_DARK, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE
    )

    # -----------------------------------------------------------------------
    # SLIDE 14: Methodology: 6-Stage Neuro-Symbolic Pipeline (y = 1.80"–6.52")
    # -----------------------------------------------------------------------
    s14 = new_content_slide("Methodology: 6-Stage Neuro-Symbolic Pipeline")
    stages = [
        ("Stage 1", "Ingestion & Detrend", "3-MAD clipped deg-3 Savitzky-Golay filter; < 0.05 px centroid & flag check; Layer 0 R(t) context."),
        ("Stage 2", "MoE Parallel Triage", "BoxLeastSquares transits, upward PSPL microlensing (Z_up > 6.5σ), IsolationForest & TTV monitor."),
        ("Stage 3", "Physics Guardrails", "Astropy density (< 25 g/cm³), fluid Roche limit, mutual Hill (> 3.5 r_H) & 4-branch Autopsy."),
        ("Stage 4", "REBOUND IAS15", "500-orbit adaptive Gauss-Radau MEGNO ⟨Y⟩ (< 300 ms), 2:1 MMR injection & 10⁵-yr MC baseline."),
        ("Stage 5", "8D Vault & AI", "≥ 3-sector reproducibility trigger unlocking Gemini 2.5 Flash synthesis + deterministic fallback."),
        ("Stage 6", "3D WebGL Twin", "Interactive Three.js orbital canvas, Plotly phase-folded charts & /ws/sandbox rogue injector."),
    ]
    for idx, (st_num, st_name, st_desc) in enumerate(stages):
        col = idx % 3
        row = idx // 3
        x = Inches(0.50) + col * Inches(4.15)
        y = Inches(1.82) + row * Inches(1.94)
        add_card(s14, x, y, Inches(4.02), Inches(1.80), fill=CARD_BG, border=BORDER_GRAY)
        add_card(s14, x, y, Inches(4.02), Inches(0.46),
                 fill=JECRC_RED if idx in (2, 3) else NAVY_DARK, border=None)
        add_textbox(s14, x + Inches(0.12), y, Inches(3.78), Inches(0.46),
                    text=f"{st_num}: {st_name}", size_pt=12, bold=True, color=WHITE,
                    align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
        add_textbox(s14, x + Inches(0.14), y + Inches(0.54), Inches(3.74), Inches(1.16),
                    text=st_desc, size_pt=10.8, color=TEXT_DARK)

    add_card(s14, Inches(0.50), Inches(5.74), Inches(12.33), Inches(0.74), fill=NAVY_DARK, border=None)
    add_textbox(
        s14, Inches(0.65), Inches(5.78), Inches(12.03), Inches(0.66),
        text="End-to-End Local Execution: 68.7 ms (early reject) to 298.6 ms (4-planet resonant chain) | Live WebSocket Perturbation: ~167–191 ms",
        size_pt=11.5, bold=True, color=WHITE, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE
    )

    # -----------------------------------------------------------------------
    # SLIDE 15: Methodology: Algorithms & Core Equations (y = 1.80"–6.52")
    # -----------------------------------------------------------------------
    s15 = new_content_slide("Methodology: Algorithms & Core Equations")
    t15 = s15.shapes.add_table(5, 3, Inches(0.50), Inches(1.82), Inches(12.33), Inches(4.65))
    style_table(
        t15.table,
        col_widths=[Inches(2.85), Inches(5.35), Inches(4.13)],
        headers=["Algorithm / Stage", "Mathematical Formulation & Logic", "Astrophysical / System Role"],
        rows=[
            ["Alg 4.1: Stage 1–2 Detrend & MoE",
             "MAD_σ = 1.4826 × median(|F − med|); mask |F − med| > 3σ before deg-3 SG (win ≤ 101); Z_up = (max(F_det) − 1) / MAD_σ > 6.5",
             "Preserves sharp transit dips and symmetric 4.8× Paczyński microlensing peaks without smoothing."],
            ["Alg 4.2: Stage 4 Two-Tier IAS15",
             "15th-order Gauss-Radau (G = 4π² AU³ yr⁻² M☉⁻¹) over 500 orbits; ⟨Y⟩ ≈ 2.0 (regular) vs. ⟨Y⟩ > 3.0 (chaotic) + 10⁵-yr MC",
             "Screens orbital chaos in < 300 ms; stabilizes TIC-402710280 ⟨Y⟩: 5.6 → 1.941 via 1.8 M⊕ 2:1 MMR."],
            ["Alg 4.3: Stage 3 Guardrails & Autopsy",
             "ρ_p = M_p / (4/3 π R_p³) < 25 g/cm³; a > d_roche = 2.44 R_*(ρ_*/ρ_p)^(1/3); Δa > 3.5 r_H; τ/T > 0.45, σ_OE > 3.0, RUWE > 1.4",
             "Vetoes unphysical false positives in 0.24 ms and routes TTV/Hill anomalies to hidden-body solver."],
            ["Alg 4.4: Stage 5 8D Vault & Copilot",
             "8D vector [P, depth, dur, TTV, Z_up, iso, ρ_p, ⟨Y⟩]; cosine similarity ≥ 0.85 across ≥ 3 sky sectors unlocks Gemini 2.5 Flash",
             "Prevents LLM hallucination on single-target noise; deterministic fallback guarantees offline Q&A."],
        ],
        header_pt=10.5, body_pt=9.5, v_margin_emu=20000,
        row_heights=[Inches(0.55)] + [Inches(1.025)] * 4,
    )

    # -----------------------------------------------------------------------
    # SLIDE 16: Tools, Technology & System Requirements (y = 1.80"–6.52")
    # -----------------------------------------------------------------------
    s16 = new_content_slide("Tools, Technology & System Requirements")
    tech_cards = [
        ("Backend & ASGI", "Python 3.9.6, FastAPI 0.128.8, Uvicorn 0.39.0, WebSockets 15.0.1, Pydantic 2.13.5"),
        ("Astrophysics & Signal", "Astropy 6.0.1 (BLS, constants/units), SciPy 1.13.1 (SG filter), NumPy 1.26.4, scikit-learn 1.6.1"),
        ("N-Body Simulation", "REBOUND 5.2.3 (C-compiled IAS15 adaptive Gauss-Radau integrator & MEGNO)"),
        ("AI & Grounding", "Google GenAI SDK 1.47.0 (Gemini 2.5 Flash), python-dotenv 1.2.1, deterministic heuristic fallback"),
        ("Frontend & 3D WebGL", "React 19.3.1, Vite 8.4.0, Three.js 0.187.0, @react-three/fiber 9.8.2, @react-three/drei 10.7.9"),
        ("Scientific Charting", "Plotly.js 4.3.1 (raw/detrended & phase-folded flux, MEGNO timelapse), Lucide icons"),
    ]
    for idx, (tt, tb) in enumerate(tech_cards):
        col = idx % 3
        row = idx // 3
        x = Inches(0.50) + col * Inches(4.15)
        y = Inches(1.82) + row * Inches(1.54)
        add_card(s16, x, y, Inches(4.02), Inches(1.42), fill=CARD_BG, border=BORDER_GRAY)
        add_textbox(s16, x + Inches(0.16), y + Inches(0.10), Inches(3.70), Inches(0.38),
                    text=tt, size_pt=12.5, bold=True, color=JECRC_RED)
        add_textbox(s16, x + Inches(0.16), y + Inches(0.50), Inches(3.70), Inches(0.84),
                    text=tb, size_pt=10.5, color=TEXT_DARK)

    add_card(s16, Inches(0.50), Inches(4.92), Inches(12.33), Inches(1.56), fill=CARD_BLUE_BG, border=NAVY_DARK)
    add_bullets(s16, Inches(0.66), Inches(5.00), Inches(12.01), Inches(1.40), [
        ("Hardware Specs:", "Min: 4-core 64-bit CPU, 8 GB RAM, WebGL 2.0 GPU, 2 GB SSD | Tested: Apple M3 Pro (ARM64), 16+ GB RAM, NVMe SSD."),
        ("Software Environment:", "macOS / Linux / WSL2, Python ≥ 3.9 (.venv), Node.js ≥ 20 LTS, Chrome/Safari/Firefox with WebGL 2.0 enabled."),
        ("Runtime Bindings:", "FastAPI Uvicorn on 127.0.0.1:8000 (/docs OpenAPI, /ws/sandbox) + Vite dev server on localhost:5173 via ./start_demo.sh."),
    ], size_pt=10.5, space_after_pt=4)

    # -----------------------------------------------------------------------
    # SLIDE 17: Roles and Responsibilities (y = 1.80"–6.52")
    # -----------------------------------------------------------------------
    s17 = new_content_slide("Roles and Responsibilities")
    add_card(s17, Inches(0.50), Inches(1.82), Inches(7.65), Inches(4.66), fill=CARD_BG, border=BORDER_GRAY)
    add_card(s17, Inches(0.50), Inches(1.82), Inches(7.65), Inches(0.78), fill=NAVY_DARK, border=None)
    add_textbox(s17, Inches(0.68), Inches(1.86), Inches(7.30), Inches(0.38),
                text=f"Gagnesh ({reg_no}) — Solo Developer & Researcher",
                size_pt=14.5, bold=True, color=WHITE)
    add_textbox(s17, Inches(0.68), Inches(2.24), Inches(7.30), Inches(0.32),
                text="B.Tech. Computer Science & Engineering, VII Semester | JECRC University, Jaipur",
                size_pt=10.5, italic=True, color=WHITE)

    add_bullets(s17, Inches(0.68), Inches(2.68), Inches(7.30), Inches(3.72), [
        ("System Architecture & Layer 0 Design:", "Authored neuro-symbolic Cosmic Seismometer architecture, 4-branch Failure Autopsy Router, and SQLite WAL schema."),
        ("Astrophysics & N-Body Backend (1,683 LOC):", "Built FastAPI REST/WebSocket gateway, SG detrending, MoE triage, Astropy guardrails & REBOUND IAS15 engine."),
        ("AI Grounding & Anomaly Vault:", "Implemented ≥ 3-sector Cold Case Anomaly Vault trigger, Gemini 2.5 Flash prompts & offline heuristic fallback."),
        ("3D WebGL Digital Twin Frontend (2,250 LOC):", "Engineered React 19 dashboard, Three.js / R3F orbital visualizer, Plotly light curves & WebSocket rogue injector."),
        ("Verification & Documentation:", "Executed L1–L6 TestClient/WebSocket/Vite verification suite, documented defects D-01–D-07, and authored report."),
    ], size_pt=10.6, space_after_pt=5.5)

    add_card(s17, Inches(8.35), Inches(1.82), Inches(4.48), Inches(4.66), fill=CARD_RED_BG, border=JECRC_RED, border_pt=1.5)
    add_card(s17, Inches(8.35), Inches(1.82), Inches(4.48), Inches(0.78), fill=JECRC_RED, border=None)
    add_textbox(s17, Inches(8.48), Inches(1.86), Inches(4.22), Inches(0.38),
                text=guide_name, size_pt=14, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
    add_textbox(s17, Inches(8.48), Inches(2.24), Inches(4.22), Inches(0.32),
                text=f"Project Guide ({guide_desig})", size_pt=10.5, italic=True, color=WHITE, align=PP_ALIGN.CENTER)
    add_bullets(s17, Inches(8.50), Inches(2.74), Inches(4.18), Inches(3.56), [
        ("Technical Mentorship:", "Guided problem formulation, interdisciplinary scope, and milestone reviews."),
        ("Methodology Review:", "Evaluated neuro-symbolic verification rigor and failure autopsy logic."),
        ("Report & Viva Supervision:", "Reviewed documentation standards, acceptance metrics, and presentation structure."),
    ], size_pt=10.8, space_after_pt=8)

    # -----------------------------------------------------------------------
    # SLIDE 18: Implementation: Modules Built (y = 1.80"–6.52")
    # -----------------------------------------------------------------------
    s18 = new_content_slide("Implementation: Modules Built")
    modules = [
        ("1", "Seed & Vault Generator", "backend/seed_data.py: 5 deterministic 1,200-cadence light curves (seed 42) + 5-entry Anomaly Vault."),
        ("2", "Stage 1 Detrending", "run_stage_1(): 3-MAD masked deg-3 Savitzky-Golay filter + < 0.05 px centroid & flag validation."),
        ("3", "Stage 2 MoE Triage", "run_stage_2(): Parallel BoxLeastSquares, upward PSPL spike (Z > 6.5σ), IsolationForest & TTV."),
        ("4", "Stage 3 Guardrails", "run_stage_3(): Astropy density (< 25 g/cm³), fluid Roche limit & mutual Hill (> 3.5 r_H) gates."),
        ("5", "Stage 4 REBOUND IAS15", "run_stage_4(): 500-orbit IAS15 MEGNO ⟨Y⟩ + 25-step timelapse + 2:1 MMR perturber injection."),
        ("6", "Stage 5 Vault & Copilot", "run_stage5_synthesis() & run_chat_assistant(): ≥ 3-sector trigger + Gemini 2.5 Flash / offline fallback."),
        ("7", "WebSocket 3D Sandbox", "_simulate_sandbox() (/ws/sandbox): Live 500-orbit mass/eccentricity & up to 3 custom rogue bodies."),
        ("8", "Mission Control UI", "frontend/src/App.jsx: Progressive stepper, Execution Dossiers, Plotly charts, Three.js Twin & PDF export."),
    ]
    for idx, (num, mtitle, mdesc) in enumerate(modules):
        col = idx % 4
        row = idx // 4
        x = Inches(0.45) + col * Inches(3.15)
        y = Inches(1.82) + row * Inches(2.40)
        add_card(s18, x, y, Inches(2.98), Inches(2.24), fill=CARD_BG, border=BORDER_GRAY)
        add_card(s18, x + Inches(0.12), y + Inches(0.12), Inches(0.38), Inches(0.36), fill=JECRC_RED, border=None)
        add_textbox(s18, x + Inches(0.12), y + Inches(0.12), Inches(0.38), Inches(0.36),
                    text=num, size_pt=11.5, bold=True, color=WHITE,
                    align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
        add_textbox(s18, x + Inches(0.56), y + Inches(0.08), Inches(2.30), Inches(0.46),
                    text=mtitle, size_pt=11.5, bold=True, color=NAVY_DARK, anchor=MSO_ANCHOR.MIDDLE)
        add_textbox(s18, x + Inches(0.12), y + Inches(0.60), Inches(2.74), Inches(1.52),
                    text=mdesc, size_pt=10.2, color=TEXT_DARK)

    # -----------------------------------------------------------------------
    # SLIDE 19: Results: Application Screens (1/2) (y = 1.80"–6.52")
    # -----------------------------------------------------------------------
    s19 = new_content_slide("Results: Application Screens (1/2)")
    screens_1 = [
        (ss_1, "Figure 5.1: TOI-270 Validated Dashboard",
         "All 6 stages PASS; BLS locks P = 3.3628 d (SNR 33.7); 3D WebGL Twin renders 3 harmonious orbits with MEGNO ⟨Y⟩ = 2.00 (STABLE)."),
        (ss_2, "Figure 5.2: TIC-99812041 Guardrail Reject",
         "Stage 3 Dossier catches unphysical bulk density ρ_p = 48.49 g/cm³ (> 25 g/cm³), rejecting in 0.24 ms and skipping Stage 4."),
        (ss_3, "Figure 5.3: Stage 4 REBOUND MEGNO Dossier",
         "500-orbit IAS15 timelapse confirms ⟨Y(500)⟩ = 1.968 and bounded inner eccentricity, matching 99.4% 10⁵-yr MC survival."),
    ]
    for idx, (img_p, cap, desc) in enumerate(screens_1):
        x = Inches(0.48) + idx * Inches(4.21)
        add_card(s19, x, Inches(1.82), Inches(3.96), Inches(4.66), fill=CARD_BG, border=BORDER_GRAY)
        add_picture_fit(s19, img_p, x + Inches(0.10), Inches(1.92), Inches(3.76), Inches(2.50), cap)
        add_textbox(s19, x + Inches(0.14), Inches(4.50), Inches(3.68), Inches(0.48),
                    text=cap, size_pt=11, bold=True, color=JECRC_RED)
        add_textbox(s19, x + Inches(0.14), Inches(5.02), Inches(3.68), Inches(1.36),
                    text=desc, size_pt=10.2, color=TEXT_DARK)

    # -----------------------------------------------------------------------
    # SLIDE 20: Results: Application Screens (2/2) (Horizontal Split Card Layout, y = 1.80"–6.52")
    # -----------------------------------------------------------------------
    s20 = new_content_slide("Results: Application Screens (2/2)")
    screens_2_left = [
        (ss_4, "Figure 5.4: OGLE-2026-BLG-0412 Microlensing",
         "3-MAD Savitzky-Golay detrending preserves the 4.8× symmetric upward Paczyński peak (Z = 9726.5σ) from a 7.4 M☉ black hole."),
        (ss_5, "Figure 5.5: 3D Rogue-Body Sandbox Injection",
         "TIC-402710280 triggers ≥ 3-sector Gemini synthesis; injecting Rogue-1 (500 M⊕ @ 0.10 AU) renders its crimson orbit live."),
    ]
    for idx, (img_p, cap, desc) in enumerate(screens_2_left):
        y = Inches(1.82) + idx * Inches(2.42)
        add_card(s20, Inches(0.45), y, Inches(7.35), Inches(2.24), fill=CARD_BG, border=BORDER_GRAY)
        add_picture_fit(s20, img_p, Inches(0.55), y + Inches(0.10), Inches(4.10), Inches(2.04), cap)
        add_textbox(s20, Inches(4.75), y + Inches(0.18), Inches(2.92), Inches(0.58),
                    text=cap, size_pt=11.5, bold=True, color=JECRC_RED)
        add_textbox(s20, Inches(4.75), y + Inches(0.80), Inches(2.92), Inches(1.30),
                    text=desc, size_pt=10.5, color=TEXT_DARK)

    # Right horizontal split showcase card for portrait Figure 5.6 (06_executive_report_and_chat.png)
    add_card(s20, Inches(7.98), Inches(1.82), Inches(4.90), Inches(4.66), fill=CARD_BG, border=JECRC_RED, border_pt=1.5)
    add_picture_fit(s20, ss_6, Inches(8.10), Inches(1.92), Inches(2.05), Inches(4.46), "Figure 5.6: Grounded AI Mission Copilot")
    add_textbox(s20, Inches(10.12), Inches(1.96), Inches(2.64), Inches(0.62),
                text="Figure 5.6: Grounded AI Mission Copilot", size_pt=12, bold=True, color=JECRC_RED)
    add_textbox(
        s20, Inches(10.12), Inches(2.64), Inches(2.64), Inches(1.45),
        text="Context-aware conversational drawer answers MEGNO and anti-hallucination questions anchored directly to TIC-402710280's deterministic physics.",
        size_pt=10.5, color=TEXT_DARK
    )
    add_bullets(s20, Inches(10.10), Inches(4.15), Inches(2.66), Inches(2.15), [
        ("Active Context:", "TIC-402710280 (baseline MEGNO = 2.01)."),
        ("Hallucination Guard:", "Deterministic equations + Vault anchor."),
        ("Drawer Fidelity:", "Full portrait UI readable at 4.46\" height."),
    ], size_pt=9.8, space_after_pt=5)

    # -----------------------------------------------------------------------
    # SLIDE 21: Results: Testing & Performance Benchmarks (y = 1.80"–6.52")
    # -----------------------------------------------------------------------
    s21 = new_content_slide("Results: Testing & Performance Benchmarks")
    chart1_buf, chart2_buf = render_benchmark_charts()
    add_card(s21, Inches(0.45), Inches(1.82), Inches(6.15), Inches(3.75), fill=WHITE, border=BORDER_GRAY)
    c1_h = Inches(3.55)
    c1_w = int(c1_h * (5.6 / 3.4))
    s21.shapes.add_picture(chart1_buf, Inches(0.45) + (Inches(6.15) - c1_w) // 2, Inches(1.92), width=c1_w, height=c1_h)

    add_card(s21, Inches(6.78), Inches(1.82), Inches(6.10), Inches(3.75), fill=WHITE, border=BORDER_GRAY)
    c2_h = Inches(3.55)
    c2_w = int(c2_h * (5.4 / 3.4))
    s21.shapes.add_picture(chart2_buf, Inches(6.78) + (Inches(6.10) - c2_w) // 2, Inches(1.92), width=c2_w, height=c2_h)

    add_card(s21, Inches(0.45), Inches(5.72), Inches(12.43), Inches(0.76), fill=JECRC_RED, border=None)
    add_textbox(
        s21, Inches(0.60), Inches(5.76), Inches(12.13), Inches(0.68),
        text="9 / 9 FastAPI & WebSocket checks PASS  •  Vite production build: 2,755 modules in 802 ms (0 errors)  •  Stage 3 early-exit rejection delivers a 3.5×–4.3× runtime speedup (68.7 ms vs. 298.6 ms)",
        size_pt=11.5, bold=True, color=WHITE, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE
    )

    # -----------------------------------------------------------------------
    # SLIDE 22: Conclusion (y = 1.80"–6.52")
    # -----------------------------------------------------------------------
    s22 = new_content_slide("Conclusion")
    add_card(s22, Inches(0.50), Inches(1.82), Inches(5.95), Inches(4.66), fill=CARD_BG, border=BORDER_GRAY)
    add_card(s22, Inches(0.50), Inches(1.82), Inches(5.95), Inches(0.54), fill=NAVY_DARK, border=None)
    add_textbox(s22, Inches(0.66), Inches(1.82), Inches(5.63), Inches(0.54),
                text="Key Achievements", size_pt=14, bold=True, color=WHITE,
                align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    add_bullets(s22, Inches(0.66), Inches(2.44), Inches(5.63), Inches(3.92), [
        ("Sub-300 ms Neuro-Symbolic Pipeline:", "Executes 6 stages locally in 68.7–298.6 ms and live WebSocket perturbations in ~167–191 ms."),
        ("Hard Physics Veto Power:", "Stage 3 rejects unphysical candidates (48.49 g/cm³) in 0.24 ms before wasting N-body cycles."),
        ("Multi-Phenomenon Sensitivity:", "Detects transits, 4.8× black-hole microlensing peaks, and 4.2-min TTV resonant companions."),
        ("Hallucination-Resistant Synthesis:", "≥ 3-sector Anomaly Vault gate + deterministic offline fallback ensure 100% demo reliability."),
    ], size_pt=10.8, space_after_pt=6)

    add_card(s22, Inches(6.88), Inches(1.82), Inches(5.95), Inches(4.66), fill=CARD_RED_BG, border=JECRC_RED)
    add_card(s22, Inches(6.88), Inches(1.82), Inches(5.95), Inches(0.54), fill=JECRC_RED, border=None)
    add_textbox(s22, Inches(7.04), Inches(1.82), Inches(5.63), Inches(0.54),
                text="Honest Prototype Limitations (Table 5.4)", size_pt=14, bold=True, color=WHITE,
                align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    add_bullets(s22, Inches(7.04), Inches(2.44), Inches(5.63), Inches(3.92), [
        ("Synthetic Telemetry & Targeted BLS:", "Uses 5 seeded benchmark light curves (seed 42) and ±20% BLS search rather than live MAST FITS."),
        ("JSON Storage vs. SQLite WAL:", "Targets and Anomaly Vault use flat JSON files; 6-table sky_memory.db remains planned."),
        ("Unwired v2.0 Autopsy Checks:", "Gaia DR3 RUWE dilution, odd-even σ_OE, V-vs-U τ/T, and TLS/MCMC are specified for v2.0."),
        ("Code Audit Items (D-01–D-07):", "Single-file App.jsx (2,250 lines), unpinned requirements.txt, and Stage 5 model ID alignment."),
    ], size_pt=10.8, space_after_pt=6)

    # -----------------------------------------------------------------------
    # SLIDE 23: Future Scope & Enhancements (y = 1.80"–6.52")
    # -----------------------------------------------------------------------
    s23 = new_content_slide("Future Scope & Enhancements")
    roadmap = [
        ("1", "P1: Code Hygiene & Modular UI",
         "Resolve Defects D-01–D-07, align Stage 5 & Copilot on gemini-2.5-flash, pin requirements.txt, and split App.jsx."),
        ("2", "P2: TLS + batman + emcee MCMC",
         "Upgrade Stage 2 from rectangular BLS to limb-darkened Transit Least Squares and affine-invariant MCMC posteriors."),
        ("3", "P2: Full 4-Branch Autopsy & TTV Solver",
         "Wire run_failure_autopsy() (σ_OE, τ/T, Gaia RUWE) into pipeline.py and add inverse REBOUND/TTVFast fitting."),
        ("4", "P3: Live MAST FITS & Layer 0 Watchdog",
         "Deploy catalog_watchdog.py with SQLite WAL sky_memory.db, NASA/Gaia TAP cone search & /api/watchdog/stream."),
        ("5", "P4: ZTF / Vera C. Rubin Kafka Brokers",
         "Ingest real-time synoptic alert streams indexed over HEALPix sky tiles with 8D cosine (≥ 0.85) clustering."),
        ("6", "P4: JWST Spectroscopy Planning",
         "Integrate automated JWST NIRSpec/MIRI transmission spectroscopy exposure-time estimation for validated targets."),
    ]
    for idx, (num, rtitle, rdesc) in enumerate(roadmap):
        col = idx % 2
        row = idx // 2
        x = Inches(0.50) + col * Inches(6.25)
        y = Inches(1.82) + row * Inches(1.61)
        add_card(s23, x, y, Inches(6.08), Inches(1.44), fill=CARD_BG, border=BORDER_GRAY)
        add_card(s23, x + Inches(0.14), y + Inches(0.14), Inches(0.38), Inches(0.38), fill=JECRC_RED, border=None)
        add_textbox(s23, x + Inches(0.14), y + Inches(0.14), Inches(0.38), Inches(0.38),
                    text=num, size_pt=12, bold=True, color=WHITE,
                    align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
        add_textbox(s23, x + Inches(0.60), y + Inches(0.10), Inches(5.36), Inches(0.44),
                    text=rtitle, size_pt=12.5, bold=True, color=NAVY_DARK, anchor=MSO_ANCHOR.MIDDLE)
        add_textbox(s23, x + Inches(0.16), y + Inches(0.56), Inches(5.76), Inches(0.80),
                    text=rdesc, size_pt=10.5, color=TEXT_DARK)

    # -----------------------------------------------------------------------
    # SLIDE 24: References (IEEE Format, y = 1.80"–6.50", 9.2 pt)
    # -----------------------------------------------------------------------
    s24 = new_content_slide("References")
    refs_left = [
        "[1] W. J. Borucki et al., \"Kepler planet-detection mission: Introduction and first results,\" Science, vol. 327, pp. 977–980, 2010.",
        "[2] G. R. Ricker et al., \"Transiting Exoplanet Survey Satellite (TESS),\" J. Astron. Telesc. Instrum. Syst., vol. 1, 014003, 2015.",
        "[3] S. Giacalone et al., \"Vetting of 384 TESS Objects of Interest with TRICERATOPS,\" Astron. J., vol. 161, no. 1, Art. 24, 2021.",
        "[4] Gaia Collaboration et al., \"Gaia Data Release 3: Summary of content and survey properties,\" Astron. Astrophys., vol. 674, A1, 2023.",
        "[5] G. Kovács, S. Zucker, and T. Mazeh, \"A box-fitting algorithm in the search for periodic transits,\" Astron. Astrophys., vol. 391, pp. 369–377, 2002.",
        "[6] M. Hippke and R. Heller, \"Optimized transit detection algorithm (TLS),\" Astron. Astrophys., vol. 623, A39, 2019.",
        "[7] L. Kreidberg, \"batman: BAsic Transit Model calculatioN in Python,\" Publ. Astron. Soc. Pac., vol. 127, pp. 1161–1165, 2015.",
    ]
    refs_right = [
        "[8] D. Foreman-Mackey et al., \"emcee: The MCMC hammer,\" Publ. Astron. Soc. Pac., vol. 125, pp. 306–312, 2013.",
        "[9] F. T. Liu, K. M. Ting, and Z.-H. Zhou, \"Isolation forest,\" in Proc. 8th IEEE ICDM, Pisa, Italy, 2008, pp. 413–422.",
        "[10] B. Paczyński, \"Gravitational microlensing by the galactic halo,\" Astrophys. J., vol. 304, pp. 1–5, May 1986.",
        "[11] K. C. Sahu et al., \"An isolated stellar-mass black hole detected through astrometric microlensing,\" Astrophys. J., vol. 933, 83, 2022.",
        "[12] H. Rein and S.-F. Liu, \"REBOUND: An open-source multi-purpose N-body code,\" Astron. Astrophys., vol. 537, A128, 2012.",
        "[13] H. Rein and D. S. Spiegel, \"IAS15: A fast, adaptive, high-order integrator,\" Mon. Not. R. Astron. Soc., vol. 446, pp. 1424–1437, 2015.",
        "[14] P. M. Cincotta and C. Simó, \"Simple tools to study global dynamics (MEGNO),\" Astron. Astrophys. Suppl. Ser., vol. 147, pp. 205–228, 2000.",
    ]
    for col_idx, rlist in enumerate([refs_left, refs_right]):
        x = Inches(0.50) + col_idx * Inches(6.35)
        tb = s24.shapes.add_textbox(x, Inches(1.80), Inches(5.98), Inches(4.70))
        tf = tb.text_frame
        tf.word_wrap = True
        tf.margin_top = Emu(15000)
        tf.margin_bottom = Emu(15000)
        for i, ref in enumerate(rlist):
            p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
            p.space_after = Pt(4.5)
            p.line_spacing = 1.06
            r = p.add_run()
            r.text = ref
            set_run_font(r, 9.2, color=TEXT_DARK)

    # -----------------------------------------------------------------------
    # SLIDE 25: Thank You & Discussion (Centered inside y = 1.80"–6.40")
    # -----------------------------------------------------------------------
    s25 = prs.slides.add_slide(content_layout)
    for shp in list(s25.shapes):
        if shp.is_placeholder:
            s25.shapes._spTree.remove(shp._element)

    add_textbox(
        s25, Inches(1.00), Inches(1.85), Inches(11.333), Inches(0.95),
        text="Thank You", size_pt=38, bold=True, color=JECRC_RED,
        align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE
    )
    add_textbox(
        s25, Inches(1.00), Inches(2.82), Inches(11.333), Inches(0.55),
        text="Questions & Discussion", size_pt=20, bold=True, color=NAVY_DARK,
        align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE
    )
    add_textbox(
        s25, Inches(1.50), Inches(3.40), Inches(10.333), Inches(0.45),
        text="COSMOHUNT: THE COSMIC SEISMOMETER",
        size_pt=13.5, bold=True, color=TEXT_MUTED,
        align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE
    )

    add_card(s25, Inches(1.85), Inches(4.05), Inches(4.35), Inches(2.25), fill=CARD_BG, border=BORDER_GRAY)
    add_textbox(s25, Inches(2.00), Inches(4.18), Inches(4.05), Inches(0.40),
                text="Presented By", size_pt=13, bold=True, color=JECRC_RED, align=PP_ALIGN.CENTER)
    add_textbox(s25, Inches(2.00), Inches(4.65), Inches(4.05), Inches(1.45),
                text=f"Gagnesh\nReg. No.: {reg_no}\nB.Tech. CSE (VII Semester)",
                size_pt=12.5, bold=True, color=NAVY_DARK, align=PP_ALIGN.CENTER)

    add_card(s25, Inches(7.13), Inches(4.05), Inches(4.35), Inches(2.25), fill=CARD_RED_BG, border=JECRC_RED)
    add_textbox(s25, Inches(7.28), Inches(4.18), Inches(4.05), Inches(0.40),
                text="Under the Guidance of", size_pt=13, bold=True, color=JECRC_RED, align=PP_ALIGN.CENTER)
    add_textbox(s25, Inches(7.28), Inches(4.65), Inches(4.05), Inches(1.45),
                text=f"{guide_name}\n{guide_desig}\nDept. of CSE, JECRC University",
                size_pt=12.5, bold=True, color=NAVY_DARK, align=PP_ALIGN.CENTER)

    # Remove the 2 original template sample slides (index 1: sample Contents, index 2: Guidelines)
    for idx_to_drop in [2, 1]:
        rId = prs.slides._sldIdLst[idx_to_drop].rId
        prs.part.drop_rel(rId)
        del prs.slides._sldIdLst[idx_to_drop]

    assert len(prs.slides) == 25, f"Expected 25 slides, got {len(prs.slides)}"
    output_path.parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(output_path))
    print(f"SUCCESS: Generated {output_path} ({len(prs.slides)} slides, Times New Roman)")


def main():
    parser = argparse.ArgumentParser(description="Build CosmoHunt JECRC Major Project PPTX")
    parser.add_argument("--reg-no", default="[REGISTRATION_NO]", help="Student Registration Number")
    parser.add_argument("--guide-name", default="[GUIDE_NAME]", help="Project Guide Name")
    parser.add_argument("--guide-desig", default="[GUIDE_DESIGNATION]", help="Project Guide Designation")
    parser.add_argument("--output", default="CosmoHunt_Major_Project_Presentation.pptx", help="Output PPTX path")
    args = parser.parse_args()

    repo_root = Path(__file__).resolve().parent
    if repo_root.name == "scripts":
        repo_root = repo_root.parent

    out_path = Path(args.output)
    if not out_path.is_absolute():
        out_path = repo_root / out_path

    build_presentation(
        repo_root=repo_root,
        output_path=out_path,
        reg_no=args.reg_no,
        guide_name=args.guide_name,
        guide_desig=args.guide_desig,
    )


if __name__ == "__main__":
    main()
