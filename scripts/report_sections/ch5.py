"""Chapter 5: Testing and Results."""

from docx import Document
from .styles_and_xml import (
    SCREENSHOTS_DIR,
    PageTracker,
    add_body,
    add_chapter_title,
    add_figure,
    add_h1,
    add_h2,
    add_styled_table,
)


def build_chapter_5(doc: Document, tracker: PageTracker) -> None:
    add_chapter_title(doc, tracker, "CHAPTER 5: TESTING AND RESULTS", page_break=True, toc_label="CHAPTER 5: TESTING AND RESULTS")

    add_h1(doc, tracker, "5.1 Test Plan")
    add_body(
        doc, tracker,
        "A six-level verification strategy (L1 through L6) was defined to evaluate CosmoHunt honestly across source "
        "inspection, deterministic physics math, FastAPI REST and WebSocket integration, frontend production bundling, "
        "and visual UI verification. Verification runs were executed inside the local workspace using .venv/bin/python "
        "with FastAPI TestClient and npm run build (Vite 8.4.0). Because external network calls inside the sandboxed "
        "test runner cannot resolve external DNS hosts, live Google Gemini API calls fall back cleanly to the "
        "offline heuristic path during TestClient runs while live Gemini synthesis and Copilot responses were captured "
        "during interactive Chrome sessions (Figures 5.5 and 5.6). Table 5.1 summarizes the verification levels."
    )
    add_styled_table(
        doc, tracker,
        caption="Table 5.1: Multi-level verification plan and execution record",
        headers=["Level", "Verification Method", "Scope of Evidence", "Executed?"],
        rows=[
            ["L1", "Static Source Inspection", "Verified endpoints, schemas, thresholds, and UI components across backend/ and frontend/", "Yes"],
            ["L2", "Stage Physics & Seed Verification", "Checked deterministic Roche, Hill, density, BLS, IsolationForest, and REBOUND math", "Yes (via TestClient)"],
            ["L3", "Local FastAPI & WebSocket Suite", "Exercised GET /api/cases, POST /api/analyze/* (5 cases + 404), /api/chat, WS /ws/sandbox", "Yes (9 checks)"],
            ["L4", "Frontend Production Build", "Executed vite build inside frontend/ to verify JSX/Three.js/Plotly bundling", "Yes (802 ms, 0 errors)"],
            ["L5", "Live UI & Gemini Interactive Captures", "Verified progressive reveal, 3D WebGL canvas, rogue injection, & Copilot in Chrome", "Yes (6 screenshots)"],
            ["L6", "External TAP / Multi-User Load Testing", "Concurrent load benchmarking & live NASA/Gaia TAP queries", "No (TAP Planned; load deferred)"],
        ],
        col_widths_in=[0.55, 1.55, 2.55, 1.12],
        font_pt=8.7,
    )

    add_h1(doc, tracker, "5.2 Test Cases & Acceptance Verification Matrix")
    add_body(
        doc, tracker,
        "Table 5.2 presents the Acceptance Verification Matrix executed against the running FastAPI ASGI application "
        "using TestClient across all five canonical benchmark targets (TOI-270, TIC-99812041, TIC-402710280, "
        "OGLE-2026-BLG-0412, and K2-138), WebSocket perturbation tests, error handling, and offline chat fallback. "
        "In addition, real astronomical benchmark systems from the literature—Kepler-90 (8-planet compact system), "
        "TOI-700 (TESS multi-planet habitable-zone M-dwarf), and TRAPPIST-1 (7-planet resonant chain)—alongside "
        "synthetic TTV injection protocols serve as reference calibration baselines for Stage 3 Hill spacing and "
        "Stage 4 IAS15 MEGNO thresholds (resonant chain benchmark CASE_5 implements K2-138 as the 4-planet 3:2 MMR "
        "analogue of TRAPPIST-1)."
    )
    add_styled_table(
        doc, tracker,
        caption="Table 5.2: Acceptance Verification Matrix across all 5 benchmark targets, WebSocket sandbox, and error paths",
        headers=["TC ID", "Scenario & Target", "Expected Pipeline Behavior", "Directly Observed Outcome", "Result"],
        rows=[
            ["TC-01", "GET /api/cases Catalog", "Return HTTP 200 with all 5 curated CASE_*.json targets",
             "HTTP 200; returned 5 cases (CASE_1 through CASE_5)", "PASS"],
            ["TC-02", "CASE_1_VALIDATED (TOI-270, 3-planet M-dwarf)", "Pass Stages 1–3; BLS locks ≈ 3.36 d; REBOUND ⟨Y⟩ ≈ 2.0 (STABLE)",
             "S1–S4 PASS; BLS P=3.3628 d (SNR 33.73); ρ=4.95 g/cm³; Hill=12.67 r_H; ⟨Y⟩=2.004 (STABLE)", "PASS"],
            ["TC-03", "CASE_2_GUARDRAIL_REJECT (TIC-99812041, USP mimic)", "Stage 2 flags dip; Stage 3 REJECTS on density (> 25 g/cm³); Stage 4 SKIPPED",
             "S2 PASS (P=0.4203 d, SNR 320.24); S3 REJECT (ρ=48.49 g/cm³ > 25); S4 SKIPPED; S5 audit logged", "PASS"],
            ["TC-04", "CASE_3_HIDDEN_BODY_GALACTIC (TIC-402710280, 4.2m TTV)", "Stage 2 flags TTV anomaly; Stage 4 injects 1.8 M⊕ 2:1 MMR; Vault ≥ 3 triggers",
             "S2 TRANSIT_WITH_TTV_ANOMALY (P=4.1233 d); S4 ⟨Y⟩ 5.6 → 1.941 (STABLE); S5 vault_matches=3, repro=True", "PASS"],
            ["TC-05", "CASE_4_MICROLENSING_BH (OGLE-2026-BLG-0412)", "Stage 2 Amplified Stream detects PSPL upward peak (Z > 6.5σ); S4 STABLE",
             "S2 MICROLENSING_CANDIDATE (upward_spike_sigma=9726.47); S4 ⟨Y⟩=1.992 (STABLE); S5 vault=1", "PASS"],
            ["TC-06", "CASE_5_RESONANT_CHAIN_TRAPPIST (K2-138 3:2 chain)", "4-planet chain passes Hill (> 3.5 r_H) and REBOUND IAS15 stability (< 3.0)",
             "S2 P=2.3549 d (SNR 30.21); S3 Hill=9.97 r_H (> 3.5); S4 ⟨Y⟩=2.043 (STABLE)", "PASS"],
            ["TC-07", "WS /ws/sandbox Baseline & 500 M⊕ Rogue Injection", "Baseline ⟨Y⟩ ≈ 2.0 STABLE; injecting 500 M⊕ rogue @ 0.10 AU triggers CHAOTIC",
             "Baseline: 167.48 ms, ⟨Y⟩=2.004 (STABLE); Rogue: 190.75 ms, ⟨Y⟩=24.905 (CHAOTIC)", "PASS"],
            ["TC-08", "Missing Case 404 & Offline Chat Fallback (/api/chat)", "Invalid case returns 404; /api/chat answers grounded in target ⟨Y⟩ offline",
             "POST /api/analyze/CASE_DOES_NOT_EXIST → HTTP 404; /api/chat → HTTP 200, engine='offline-heuristic'", "PASS"],
            ["TC-09", "Reference Literature Targets (Kepler-90 / TOI-700 / TRAPPIST-1)", "Architectural compatibility check against multi-planet Hill & TTV norms",
             "K2-138 verifies 3:2 MMR chain math; Kepler-90/TOI-700/TRAPPIST-1 live TAP ingestion Planned for v2.0", "Planned (Ref)"],
        ],
        col_widths_in=[0.52, 1.25, 1.38, 1.97, 0.65],
        font_pt=8.2,
    )

    add_h1(doc, tracker, "5.3 Output Screenshots")
    add_body(
        doc, tracker,
        "Figures 5.1 through 5.6 present six live screenshots captured from the running CosmoHunt React + FastAPI "
        "application (http://localhost:5173 connected to http://127.0.0.1:8000) across validated multi-planet systems, "
        "Stage 3 guardrail false-positive rejection, Stage 4 REBOUND MEGNO timelapse diagnostics, gravitational "
        "microlensing detection, 3D rogue-body perturbation, and the AI Mission Copilot drawer."
    )

    add_figure(
        doc, tracker,
        SCREENSHOTS_DIR / "01_dashboard_overview.png",
        "Figure 5.1: Main CosmoHunt observatory dashboard executing CASE_1_VALIDATED (TOI-270) across Stages 1–6",
        width_in=5.55,
        max_height_in=4.2,
        keep_caption_with_next=True,
    )
    add_body(
        doc, tracker,
        "Figure 5.1 shows the complete three-column Mission Control workspace after running CASE_1_VALIDATED (TOI-270). "
        "All six stepper cards display green PASS/COMPLETE/READY badges, the left column plots raw versus Savitzky-Golay "
        "detrended flux with red transit-dip markers and a BLS period of 3.3628 days, the center Stage 6 Three.js WebGL "
        "Digital Twin renders the yellow M-dwarf host star and three concentric planetary orbits, and the right sandbox "
        "gauge reports REBOUND IAS15 MEGNO ⟨Y⟩ = 2.00 (STABLE)."
    )

    add_figure(
        doc, tracker,
        SCREENSHOTS_DIR / "02_guardrail_reject.png",
        "Figure 5.2: CASE_2_GUARDRAIL_REJECT (TIC-99812041) showing Stage 3 Physics Guardrails Dossier rejecting an unphysical false positive",
        width_in=5.55,
        max_height_in=4.2,
        keep_caption_with_next=True,
    )
    add_body(
        doc, tracker,
        "Figure 5.2 demonstrates CosmoHunt's neuro-symbolic veto power on CASE_2_GUARDRAIL_REJECT (TIC-99812041). "
        "Although Stage 2 BLS locks onto a high-SNR periodic dip at 0.4203 days, the expanded Stage 3 Execution Dossier "
        "displays the substituted density calculation (ρ_p = 48.49 g/cm³ vs. the 25.0 g/cm³ planetary limit → FAIL), "
        "immediately setting Stage 3 to REJECT and marking Stage 4 as SKIPPED to prevent wasted N-body compute."
    )

    add_figure(
        doc, tracker,
        SCREENSHOTS_DIR / "03_stage4_rebound_megno.png",
        "Figure 5.3: Stage 4 Execution Dossier for TOI-270 displaying the 500-orbit REBOUND IAS15 MEGNO and Eccentricity timelapse chart",
        width_in=5.55,
        max_height_in=4.2,
        keep_caption_with_next=True,
    )
    add_body(
        doc, tracker,
        "Figure 5.3 inspects the expanded Stage 4 Execution Dossier for TOI-270. Alongside the substituted IAS15 "
        "parameters (M_★ = 0.386 M☉, N_bodies = 3, Orbits = 500, MEGNO ⟨Y(500)⟩ = 1.968, 10⁵-yr survival = 0.994), "
        "the embedded dual-axis Plotly timelapse tracks MEGNO ⟨Y⟩ converging cleanly near 1.97–2.0 while the inner "
        "eccentricity (e) remains bounded within [0.01498, 0.01545]."
    )

    add_figure(
        doc, tracker,
        SCREENSHOTS_DIR / "04_microlensing_bh.png",
        "Figure 5.4: CASE_4_MICROLENSING_BH (OGLE-2026-BLG-0412) capturing a 4.8× symmetric upward Paczyński microlensing peak",
        width_in=5.55,
        max_height_in=4.2,
        keep_caption_with_next=True,
    )
    add_body(
        doc, tracker,
        "Figure 5.4 verifies Stage 1's sigma-clipped baseline preservation and Stage 2's Amplified Stream on "
        "CASE_4_MICROLENSING_BH (OGLE-2026-BLG-0412). Because excursions > 3.0 × MAD are masked prior to Savitzky-Golay "
        "smoothing, the dramatic upward Paczyński amplification bell curve (A_max = 4.8×) from an invisible 7.4 M☉ "
        "stellar-mass black hole lens remains completely intact in the detrended flux plot."
    )

    add_figure(
        doc, tracker,
        SCREENSHOTS_DIR / "05_rogue_injection_3d.png",
        "Figure 5.5: CASE_3_HIDDEN_BODY_GALACTIC (TIC-402710280) with live custom Rogue-1 injection (500 M⊕ at 0.10 AU) in the 3D WebGL Twin",
        width_in=5.55,
        max_height_in=4.2,
        keep_caption_with_next=True,
    )
    add_body(
        doc, tracker,
        "Figure 5.5 captures CASE_3_HIDDEN_BODY_GALACTIC (TIC-402710280) during live 3D perturbation testing. Stage 5 "
        "elapsed time (3857.2 ms) reflects live Gemini Flash abductive synthesis triggered by the ≥ 3-system Galactic "
        "Sector 7 Anomaly Vault match. In the Stage 6 center canvas and right sandbox panel, a custom 500 M⊕ "
        "body (Rogue-1) has been injected at 0.10 AU and 0°, rendering its dashed crimson orbit."
    )

    add_figure(
        doc, tracker,
        SCREENSHOTS_DIR / "06_executive_report_and_chat.png",
        "Figure 5.6: Grounded CosmoHunt AI Mission Copilot drawer answering architecture and MEGNO queries for TIC-402710280",
        width_in=2.75,
        max_height_in=5.4,
        keep_caption_with_next=True,
    )
    add_body(
        doc, tracker,
        "Figure 5.6 displays the Ask CosmoHunt AI Mission Copilot drawer anchored to active target TIC-402710280. "
        "Starter prompt chips allow non-physics evaluators to query anti-hallucination design and MEGNO stability "
        "directly; the copilot cites the 6-stage deterministic architecture and exact target MEGNO value (2.01)."
    )

    add_h1(doc, tracker, "5.4 Performance & Latency Analysis")
    add_body(
        doc, tracker,
        "Latency benchmarks were recorded directly using Python's time.perf_counter() across the FastAPI TestClient "
        "on the local Apple M3 Pro (ARM64) workstation. Table 5.3 details per-stage execution timings and total "
        "end-to-end API response times for all five benchmark cases and both WebSocket sandbox runs. In addition, "
        "the React + Vite production bundle (npm run build) compiled 2,755 modules in 802 ms, producing dist/index.html "
        "(0.45 kB), dist/assets/index.css (0.72 kB), and dist/assets/index.js (5,882.78 kB raw / 1,765.48 kB gzipped)."
    )
    add_styled_table(
        doc, tracker,
        caption="Table 5.3: Measured per-stage and end-to-end execution latencies (ms) via FastAPI TestClient",
        headers=["Benchmark / Operation", "Stage 1 (ms)", "Stage 2 (ms)", "Stage 3 (ms)", "Stage 4 (ms)", "Stage 5 (ms)", "Total (ms)"],
        rows=[
            ["CASE_1_VALIDATED (TOI-270)", "3.19", "65.27", "0.39", "165.22", "0.91", "240.87"],
            ["CASE_2_GUARDRAIL_REJECT (TIC-99812041)", "0.50", "62.52", "0.24", "0.00 (SKIP)", "0.11", "68.68"],
            ["CASE_3_HIDDEN_BODY_GALACTIC (Offline Fallback*)", "0.45", "81.23", "0.26", "281.43", "1119.31*", "1487.68*"],
            ["CASE_4_MICROLENSING_BH (OGLE-2026-BLG-0412)", "0.47", "64.09", "0.25", "88.68", "0.11", "158.61"],
            ["CASE_5_RESONANT_CHAIN_TRAPPIST (K2-138)", "0.56", "63.00", "0.38", "229.45", "0.14", "298.61"],
            ["WS /ws/sandbox (Baseline TOI-270, 500 orb)", "—", "—", "—", "167.48", "—", "167.48"],
            ["WS /ws/sandbox (Rogue 500 M⊕ Injection)", "—", "—", "—", "190.75", "—", "190.75"],
        ],
        col_widths_in=[1.92, 0.58, 0.62, 0.58, 0.72, 0.68, 0.67],
        font_pt=8.3,
    )
    add_body(
        doc, tracker,
        "*Note on CASE_3 Stage 5 timing: During offline sandbox testing, Stage 5 spent ≈ 1.12 s attempting to reach "
        "Google Gemini before falling back cleanly to the deterministic report; all physics stages (Stages 1–4) "
        "completed in 363.37 ms. In live online operation (Figure 5.5), Gemini Flash Stage 5 synthesis completed in 3.86 s. "
        "Notably, Stage 3 early-exit rejection on CASE_2 reduced total runtime from ≈ 241–299 ms down to 68.68 ms (a 3.5×–4.3× speedup)."
    )

    add_h1(doc, tracker, "5.5 Integration Verification, Defects & Evaluation Limits")
    add_h2(doc, tracker, "5.5.1 External Integrations")
    add_body(
        doc, tracker,
        "Local full-stack integration between React 19 (Vite 8), FastAPI, Astropy, scikit-learn, and C-compiled "
        "REBOUND IAS15 is Verified end-to-end across REST and WebSocket transports. Google Gemini synthesis and "
        "Copilot Q&A are Implemented and verified via offline heuristic fallback in sandboxed tests and via live "
        "browser capture (Figure 5.5). External NASA Exoplanet Archive / Gaia DR3 TAP cone searches remain Planned "
        "per the v2.0 engineering roadmap."
    )

    add_h2(doc, tracker, "5.5.2 Defects and Weaknesses Identified")
    add_body(
        doc, tracker,
        "Following rigorous source inspection and automated verification, seven engineering defects and architectural "
        "gaps were documented in Table 5.4 so the prototype's current state is reported transparently."
    )
    add_styled_table(
        doc, tracker,
        caption="Table 5.4: Open defects and architectural weaknesses identified during source audit",
        headers=["ID", "Subsystem", "Finding & Consequence", "Evidence"],
        rows=[
            ["D-01", "Stage 5 LLM ID", "run_stage5_synthesis() calls model='gemini-3.8-flash' whereas run_chat_assistant() calls 'gemini-2.5-flash'; unverified model ID triggers fallback if unsupported", "pipeline.py L656 vs L907"],
            ["D-02", "Dependencies", "backend/requirements.txt lists unpinned package names without exact version locks", "requirements.txt"],
            ["D-03", "Persistence", "Curated targets & Anomaly Vault use JSON files in backend/data/; 6-table SQLite WAL sky_memory.db is not yet wired", "seed_data.py / v2.0 spec"],
            ["D-04", "Stage 3 Autopsy", "Stage 3 implements Roche/Hill/density rejection and Stage 4 implements 2:1 MMR injection, but the 4-branch router & Gaia RUWE/odd-even/V-shape checks remain planned", "pipeline.py vs v2.0 spec"],
            ["D-05", "Stage 2 BLS Window", "BLS searches [0.8P, 1.2P] around candidate_params.period_days rather than a blind full-sector periodogram search", "pipeline.py L133–136"],
            ["D-06", "Chat Case Context", "run_chat_assistant() reads case_data.get('megno', 2.01) instead of monte_carlo_100kyr.median_megno or live Stage 4 output", "pipeline.py L893"],
            ["D-07", "Frontend Modularity", "Entire dashboard UI resides in a single 2,250-line App.jsx file (~5.88 MB unsplit JS bundle)", "App.jsx / vite build"],
        ],
        col_widths_in=[0.50, 1.05, 2.95, 1.27],
        font_pt=8.4,
    )

    add_h2(doc, tracker, "5.5.3 Limits of the Evaluation")
    add_body(
        doc, tracker,
        "Evaluation was performed on a single Apple M3 Pro workstation using the five curated synthetic/benchmark "
        "light curves generated by seed_data.py. Formal multi-user concurrency load testing, blind transit injection-"
        "recovery completeness curves across thousands of real TESS sector light curves, and formal UX usability "
        "trials with astrophysics students remain outside the current prototype evaluation."
    )
