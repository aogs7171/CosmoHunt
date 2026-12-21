"""Chapter 3: System Design."""

from docx import Document
from .styles_and_xml import (
    DIAGRAMS_DIR,
    PageTracker,
    add_body,
    add_bullet,
    add_chapter_title,
    add_figure,
    add_h1,
    add_h2,
    add_styled_table,
)


def build_chapter_3(doc: Document, tracker: PageTracker) -> None:
    add_chapter_title(doc, tracker, "CHAPTER 3: SYSTEM DESIGN", page_break=True, toc_label="CHAPTER 3: SYSTEM DESIGN")

    add_h1(doc, tracker, "3.1 System Architecture")
    add_body(
        doc, tracker,
        "CosmoHunt is architected as a decoupled four-tier neuro-symbolic client–server Cosmic Seismometer platform "
        "(Figure 3.1). At the top tier, a React 19 Single-Page Application (SPA) served by Vite communicates with an "
        "asynchronous FastAPI ASGI gateway over RESTful HTTP/JSON endpoints and a persistent WebSocket channel "
        "(/ws/sandbox). The backend orchestrates a six-stage astrophysics and AI synthesis pipeline in "
        "backend/pipeline.py, reading pre-seeded benchmark telemetry and the Cold Case Anomaly Vault from "
        "backend/data/. Upstream of Stage 1, the v2.0 engineering architecture defines Layer 0 Cosmic Memory & "
        "Predictive Residual Subtraction (backend/catalog_watchdog.py + sky_memory.db): Layer 0 partitions the sky "
        "into HEALPix tiles, queries NASA Exoplanet Archive (pscomppars) ephemerides and ESA Gaia DR3 astrometry "
        "(RUWE multiplicity and pixel-aperture flux dilution δ_obs = δ_true / (1 + D)), synthesizes the predicted "
        "baseline light curve F_pred(t), and isolates unexplained gravitational residuals R(t) = F_obs(t) − F_pred(t) "
        "so quiet documented stars are skipped in O(1) time while only true anomalies wake downstream compute."
    )

    add_h2(doc, tracker, "3.1.1 Layers and Components")
    add_body(
        doc, tracker,
        "Table 3.1 summarizes the architectural tiers, primary functional responsibilities, source files, and current "
        "verification status across the platform."
    )
    add_styled_table(
        doc, tracker,
        caption="Table 3.1: Architectural layers, responsibilities, and verification status",
        headers=["Layer", "Components & Responsibilities", "Principal Source Files", "Status"],
        rows=[
            ["Tier 1: Client Presentation", "Mission Control UI, 6-stage stepper, Execution Dossiers, Plotly.js light curves & MEGNO timelapse, Three.js 3D Digital Twin, AI Copilot drawer, Executive Report modal",
             "frontend/src/App.jsx, frontend/src/main.jsx, frontend/index.html", "Verified"],
            ["Tier 2: Backend ASGI Gateway", "FastAPI application (v1.1.0), CORS middleware, Pydantic ChatRequest validation, REST routes & /ws/sandbox WebSocket loop",
             "backend/main.py, start_demo.sh", "Verified"],
            ["Tier 3: 6-Stage Pipeline & AI", "Stage 1 SG detrending; Stage 2 BLS/Microlens/IsolationForest MoE (TLS/batman/emcee planned); Stage 3 Astropy guardrails & 4-branch Autopsy; Stage 4 two-tier IAS15; Stage 5 8D Vault + Gemini/Fallback",
             "backend/pipeline.py, backend/main.py (_simulate_sandbox)", "Verified (Core) / Planned (v2.0 Autopsy)"],
            ["Tier 4a: Local Data & Vault", "5 curated JSON benchmark target payloads and 5-entry Cold Case Anomaly Vault (AV-001 to AV-005)",
             "backend/seed_data.py, backend/data/*.json", "Simulated / Verified"],
            ["Tier 4b: Cloud LLM & Layer 0*", "Google Gemini 2.5 Flash API via google-genai SDK; Planned SQLite WAL sky_memory.db + NASA pscomppars & Gaia DR3 TAP residual subtraction",
             "backend/pipeline.py (.env), catalog_watchdog.py*", "Implemented (LLM) / Planned (TAP/SQLite)"],
        ],
        col_widths_in=[1.18, 2.25, 1.38, 0.96],
        font_pt=8.7,
    )

    add_figure(
        doc, tracker,
        DIAGRAMS_DIR / "fig_3_1_system_architecture.png",
        "Figure 3.1: Multi-tier system architecture of CosmoHunt showing Client, FastAPI ASGI, 6-Stage Pipeline, and Persistence/Layer 0 TAP layers",
        width_in=5.65,
    )

    add_h2(doc, tracker, "3.1.2 Backend API Surface")
    add_body(
        doc, tracker,
        "The FastAPI gateway (backend/main.py) exposes three REST endpoints and one bidirectional WebSocket endpoint "
        "on 127.0.0.1:8000, together with FastAPI's built-in OpenAPI documentation (/docs, /openapi.json). Table 3.2 "
        "catalogs all implemented endpoints and the planned v2.0 Watchdog stream interface."
    )
    add_styled_table(
        doc, tracker,
        caption="Table 3.2: Backend RESTful HTTP and WebSocket API surface",
        headers=["Method / Proto", "Endpoint Path", "Request / Parameters", "Response Payload & Purpose", "Status"],
        rows=[
            ["GET", "/api/cases", "None", "JSON {cases: [{case_id, target_name, sector, description}]} for all CASE_*.json files", "Verified"],
            ["POST", "/api/analyze/{case_id}", "Path: case_id (404 if missing)", "Executes Stages 1–5; appends Stage 6 metadata; returns telemetry, planets, & 6 stage dossiers", "Verified"],
            ["POST", "/api/chat", "JSON {case_id, question}", "Grounded Q&A via gemini-2.5-flash (when keyed/online) or offline-heuristic fallback", "Verified"],
            ["WebSocket", "/ws/sandbox", "JSON {case_id, mass_multiplier, eccentricity, inject_rogue_body, injected_bodies[≤3]}", "Live 500-orbit REBOUND IAS15 run; streams {megno, stability, bodies[{x,y,z,a_au,e}]}", "Verified"],
            ["GET", "/docs, /openapi.json", "None", "Interactive Swagger UI & OpenAPI schema generated automatically by FastAPI", "Verified"],
            ["GET", "/api/watchdog/stream*", "Query: ra, dec / sector_id", "Planned v2.0 Layer 0 continuous baseline subtraction R(t) = F_obs(t) − F_pred(t) stream", "Planned"],
        ],
        col_widths_in=[0.85, 1.35, 1.32, 1.50, 0.75],
        font_pt=8.4,
    )

    add_h1(doc, tracker, "3.2 UML Diagrams")
    add_h2(doc, tracker, "3.2.1 Use Case Diagram")
    add_body(
        doc, tracker,
        "Figure 3.2 models the functional interactions between CosmoHunt's three user actors—Astrophysics Researcher, "
        "Student / Educator, and System Operator—and ten core system use cases within the platform boundary. Researchers "
        "exercise the complete scientific workflow from target selection through 3D perturbation sandboxing and PDF "
        "discovery reporting; Students and Educators focus on guided exploration, light-curve inspection, tooltips, "
        "and copilot queries; and System Operators manage benchmark data seeding and API/TAP configuration."
    )
    add_figure(
        doc, tracker,
        DIAGRAMS_DIR / "fig_3_2_use_case.png",
        "Figure 3.2: UML Use Case Diagram for Astrophysics Researcher, Student/Educator, and System Operator actors",
        width_in=5.45,
        max_height_in=5.5,
    )

    add_h2(doc, tracker, "3.2.2 Activity Diagram")
    add_body(
        doc, tracker,
        "Figure 3.3 illustrates the control flow of an end-to-end target evaluation across Stages 1 through 6. "
        "Detrended photometry passes through the three parallel Stage 2 Mixture-of-Experts detectors into Stage 3 "
        "Astropy physical guardrails. A passing candidate advances directly to Stage 4 REBOUND IAS15 N-body "
        "integration. When Stage 3 rejects or flags a candidate, the Stage 3 Failure Autopsy Router dissects the "
        "root cause: confirmed false positives (such as TIC-99812041) skip Stage 4 to conserve compute and log an "
        "audit entry in Stage 5, whereas hidden-body dynamical signatures escalate into Stage 4's resonant perturber "
        "solver before finalizing Stage 5 synthesis and Stage 6 3D rendering."
    )
    add_figure(
        doc, tracker,
        DIAGRAMS_DIR / "fig_3_3_activity.png",
        "Figure 3.3: UML Activity Diagram of the 6-stage astrophysical discovery and failure autopsy pipeline",
        width_in=5.55,
    )

    add_h2(doc, tracker, "3.2.3 Sequence Diagram")
    add_body(
        doc, tracker,
        "Figure 3.4 captures the chronological message exchange across the browser client, React 3D dashboard, "
        "FastAPI ASGI gateway, Physics/REBOUND core, local JSON/Vault store, and Gemini AI / offline fallback engine "
        "during a target analysis (POST /api/analyze/{case_id}) followed by an AI Mission Copilot query (POST /api/chat)."
    )
    add_figure(
        doc, tracker,
        DIAGRAMS_DIR / "fig_3_4_sequence.png",
        "Figure 3.4: UML Sequence Diagram showing multi-stage target analysis, conditional escalation, and grounded copilot Q&A",
        width_in=5.65,
    )

    add_h1(doc, tracker, "3.3 Data Flow Diagrams (DFD)")
    add_body(
        doc, tracker,
        "Following Yourdon–DeMarco notation, rectangles denote external entities, circles denote transformations, "
        "open-ended rectangles denote persistent data stores, and dashed edges denote planned or conditional "
        "external network flows. Figure 3.5 presents the Level 0 Context Diagram encapsulating CosmoHunt as Process "
        "0.0 exchanging telemetry requests, 3D dossiers, grounded prompts, and catalog queries with five external "
        "entities."
    )
    add_figure(
        doc, tracker,
        DIAGRAMS_DIR / "fig_3_5_dfd_level0.png",
        "Figure 3.5: Yourdon–DeMarco Level 0 Data Flow Diagram (Context Diagram)",
        width_in=5.45,
    )
    add_body(
        doc, tracker,
        "Figure 3.6 decomposes Process 0.0 into six numbered sub-processes (1.0 Ingest & Detrend, 2.0 MoE Signal "
        "Triage, 3.0 Guardrails & Autopsy, 4.0 REBOUND & Sandbox, 5.0 Abductive AI & Copilot, and 6.0 3D Twin "
        "Renderer) interacting with Data Store D1 (Benchmark / Sky Memory) and Data Store D2 (Cold Case Anomaly Vault)."
    )
    add_figure(
        doc, tracker,
        DIAGRAMS_DIR / "fig_3_6_dfd_level1.png",
        "Figure 3.6: Yourdon–DeMarco Level 1 Data Flow Diagram illustrating sub-process decomposition and data stores",
        width_in=5.65,
    )

    add_h1(doc, tracker, "3.4 ER Diagram")
    add_body(
        doc, tracker,
        "While the current Vertical Slice prototype stores the five curated target datasets and five anomaly vault "
        "records as structured JSON files in backend/data/ for instant zero-configuration startup, the v2.0 engineering "
        "architecture formalizes a normalized six-table SQLite WAL persistence schema to support cached TAP sky "
        "sectors, reproducible anomaly embeddings, and persistent copilot logs. Figure 3.7 depicts the Entity-"
        "Relationship Diagram spanning targets, light_curves, transit_candidates, stability_runs, cold_case_anomalies, "
        "and copilot_sessions."
    )
    add_figure(
        doc, tracker,
        DIAGRAMS_DIR / "fig_3_7_er_diagram.png",
        "Figure 3.7: Entity-Relationship Diagram of the 6-table CosmoHunt SQLite WAL target persistence schema",
        width_in=5.65,
    )

    add_h1(doc, tracker, "3.5 Database Design")
    add_body(
        doc, tracker,
        "Table 3.3 provides the complete Data Dictionary for all six relational entities modeled in Figure 3.7, "
        "mapping each table's columns, keys, constraints, and operational role alongside its current implementation "
        "status (JSON-backed in the v1.1 prototype versus SQLite WAL-backed in the v2.0 catalog watchdog design)."
    )
    add_styled_table(
        doc, tracker,
        caption="Table 3.3: Complete Data Dictionary for the CosmoHunt persistence schema",
        headers=["Table Name", "Columns (Type, Keys & Constraints)", "Role & Implementation Status"],
        rows=[
            ["targets",
             "target_id (TEXT, PK); target_name (TEXT, UQ, NOT NULL); sector (TEXT); ra_deg (REAL); dec_deg (REAL); mass_solar (REAL); radius_solar (REAL); teff_k (REAL); gaia_ruwe (REAL); dilution_factor (REAL); last_synced_utc (TEXT)",
             "Master star/sector catalog entity. Stellar parameters verified in JSON; RA/Dec/RUWE TAP columns Planned in sky_memory.db."],
            ["light_curves",
             "lc_id (INTEGER, PK); target_id (TEXT, FK -> targets.target_id); n_cadences (INTEGER); duration_days (REAL); rms_ppm (REAL); max_dx_px (REAL); max_dy_px (REAL); flagged_cadences (INTEGER); detrended_blob (TEXT)",
             "Stores raw/detrended flux arrays and Stage 1 centroid quality metrics. Verified in CASE_*.json telemetry objects."],
            ["transit_candidates",
             "cand_id (INTEGER, PK); lc_id (INTEGER, FK -> light_curves.lc_id); classification (TEXT); bls_period_d (REAL); bls_depth_ppm (REAL); bls_snr (REAL); upward_sigma (REAL); iso_anomaly_frac (REAL); roche_au (REAL); density_gcc (REAL); hill_rh (REAL); guardrail_status (TEXT)",
             "Captures Stage 2 MoE outputs and Stage 3 Astropy guardrail verdicts. Computed dynamically in pipeline.py."],
            ["stability_runs",
             "run_id (INTEGER, PK); cand_id (INTEGER, FK -> transit_candidates.cand_id); integrator (TEXT, DEFAULT 'IAS15'); orbits_integrated (INTEGER); megno_baseline (REAL); megno_post_injection (REAL); hidden_body_injected (INTEGER); verdict (TEXT); mc_100kyr_json (TEXT)",
             "Records 500-orbit REBOUND IAS15 MEGNO runs, timelapse series, and 100-kyr Monte Carlo survival metrics. Verified in memory."],
            ["cold_case_anomalies",
             "vault_id (TEXT, PK); target_id (TEXT, FK -> targets.target_id); galactic_sector (TEXT); anomaly_signature (TEXT); ttv_minutes (REAL); residual_sigma (REAL); feature_vec_8d (TEXT); autopsy_branch (TEXT); notes (TEXT)",
             "Cold Case Anomaly Vault entries (AV-001 to AV-005). Signature matching Verified in anomaly_vault.json; 8D vector [period_norm, depth_ppm, duration_hr, ttv_min, upward_sigma, iso_score, rho_p, megno] (cosine ≥ 0.85 across ≥ 3 sectors) & autopsy_branch Planned."],
            ["copilot_sessions",
             "session_id (INTEGER, PK); target_id (TEXT, FK -> targets.target_id); question (TEXT, NOT NULL); answer_text (TEXT); engine_used (TEXT); grounded_megno (REAL); created_utc (TEXT)",
             "Audit trail for grounded Ask CosmoHunt AI queries. Currently held in React component state (chatMessages); SQLite logging Planned."],
        ],
        col_widths_in=[1.12, 2.80, 1.85],
        font_pt=8.4,
    )

    add_h1(doc, tracker, "3.6 System Workflows")
    add_body(
        doc, tracker,
        "CosmoHunt enforces strict inter-stage data contracts. Every stage outputs a uniform JSON dossier containing "
        "stage, name, status, elapsed_ms, metrics, and a detailed_report object comprising calculations, discarded_items, "
        "and plain_english_summary. In the frontend Mission Control UI, selecting a new benchmark resets all stage "
        "badges, mission anomaly briefings, and the 3D WebGL Digital Twin to STANDBY so results reveal strictly in "
        "pipeline execution order."
    )
    add_body(
        doc, tracker,
        "A core architectural innovation documented across the v1.0 Baseline Specification and v2.0 Engineering Manual "
        "is the 4-Branch Stage 3 Failure Autopsy & Hidden-Body Escalation Router (Figure 3.8). Rather than discarding "
        "candidates that violate static Keplerian bounds, the router attributes failures to one of four physical or "
        "algorithmic root causes (Table 3.4): (1) ERR_S1_NOISE_LEAK (stellar spot modulation or thruster/centroid "
        "drift > 0.15 px leaking through detrending), (2) ERR_S2_ML_MISCLASS (grazing V-vs-U ratio τ/T > 0.45, "
        "odd-even depth asymmetry σ_OE > 3.0, phase-0.5 secondary eclipse, Gaia flux dilution, or bulk density "
        "ρ_p > 15–25 g/cm³ misclassified by BLS), (3) ESC_HIDDEN_BODY (dynamical TTV O − C ≥ 2.0 min, Hill spacing "
        "< 3.5 r_H, or Gaia RUWE > 1.4 caused by an unseen resonant companion—demonstrated concretely by "
        "CASE_3_HIDDEN_BODY_GALACTIC / TIC-402710280's 4.2-minute TTV escalating into Stage 4's 2:1 MMR perturber "
        "search), and (4) ESC_EXTREME_PHYS (high-confidence > 98% extreme physics outliers with spotless Stage 1 "
        "and low RUWE quarantined in Stage 5's 8D vector Cold Case Anomaly Vault)."
    )
    add_figure(
        doc, tracker,
        DIAGRAMS_DIR / "fig_3_8_autopsy_router.png",
        "Figure 3.8: Decision flowchart of the 4-branch Stage 3 Failure Autopsy and Hidden-Body Escalation Router",
        width_in=5.65,
    )
    add_styled_table(
        doc, tracker,
        caption="Table 3.4: Specification of the 4-branch Stage 3 Failure Autopsy & Escalation Router",
        headers=["Branch Code & Domain", "Trigger Condition", "Automated Diagnostic Probe", "System Action & Status"],
        rows=[
            ["ERR_S1_NOISE_LEAK\n(Stellar Spot / Telemetry Drift)",
             "a < d_roche AND (centroid_shift > 0.15 px OR high baseline RMS / spot modulation)",
             "Cross-correlate dip timestamps against thruster logs, centroid offsets (Δx, Δy), and rotation harmonics",
             "Re-queue to Stage 1 with tighter Savitzky-Golay window; log artifact [Planned v2.0 router; S1 guard Verified]"],
            ["ERR_S2_ML_MISCLASS\n(Grazing Transit / EB Blend)",
             "Bulk density ρ_p > 15–25 g/cm³ OR V-shape ratio τ/T > 0.45 OR odd-even σ_OE > 3.0",
             "Evaluate ingress/egress V-vs-U geometry, odd-even depth asymmetry, phase-0.5 secondary eclipse & Gaia dilution",
             "Reclassify as Eclipsing Binary; skip Stage 4; log false positive [Density rejection Verified; V/OE Planned]"],
            ["ESC_HIDDEN_BODY\n(TTV Dynamical Perturbation)",
             "Hill spacing < 3.5 r_H OR TTV O − C ≥ 2.0 min OR Gaia RUWE > 1.4 on clean telemetry",
             "Query companion resonance ratios (2:1, 3:2 MMR) and integrate inverse REBOUND N-body perturber fit",
             "Promote to Stage 4 Hidden-Perturber Solver; compute ⟨Y⟩ stabilization [CASE_3 TTV + 2:1 MMR Verified]"],
            ["ESC_EXTREME_PHYS\n(Extreme Physics / Cold Case)",
             "ML confidence > 98%, clean Stage 1 telemetry, low RUWE, yet violates Roche/density bounds",
             "Check ultra-short-period disintegrating rocky body or dark compact lensing profile",
             "Quarantine in Stage 5 Cold Case Anomaly Vault for ≥ 3-sector cosine (≥ 0.85) match [Vault Verified; 8D vec Planned]"],
        ],
        col_widths_in=[1.35, 1.45, 1.45, 1.52],
        font_pt=8.4,
    )
