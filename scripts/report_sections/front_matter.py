"""Front Matter: Cover Page, Declaration, Certificate, Acknowledgement, Abstract, TOC, LOT, LOF, LOA."""

from typing import List, Tuple
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Inches, Pt, RGBColor
from .styles_and_xml import (
    DIAGRAMS_DIR,
    PageTracker,
    add_dot_leader_line,
    add_field_run,
    add_styled_table,
    set_run_font,
)

PROJECT_TITLE = (
    "COSMOHUNT: THE COSMIC SEISMOMETER — A NEURO-SYMBOLIC ASTROPHYSICAL "
    "ANOMALY DISCOVERY, N-BODY DYNAMICAL FORENSICS, AND ABDUCTIVE SYNTHESIS PLATFORM"
)
STUDENT_NAME = "Gagnesh"
REG_NO = "[REGISTRATION_NO]"
GUIDE_NAME = "[GUIDE_NAME]"
GUIDE_DESIGNATION = "[GUIDE_DESIGNATION]"
SESSION_STR = "2026–27"


def _add_centered_line(doc: Document, text: str, size_pt: float = 12.0, bold: bool = False,
                       italic: bool = False, space_before: float = 0.0, space_after: float = 4.0,
                       line_spacing: float = 1.2) -> None:
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(space_before)
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = line_spacing
    r = p.add_run(text)
    set_run_font(r, "Times New Roman", size_pt, bold=bold, italic=italic)


def _add_front_heading(doc: Document, title: str, space_after: float = 18.0, italic: bool = False, page_break: bool = False) -> None:
    p = doc.add_paragraph()
    if page_break:
        p.paragraph_format.page_break_before = True
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = 1.15
    p.paragraph_format.keep_with_next = True
    r = p.add_run(title)
    set_run_font(r, "Times New Roman", 16.0, bold=True, italic=italic)


def _add_front_body(doc: Document, text: str, italic: bool = False, space_after: float = 10.0) -> None:
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = 1.5
    r = p.add_run(text)
    set_run_font(r, "Times New Roman", 12.0, bold=False, italic=italic)


def build_cover_page(doc: Document) -> None:
    """Section 0: Unnumbered Cover Page."""
    _add_centered_line(doc, "MAJOR PROJECT REPORT", size_pt=16.0, bold=True, space_before=12.0, space_after=8.0)
    _add_centered_line(doc, "on", size_pt=12.0, italic=True, space_after=10.0)
    _add_centered_line(doc, f"“{PROJECT_TITLE}”", size_pt=15.0, bold=True, space_after=16.0, line_spacing=1.3)
    _add_centered_line(
        doc,
        "Submitted in partial fulfillment of the requirements for the award of the degree of",
        size_pt=12.0, italic=True, space_after=8.0
    )
    _add_centered_line(doc, "BACHELOR OF TECHNOLOGY", size_pt=14.0, bold=True, space_after=4.0)
    _add_centered_line(doc, "in", size_pt=12.0, italic=True, space_after=4.0)
    _add_centered_line(doc, "COMPUTER SCIENCE AND ENGINEERING", size_pt=14.0, bold=True, space_after=18.0)

    logo_path = DIAGRAMS_DIR / "jecrc_logo.png"
    if logo_path.exists():
        p_logo = doc.add_paragraph()
        p_logo.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_logo.paragraph_format.space_before = Pt(6)
        p_logo.paragraph_format.space_after = Pt(18)
        p_logo.add_run().add_picture(str(logo_path), width=Inches(2.35))

    _add_centered_line(doc, "Submitted By:", size_pt=12.0, space_after=4.0)
    _add_centered_line(doc, f"{STUDENT_NAME} ({REG_NO})", size_pt=13.0, bold=True, space_after=16.0)

    _add_centered_line(doc, "Under the Supervision of", size_pt=12.0, space_after=4.0)
    _add_centered_line(doc, GUIDE_NAME, size_pt=13.0, bold=True, space_after=2.0)
    _add_centered_line(doc, GUIDE_DESIGNATION, size_pt=12.0, bold=True, space_after=22.0)

    _add_centered_line(doc, "Department of Computer Science and Engineering", size_pt=13.0, bold=True, space_after=4.0)
    _add_centered_line(doc, "JECRC University, Jaipur", size_pt=13.0, bold=True, space_after=6.0)
    _add_centered_line(doc, f"VII Semester | Session: {SESSION_STR}", size_pt=12.0, bold=True, space_after=0.0)


