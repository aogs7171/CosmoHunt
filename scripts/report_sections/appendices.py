"""Appendices A, B, and C."""

from pathlib import Path
from docx import Document
from .styles_and_xml import (
    ROOT_DIR,
    PageTracker,
    add_body,
    add_bullet,
    add_chapter_title,
    add_code_box,
    add_h1,
    add_h2,
    add_numbered_item,
    add_styled_table,
)


def _read_lines(rel_path: str, start: int, end: int) -> str:
    lines = (ROOT_DIR / rel_path).read_text().splitlines()
    return "\n".join(lines[start - 1 : end])


def build_appendices(doc: Document, tracker: PageTracker) -> None:
    add_chapter_title(doc, tracker, "APPENDICES", page_break=True, toc_label="APPENDICES")

    # ------------------------------------------------------------------
    # Appendix A: User Manual
    # ------------------------------------------------------------------
    add_h1(doc, tracker, "Appendix A: User Manual")
    add_body(
        doc, tracker,
        "This user manual provides step-by-step instructions for installing, starting, and operating CosmoHunt "
        "on a local macOS or Linux workstation based on backend/requirements.txt, frontend/package.json, and start_demo.sh."
    )

    add_h2(doc, tracker, "A.1 Installation and Environment Setup")
    add_numbered_item(
        doc, tracker, "1.", "Backend Python Virtual Environment: ",
        "From the repository root, create a virtual environment and install backend dependencies: "
        "python3 -m venv .venv && .venv/bin/pip install -r backend/requirements.txt. "
        "Optionally regenerate the curated JSON datasets with .venv/bin/python backend/seed_data.py."
    )
    add_numbered_item(
        doc, tracker, "2.", "Optional Gemini API Configuration: ",
        "Create backend/.env containing GEMINI_API_KEY=<your_key>. Leaving this variable blank or running offline "
        "automatically activates the deterministic offline fallback engine in Stage 5 and /api/chat."
    )
    add_numbered_item(
        doc, tracker, "3.", "Frontend Node.js Dependencies: ",
        "Install React, Three.js, and Plotly dependencies via cd frontend && npm install."
    )

    add_h2(doc, tracker, "A.2 Starting the Platform")
    add_body(
        doc, tracker,
        "Execute ./start_demo.sh from the project root to launch Uvicorn (http://127.0.0.1:8000) and Vite "
        "(http://localhost:5173) concurrently and open the Mission Control dashboard in Google Chrome. "
        "Alternatively, launch each service manually in separate terminals: "
        "(Terminal 1) cd backend && ../.venv/bin/uvicorn main:app --host 127.0.0.1 --port 8000; "
        "(Terminal 2) cd frontend && npm run dev -- --port 5173. Interactive OpenAPI documentation is available at "
        "http://127.0.0.1:8000/docs."
    )

    add_h2(doc, tracker, "A.3 Operating the Observatory Dashboard")
    add_bullet(doc, tracker, "Target Selection & Progressive Execution: ",
               "Choose one of the five benchmark cases from the header dropdown and click 'Run Full 6-Stage Pipeline' to reveal Stages 1–6 sequentially.")
    add_bullet(doc, tracker, "Execution Dossiers & Timelapses: ",
               "Click any Stage 1–6 card to inspect Substituted Physics Calculations, Discarded Artifacts, Plain-English Explainers, and the Stage 4 REBOUND MEGNO/Eccentricity timelapse.")
    add_bullet(doc, tracker, "3D WebGL Digital Twin & Rogue Injector: ",
               "Rotate/zoom the center Three.js canvas, click 'Telescope Line-of-Sight' to inspect edge-on transit geometry, adjust Mass Multiplier or Eccentricity sliders, toggle the 2:1 MMR perturber, or inject up to three custom rogue planets.")
    add_bullet(doc, tracker, "AI Mission Copilot & Discovery Report: ",
               "Click 'Ask CosmoHunt AI' for grounded Q&A or 'View Final Discovery Report' to open the printable PDF discovery dossier.")

    add_h2(doc, tracker, "A.4 Demonstration Cautions")
    add_body(
        doc, tracker,
        "During academic evaluations, note that all five telemetry curves in backend/data/ are deterministic pre-seeded "
        "benchmark payloads rather than live MAST FITS downloads, and never expose backend/.env secrets on screen."
    )

    # ------------------------------------------------------------------
    # Appendix B: Screenshot Manifest
    # ------------------------------------------------------------------
    add_h1(doc, tracker, "Appendix B: Screenshot Manifest")
    add_body(
        doc, tracker,
        "Table B.1 catalogs all six full-resolution interface captures stored in docs/screenshots/ and presented in Section 5.3."
    )
    add_styled_table(
        doc, tracker,
        caption="Table B.1: Manifest of verified UI screenshots in docs/screenshots/",
        headers=["Figure #", "Filename", "Active Case / Target", "Verified UI & Telemetry Elements"],
        rows=[
            ["Figure 5.1", "01_dashboard_overview.png", "CASE_1_VALIDATED (TOI-270)",
             "All 6 stage badges PASS/COMPLETE/READY, BLS 3.3628 d, 3 concentric 3D orbits, MEGNO ⟨Y⟩ = 2.00 STABLE"],
            ["Figure 5.2", "02_guardrail_reject.png", "CASE_2_GUARDRAIL_REJECT (TIC-99812041)",
             "Stage 3 Execution Dossier open showing ρ_p = 48.49 g/cm³ FAIL, Stage 3 REJECT, Stage 4 SKIPPED"],
            ["Figure 5.3", "03_stage4_rebound_megno.png", "CASE_1_VALIDATED (TOI-270)",
             "Stage 4 Execution Dossier open with dual-axis Plotly MEGNO ⟨Y(500)⟩ = 1.968 & eccentricity timelapse"],
            ["Figure 5.4", "04_microlensing_bh.png", "CASE_4_MICROLENSING_BH (OGLE-2026-BLG-0412)",
             "Symmetric 4.8× upward Paczyński microlensing curve preserved intact in detrended Plotly chart"],
            ["Figure 5.5", "05_rogue_injection_3d.png", "CASE_3_HIDDEN_BODY_GALACTIC (TIC-402710280)",
             "Stage 5 live Gemini synthesis (3857.2 ms), custom Rogue-1 (500 M⊕ @ 0.10 AU, 0°) dashed orbit in 3D"],
            ["Figure 5.6", "06_executive_report_and_chat.png", "CASE_3_HIDDEN_BODY_GALACTIC (TIC-402710280)",
             "Ask CosmoHunt AI Mission Copilot drawer answering anti-hallucination & MEGNO questions cleanly"],
        ],
        col_widths_in=[0.80, 1.55, 1.45, 1.97],
        font_pt=8.3,
    )

    # ------------------------------------------------------------------
    # Appendix C: Key Source Code Listings
    # ------------------------------------------------------------------
    add_h1(doc, tracker, "Appendix C: Key Source Code Listings")
    add_body(
        doc, tracker,
        "The following excerpts are reproduced verbatim from backend/pipeline.py and backend/main.py so evaluators "
        "can audit the exact mathematical thresholds, REBOUND integration loop, and WebSocket perturbation handler."
    )

    c1 = _read_lines("backend/pipeline.py", 49, 80)
    add_code_box(doc, tracker, "C.1 Stage 1 Sigma-Clipped Savitzky-Golay Detrending (backend/pipeline.py)", c1)

    c2 = _read_lines("backend/pipeline.py", 248, 299)
    add_code_box(doc, tracker, "C.2 Stage 3 Deterministic Astropy Physics Guardrails (backend/pipeline.py)", c2)

    c3 = _read_lines("backend/pipeline.py", 360, 407)
    add_code_box(doc, tracker, "C.3 Stage 4 REBOUND IAS15 500-Orbit MEGNO & Timelapse (backend/pipeline.py)", c3)

    c4 = _read_lines("backend/main.py", 206, 232)
    add_code_box(doc, tracker, "C.4 Live WebSocket /ws/sandbox Perturbation Handler (backend/main.py)", c4)
