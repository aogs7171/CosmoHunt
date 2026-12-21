"""Master report builder producing CosmoHunt_Major_Project_Report.docx.

Uses a two-pass assembly:
1. Pass 1 computes vertical layout heights across Chapters 1-6, References, and Appendices
   to populate exact Table of Contents, List of Tables, and List of Figures page numbers.
2. Pass 2 builds the final A4 .docx with 3 sections:
   - Section 0: Unnumbered Cover Page
   - Section 1: Front Matter (lowercase Roman i, ii, iii...)
   - Section 2: Main Body Chapters 1-6, References, Appendices (Arabic 1, 2, 3...)
"""

from __future__ import annotations

import sys
from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION

sys.path.insert(0, str(Path(__file__).resolve().parent))

from report_sections.styles_and_xml import (
    ROOT_DIR,
    PageTracker,
    configure_a4_margins,
    enable_update_fields_on_open,
    set_section_page_numbering,
    setup_base_styles,
)
from report_sections.front_matter import build_cover_page, build_front_matter
from report_sections.ch1 import build_chapter_1
from report_sections.ch2 import build_chapter_2
from report_sections.ch3 import build_chapter_3
from report_sections.ch4 import build_chapter_4
from report_sections.ch5 import build_chapter_5
from report_sections.ch6 import build_chapter_6
from report_sections.references import build_references
from report_sections.appendices import build_appendices


def _build_body(doc: Document, tracker: PageTracker) -> None:
    tracker.reset_for_body()
    build_chapter_1(doc, tracker)
    build_chapter_2(doc, tracker)
    build_chapter_3(doc, tracker)
    build_chapter_4(doc, tracker)
    build_chapter_5(doc, tracker)
    build_chapter_6(doc, tracker)
    build_references(doc, tracker)
    build_appendices(doc, tracker)


def build_report(output_path: Path) -> None:
    # Pass 1: Measure body structure & collect TOC/LOT/LOF page numbers
    dry_doc = Document()
    setup_base_styles(dry_doc)
    pass1_tracker = PageTracker()
    _build_body(dry_doc, pass1_tracker)

    # Pass 2: Build complete publication-grade document
    doc = Document()
    setup_base_styles(doc)
    enable_update_fields_on_open(doc)

    # Section 0: Cover Page (unnumbered)
    sec_cover = doc.sections[0]
    configure_a4_margins(sec_cover)
    set_section_page_numbering(sec_cover, fmt="lowerRoman", start=1, show_number=False)
    build_cover_page(doc)

    # Section 1: Front Matter (Roman i, ii, iii...)
    sec_front = doc.add_section(WD_SECTION.NEW_PAGE)
    configure_a4_margins(sec_front)
    set_section_page_numbering(sec_front, fmt="lowerRoman", start=1, show_number=True)
    build_front_matter(doc, pass1_tracker)

    # Section 2: Main Body (Arabic 1, 2, 3...)
    sec_body = doc.add_section(WD_SECTION.NEW_PAGE)
    configure_a4_margins(sec_body)
    set_section_page_numbering(sec_body, fmt="decimal", start=1, show_number=True)
    pass2_tracker = PageTracker()
    _build_body(doc, pass2_tracker)

    doc.save(str(output_path))

    # Print verification diagnostics
    front_pages = 1 + 9  # Cover + i..ix/x (approx)
    body_pages = pass2_tracker.page_num
    total_est = front_pages + body_pages
    print(f"Generated: {output_path} ({output_path.stat().st_size / 1024:.1f} KB)")
    print(f"Estimated Body Pages (Arabic): {body_pages}")
    print(f"Estimated Total Pages (incl. Cover + Roman Front Matter): ~{total_est}")
    print(f"TOC entries: {len(pass2_tracker.toc_entries)}, Tables: {len(pass2_tracker.lot_entries)}, Figures: {len(pass2_tracker.lof_entries)}")
    print(f"Inline images in package: {len(doc.inline_shapes)}")


if __name__ == "__main__":
    out_file = ROOT_DIR / "CosmoHunt_Major_Project_Report.docx"
    build_report(out_file)