def build_front_matter(doc: Document, body_tracker: PageTracker) -> None:
    """Section 1: Declaration (i) through List of Abbreviations (ix–x) in lowercase Roman numerals."""
    # Page i: DECLARATION
    _add_front_heading(doc, "DECLARATION", space_after=18.0)
    p_decl = doc.add_paragraph()
    p_decl.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p_decl.paragraph_format.line_spacing = 1.5
    p_decl.paragraph_format.space_after = Pt(28)
    for txt, b in [
        ("I, ", False), (STUDENT_NAME, True),
        (" (Registration No. ", False), (REG_NO, True),
        ("), hereby certify that the major project work embodied in this report entitled ", False),
        (f"“{PROJECT_TITLE}”", True),
        (" is my own bonafide work carried out under the supervision of ", False),
        (f"{GUIDE_NAME} ({GUIDE_DESIGNATION})", True),
        (" in the Department of Computer Science & Engineering, ", False),
        ("JECRC University, Jaipur", True),
        (". The work presented in this report is original and has not been submitted earlier, as a whole or in part, "
         "for the award of any other degree or diploma at JECRC University or any other institution or university in India or abroad.", False),
    ]:
        r = p_decl.add_run(txt)
        set_run_font(r, "Times New Roman", 12.0, bold=b)

    for ln, b in [("Date:", False), ("Place: Jaipur", False)]:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.space_after = Pt(6)
        r = p.add_run(ln)
        set_run_font(r, "Times New Roman", 12.0, bold=b)

    for ln, b, sb in [
        ("Signature of Student", False, 28.0),
        (STUDENT_NAME, True, 2.0),
        (f"(Reg. No. {REG_NO})", False, 2.0),
        ("Counter Signature", False, 34.0),
        ("Guide", True, 2.0),
        (GUIDE_NAME, False, 2.0),
    ]:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        p.paragraph_format.space_before = Pt(sb)
        p.paragraph_format.space_after = Pt(2)
        r = p.add_run(ln)
        set_run_font(r, "Times New Roman", 12.0, bold=b)

    # Page ii: CERTIFICATE
    _add_front_heading(doc, "CERTIFICATE", space_after=18.0, page_break=True)
    p_cert = doc.add_paragraph()
    p_cert.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p_cert.paragraph_format.line_spacing = 1.5
    p_cert.paragraph_format.space_after = Pt(36)
    for txt, b in [
        ("This is to certify that the Major Project titled ", False),
        (f"“{PROJECT_TITLE}”", True),
        (" has been successfully completed by ", False),
        (f"{STUDENT_NAME} (Reg. No. {REG_NO})", True),
        (" under my supervision and guidance during the VII Semester of Bachelor of Technology in Computer Science "
         "and Engineering, JECRC University, Jaipur, in the academic session ", False),
        (f"{SESSION_STR}.", True),
    ]:
        r = p_cert.add_run(txt)
        set_run_font(r, "Times New Roman", 12.0, bold=b)

    for block in [
        ["(Project Guide Signature)", f"Name: {GUIDE_NAME}", f"Designation: {GUIDE_DESIGNATION}"],
        ["(HOD Signature)", "Head, Department of CSE", "JECRC University, Jaipur"],
        ["(Dean Signature)", "Dean, School of Engineering", "JECRC University, Jaipur"],
    ]:
        for idx, line in enumerate(block):
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.space_before = Pt(28.0 if idx == 0 else 2.0)
            p.paragraph_format.space_after = Pt(2.0)
            r = p.add_run(line)
            set_run_font(r, "Times New Roman", 12.0, bold=(idx == 0))

    # Page iii: ACKNOWLEDGEMENT
    _add_front_heading(doc, "ACKNOWLEDGEMENT", space_after=18.0, page_break=True)
    _add_front_body(
        doc,
        f"I would like to express my sincere gratitude to my project guide, {GUIDE_NAME} ({GUIDE_DESIGNATION}), "
        "Department of Computer Science and Engineering, JECRC University, Jaipur, for valuable guidance, "
        "constructive technical critique, and encouragement throughout the conceptualization, implementation, and "
        "verification of CosmoHunt."
    )
    _add_front_body(
        doc,
        "I am deeply grateful to the Head of the Department of Computer Science and Engineering, the Dean of the "
        "School of Engineering, and the administration of JECRC University, Jaipur, for providing the academic "
        "framework, computational environment, and project mentorship that made this interdisciplinary engineering "
        "work possible."
    )
    _add_front_body(
        doc,
        "This platform builds upon open-source scientific computing and web ecosystems. I gratefully acknowledge the "
        "maintainers of FastAPI, Astropy, REBOUND, NumPy, SciPy, scikit-learn, React, Three.js, React Three Fiber, "
        "and Plotly.js, as well as the open astrophysical mission teams behind TESS, Kepler/K2, OGLE, Gaia DR3, and "
        "the NASA Exoplanet Archive."
    )
    _add_front_body(
        doc,
        "Finally, I thank my family, classmates, and peers for their steady encouragement, thoughtful discussions, "
        "and support throughout the VII Semester."
    )
    for ln in [STUDENT_NAME, f"Reg. No.: {REG_NO}", "B.Tech. (CSE), VII Semester", "JECRC University, Jaipur"]:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        p.paragraph_format.space_before = Pt(20.0 if ln == STUDENT_NAME else 2.0)
        p.paragraph_format.space_after = Pt(2.0)
        r = p.add_run(ln)
        set_run_font(r, "Times New Roman", 12.0, bold=(ln == STUDENT_NAME))

    # Page iv: ABSTRACT (Heading TNR 16pt Bold+Italic, 24pt space after; body 175-195 words TNR 12pt Italic Justified)
    _add_front_heading(doc, "ABSTRACT", space_after=24.0, italic=True, page_break=True)
    abstract_text = (
        "Conventional exoplanet pipelines operate as single-purpose transit filters, discarding anomalous light "
        "curves and missing gravitational microlensing events or unseen resonant companions while risking language "
        "model hallucinations on isolated noise. This project presents CosmoHunt: The Cosmic Seismometer, a "
        "neuro-symbolic six-stage astrophysical discovery, N-body dynamical forensics, and abductive synthesis "
        "platform built with FastAPI, Astropy, scikit-learn, REBOUND (IAS15), React 19, Plotly.js, and Three.js "
        "WebGL. Across five curated benchmark targets and a Cold Case Anomaly Vault, Stage 1 executes "
        "sigma-clipped Savitzky-Golay detrending with a < 0.05 px centroid guard, while Stage 2 runs parallel "
        "Mixture-of-Experts triage spanning BoxLeastSquares transits, upward Paczyński microlensing peaks, "
        "IsolationForest outliers, and Transit Timing Variations. Stage 3 enforces deterministic Astropy Roche "
        "limit, Hill sphere, and bulk density (< 25 g/cm³) guardrails paired with a four-branch Failure Autopsy "
        "Router and Layer 0 residual subtraction blueprint. Validated and escalated systems undergo two-tier "
        "500-orbit REBOUND IAS15 MEGNO integration in Stage 4 and reproducibility-gated (≥ 3 sectors) Gemini "
        "synthesis with offline fallback in Stage 5, driving an interactive WebSocket 3D Digital Twin in Stage 6. "
        "Empirical FastAPI TestClient verification and Vite bundling confirmed sub-300 ms physics execution and "
        "live 3D rogue-body chaos responses."
    )
    wc = len(abstract_text.split())
    assert 175 <= wc <= 195, f"Abstract word count {wc} outside 175-195 range!"
    _add_front_body(doc, abstract_text, italic=True, space_after=14.0)

    p_kw = doc.add_paragraph()
    p_kw.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p_kw.paragraph_format.line_spacing = 1.5
    rk1 = p_kw.add_run("Keywords: ")
    set_run_font(rk1, "Times New Roman", 12.0, bold=True, italic=True)
    rk2 = p_kw.add_run(
        "Cosmic Seismometer, Neuro-Symbolic Astrophysics, BoxLeastSquares, REBOUND IAS15, MEGNO Chaos Indicator, "
        "Failure Autopsy Router, Abductive AI Grounding, Three.js WebGL Digital Twin."
    )
    set_run_font(rk2, "Times New Roman", 12.0, bold=False, italic=True)

    # Pages v–vi: TABLE OF CONTENTS (starts at Roman page v = 5)
    # i=Declaration, ii=Certificate, iii=Acknowledgement, iv=Abstract, v-vi=TOC, vii=LOT, viii=LOF, ix=LOA
    lot_start = 7
    lof_start = 8
    loa_start = 9

    def to_roman(n: int) -> str:
        vals = [(10, "x"), (9, "ix"), (5, "v"), (4, "iv"), (1, "i")]
        res = []
        for v, sym in vals:
            while n >= v:
                res.append(sym)
                n -= v
        return "".join(res)

    _add_front_heading(doc, "TABLE OF CONTENTS", space_after=10.0, page_break=True)
    front_toc = [
        ("DECLARATION", "i"),
        ("CERTIFICATE", "ii"),
        ("ACKNOWLEDGEMENT", "iii"),
        ("ABSTRACT", "iv"),
        ("TABLE OF CONTENTS", "v"),
        ("LIST OF TABLES", to_roman(lot_start)),
        ("LIST OF FIGURES", to_roman(lof_start)),
        ("LIST OF ABBREVIATIONS", to_roman(loa_start)),
    ]
    for lbl, pg in front_toc:
        add_dot_leader_line(doc, lbl, pg, indent_in=0.0, bold=True, font_pt=10.5)

    for lvl, title, pg in body_tracker.toc_entries:
        indent = 0.0 if lvl == 1 else (0.22 if lvl == 2 else 0.44)
        is_b = (lvl == 1)
        sz = 10.5 if lvl <= 2 else 10.0
        add_dot_leader_line(doc, title, str(pg), indent_in=indent, bold=is_b, font_pt=sz)

    # LIST OF TABLES
    _add_front_heading(doc, "LIST OF TABLES", space_after=12.0, page_break=True)
    for cap, pg in body_tracker.lot_entries:
        add_dot_leader_line(doc, cap, str(pg), indent_in=0.0, bold=False, font_pt=10.0)

    # LIST OF FIGURES
    _add_front_heading(doc, "LIST OF FIGURES", space_after=12.0, page_break=True)
    for cap, pg in body_tracker.lof_entries:
        add_dot_leader_line(doc, cap, str(pg), indent_in=0.0, bold=False, font_pt=10.0)

    # LIST OF ABBREVIATIONS
    _add_front_heading(doc, "LIST OF ABBREVIATIONS", space_after=14.0, page_break=True)
    abbr_rows = [
        ["API", "Application Programming Interface", "MAD", "Median Absolute Deviation"],
        ["ASGI", "Asynchronous Server Gateway Interface", "MAST", "Mikulski Archive for Space Telescopes"],
        ["AU", "Astronomical Unit (≈ 1.496 × 10¹¹ m)", "MCMC", "Markov Chain Monte Carlo"],
        ["BEB", "Background Eclipsing Binary", "MEGNO", "Mean Exponential Growth factor of Nearby Orbits"],
        ["BLS", "Box Least Squares", "MMR", "Mean Motion Resonance"],
        ["CBV", "Cotrending Basis Vector", "MoE", "Mixture of Experts"],
        ["CORS", "Cross-Origin Resource Sharing", "NFPP", "Nearby False Positive Probability"],
        ["DFD", "Data Flow Diagram", "OGLE", "Optical Gravitational Lensing Experiment"],
        ["DR3", "Data Release 3 (ESA Gaia)", "PSPL", "Point-Source Point-Lens"],
        ["EB", "Eclipsing Binary", "RAG", "Retrieval-Augmented Generation"],
        ["ERD", "Entity-Relationship Diagram", "REST", "Representational State Transfer"],
        ["FITS", "Flexible Image Transport System", "RUWE", "Renormalised Unit Weight Error"],
        ["FPP", "False Positive Probability", "RV", "Radial Velocity"],
        ["HEALPix", "Hierarchical Equal Area isoLatitude Pixelation", "SG", "Savitzky-Golay (Filter)"],
        ["HTTP", "Hypertext Transfer Protocol", "SNR", "Signal-to-Noise Ratio"],
        ["IAS15", "15th-Order Adaptive Gauss-Radau Integrator", "TAP", "Table Access Protocol"],
        ["IEEE", "Institute of Electrical and Electronics Engineers", "TESS", "Transiting Exoplanet Survey Satellite"],
        ["JSON", "JavaScript Object Notation", "TLS", "Transit Least Squares"],
        ["JWST", "James Webb Space Telescope", "TTV", "Transit Timing Variation"],
        ["LLM", "Large Language Model", "WAL", "Write-Ahead Logging (SQLite)"],
        ["LOF / LOT", "List of Figures / List of Tables", "WebGL", "Web Graphics Library"],
    ]
    fake_tracker = PageTracker()
    add_styled_table(
        doc, fake_tracker,
        caption="Table 1.0: Standard astrophysical and software engineering abbreviations",
        headers=["Abbr.", "Full Expansion", "Abbr.", "Full Expansion"],
        rows=abbr_rows,
        col_widths_in=[0.78, 2.10, 0.78, 2.11],
        font_pt=8.8,
        register_lot=False,
    )
