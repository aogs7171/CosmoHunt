"""Chapter 6: Conclusion and Future Work."""

from docx import Document
from .styles_and_xml import (
    PageTracker,
    add_body,
    add_bullet,
    add_chapter_title,
    add_h1,
    add_styled_table,
)


def build_chapter_6(doc: Document, tracker: PageTracker) -> None:
    add_chapter_title(doc, tracker, "CHAPTER 6: CONCLUSION AND FUTURE WORK", page_break=True, toc_label="CHAPTER 6: CONCLUSION AND FUTURE WORK")

    add_h1(doc, tracker, "6.1 Summary")
    add_body(
        doc, tracker,
        "CosmoHunt: The Cosmic Seismometer successfully demonstrates a practical, neuro-symbolic Vertical Slice "
        "Reference Prototype for multi-phenomenon astrophysical anomaly discovery, N-body dynamical forensics, and "
        "abductive synthesis. By combining a React 19 + Three.js WebGL + Plotly.js client with a FastAPI ASGI backend, "
        "Astropy deterministic conservation laws, scikit-learn IsolationForest outlier scoring, and C-compiled REBOUND "
        "IAS15 N-body integrations, the platform executes a complete 6-stage pipeline in 68–299 ms locally (excluding "
        "external LLM network latency) and streams live 500-orbit gravitational perturbations over WebSocket in ≈ 167–191 ms."
    )
    add_body(
        doc, tracker,
        "Crucially, the system enforces a strict separation of duties between statistical/generative AI and deterministic "
        "celestial mechanics. Stage 3 Astropy guardrails immediately veto unphysical false positives such as TIC-99812041 "
        "(48.49 g/cm³ bulk density) before wasting Stage 4 N-body cycles; Stage 1's sigma-clipped Savitzky-Golay filter "
        "and Stage 2's Amplified Stream preserve non-transit microlensing black-hole signatures such as OGLE-2026-BLG-0412 "
        "(A_max = 4.8×); CASE_3_HIDDEN_BODY_GALACTIC (TIC-402710280, 4.2-minute TTV) exemplifies the ESC_HIDDEN_BODY "
        "escalation workflow into Stage 4's 2:1 MMR solver; and Stage 5's Cold Case Anomaly Vault requires cross-system "
        "reproducibility across ≥ 3 sectors before unlocking Gemini abductive synthesis, with deterministic offline "
        "heuristics ensuring 100% resilience in air-gapped presentation environments."
    )

    add_h1(doc, tracker, "6.2 Key Achievements")
    add_body(
        doc, tracker,
        "Table 6.1 maps each of the eight engineering objectives established in Section 1.3 to its verified outcome, "
        "empirical evidence, and maturity status."
    )
    add_styled_table(
        doc, tracker,
        caption="Table 6.1: Mapping of project objectives (Section 1.3) to verified achievements",
        headers=["Obj #", "Objective Summary", "Status & Empirical Evidence"],
        rows=[
            ["1", "Signal Ingestion & Sigma-Clipped Detrending (Stage 1 & Layer 0 Context)",
             "Verified (S1) / Planned (Layer 0). Degree-3 Savitzky-Golay with 3-MAD masking & < 0.05 px centroid guard executes in 0.45–3.19 ms."],
            ["2", "Mixture-of-Experts Parallel Triage (Stage 2)",
             "Verified. Parallel BLS, upward spike (Z > 6.5σ), IsolationForest, and TTV (O − C) monitor separate transits, microlensing, & TTVs in 62–82 ms."],
            ["3", "Deterministic Guardrails & 4-Branch Failure Autopsy Design (Stage 3)",
             "Verified (Guardrails) / Planned (4-Branch Router). Rejects TIC-99812041 (48.49 g/cm³) in 0.24 ms; 4-branch Autopsy Router fully specified."],
            ["4", "Two-Tier Hybrid Dynamics & MEGNO Simulation (Stage 4)",
             "Verified. Integrates 500 orbits with 25 timelapse samples in 88–282 ms paired with 10⁵-yr MC baselines; stabilizes TIC-402710280 ⟨Y⟩ 5.6 → 1.941."],
            ["5", "8D Vector Vault & Reproducibility-Gated Synthesis (Stage 5)",
             "Verified (Vault + Offline) / Implemented (Gemini) / Planned (8D cosine ≥ 0.85). ≥ 3 Galactic Sector 7 match gate verified; Copilot tested."],
            ["6", "3D WebGL Digital Twin & Live WebSocket Sandbox (Stage 6)",
             "Verified. Three.js orbital twin, Plotly phase-folded sync, and /ws/sandbox supporting up to 3 custom rogue bodies verified (≈ 167–191 ms)."],
            ["7", "Explainability & Non-Physics Evaluator Accessibility",
             "Verified. Progressive zero-spoiler reveal, clickable Stage Execution Dossiers, InfoTooltips, and Executive Discovery Report modal (Figures 5.1–5.6)."],
            ["8", "Honest Multi-Tier Verification & Architectural Blueprinting",
             "Verified. TestClient, WebSocket, Vite build, and 7 open defects (Table 5.4) documented transparently alongside v1.0/v2.0 roadmaps."],
        ],
        col_widths_in=[0.48, 1.95, 3.34],
        font_pt=8.5,
    )

    add_h1(doc, tracker, "6.3 Limitations")
    add_body(
        doc, tracker,
        "In accordance with honest engineering evaluation, four current prototype limitations are acknowledged:"
    )
    add_bullet(
        doc, tracker, "Simulated Benchmark Light Curves & Restricted BLS Search Window: ",
        "The five active targets rely on deterministic synthetic telemetry generated by backend/seed_data.py rather than "
        "live FITS downloads from NASA MAST, and Stage 2 BoxLeastSquares currently scans a targeted ±20% window around "
        "the candidate period rather than performing an unguided blind multi-sector periodogram sweep."
    )
    add_bullet(
        doc, tracker, "JSON Persistence vs. Planned SQLite WAL Sky Memory: ",
        "Curated target payloads and the five-entry Anomaly Vault are stored as flat JSON files rather than the "
        "six-table SQLite WAL database (sky_memory.db) designed for Layer 0 TAP cone searches and 8D vector clustering."
    )
    add_bullet(
        doc, tracker, "Unwired v2.0 Photometric Vetting & Autopsy Extensions: ",
        "Gaia DR3 RUWE flux dilution de-blending (δ_obs = δ_true / (1 + D)), odd-even transit symmetry (σ_OE), V-vs-U "
        "shape ratio (τ/T), TLS/batman/emcee MCMC posterior sampling, and the explicit 4-branch Failure Autopsy function "
        "remain specified in the engineering manual rather than wired into backend/pipeline.py."
    )
    add_bullet(
        doc, tracker, "Single-File Frontend & Minor Backend Defect Items: ",
        "Frontend UI logic is concentrated inside a 2,250-line App.jsx component (≈ 1.77 MB gzipped bundle), and minor "
        "code defects (D-01 through D-07 in Table 5.4, including model ID alignment and chat MEGNO key lookup) remain open."
    )

    add_h1(doc, tracker, "6.4 Future Scope")
    add_body(
        doc, tracker,
        "Drawing directly from the CosmoHunt v1.0 Baseline Specification and v2.0 Practical Engineering Manual, the "
        "future roadmap elevates the prototype into a continuous full-sky Cosmic Seismometer across seven concrete "
        "engineering deliverables (summarized in Table 6.2): (a) live NASA MAST / lightkurve FITS sector downloads, "
        "(b) limb-darkened Transit Least Squares (TLS) + batman forward modeling + emcee affine-invariant MCMC "
        "posterior corner plots, (c) deploying backend/catalog_watchdog.py with SQLite WAL (sky_memory.db), live NASA "
        "Exoplanet Archive (pscomppars) + Gaia DR3 TAP cone searches, and GET /api/watchdog/stream for real-time "
        "residual subtraction R(t) = F_obs(t) − F_pred(t), (d) wiring the full 4-branch run_failure_autopsy() router "
        "into backend/pipeline.py, (e) an inverse N-body TTV perturber mass and orbit solver (TTVFast / REBOUND), "
        "(f) ZTF / Vera C. Rubin LSST Kafka alert broker ingestion over HEALPix sky tiles paired with JWST "
        "NIRSpec/MIRI transmission spectroscopy exposure-time estimation, and (g) refactoring frontend/src/App.jsx into "
        "modular React components while resolving defects D-01 through D-07 (including aligning Stage 5 and Copilot on "
        "gemini-2.5-flash)."
    )
    add_styled_table(
        doc, tracker,
        caption="Table 6.2: Prioritized technical roadmap for CosmoHunt v2.0 and beyond",
        headers=["Priority", "Target Area", "Planned Engineering Enhancement", "Addresses"],
        rows=[
            ["P1 (Immediate)", "Code Hygiene, Model Alignment & Modular UI",
             "(g) Refactor frontend/src/App.jsx into modular components and resolve Defects D-01–D-07 (aligning Stage 5 & Copilot on gemini-2.5-flash, fixing chat MEGNO lookup, pinning requirements.txt)",
             "Defects D-01–D-07"],
            ["P2 (v2.0 Core)", "Stage 1–3 Autopsy, TLS/MCMC & TTV Solver",
             "(b) Add TLS + batman + emcee MCMC posterior corner plots; (d) wire full 4-branch run_failure_autopsy() router, σ_OE, τ/T, & Gaia RUWE dilution into pipeline.py; (e) add inverse N-body TTV perturber mass/orbit solver (TTVFast / REBOUND)",
             "Defects D-04, D-05; Tier-2 Dynamics"],
            ["P3 (v2.0 Layer 0)", "Live MAST FITS & Catalog Watchdog Stream",
             "(a) Integrate live NASA MAST / lightkurve FITS sector downloads; (c) deploy backend/catalog_watchdog.py with SQLite WAL sky_memory.db, live NASA Archive (pscomppars) + Gaia DR3 TAP cone searches, & GET /api/watchdog/stream",
             "Defect D-03; Layer 0 Residual Stream"],
            ["P4 (Research)", "HEALPix Kafka Brokers & JWST Follow-Up",
             "(f) Ingest ZTF / Vera C. Rubin LSST Kafka alert brokers over HEALPix sky tiles, enable 8D cosine (≥ 0.85) Anomaly Vault clustering, and add JWST NIRSpec/MIRI transmission spectroscopy exposure-time estimation",
             "Full-Sky Cosmic Seismometer"],
        ],
        col_widths_in=[0.88, 1.35, 2.50, 1.04],
        font_pt=8.4,
    )
