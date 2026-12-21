"""Chapter 4: Implementation."""

from docx import Document
from .styles_and_xml import (
    PageTracker,
    add_algorithm_box,
    add_body,
    add_bullet,
    add_chapter_title,
    add_h1,
    add_h2,
    add_styled_table,
)


def build_chapter_4(doc: Document, tracker: PageTracker) -> None:
    add_chapter_title(doc, tracker, "CHAPTER 4: IMPLEMENTATION", page_break=True, toc_label="CHAPTER 4: IMPLEMENTATION")

    add_h1(doc, tracker, "4.1 Tools & Technologies Used")
    add_body(
        doc, tracker,
        "CosmoHunt is implemented as a dual-runtime Python + JavaScript/React system comprising 1,683 lines of Python "
        "across backend/main.py (232 lines), backend/pipeline.py (992 lines), and backend/seed_data.py (459 lines), "
        "paired with 2,250 lines of React/JSX in frontend/src/App.jsx and a bash launcher script (start_demo.sh). "
        "Note that backend/requirements.txt declares unpinned package names, while exact installed runtime versions "
        "were recorded from the active .venv environment; frontend/package.json declares semantic caret ranges. "
        "Table 4.1 enumerates the complete technology stack."
    )
    add_styled_table(
        doc, tracker,
        caption="Table 4.1: Software technology stack, declared constraints, and installed versions",
        headers=["Layer / Domain", "Package / Technology", "Manifest / Installed Version", "Role in CosmoHunt"],
        rows=[
            ["Python Runtime", "CPython (.venv)", "3.9.6 (ARM64 macOS)", "Core backend execution environment"],
            ["Web / ASGI API", "fastapi / uvicorn / websockets / pydantic", "0.128.8 / 0.39.0 / 15.0.1 / 2.13.5", "REST endpoints, Swagger /docs, & /ws/sandbox WebSocket"],
            ["Astrophysics & Signal", "astropy / scipy / numpy / scikit-learn", "6.0.1 / 1.13.1 / 1.26.4 / 1.6.1", "BoxLeastSquares, constants/units, Savitzky-Golay, IsolationForest"],
            ["N-Body Simulation", "rebound (C-compiled IAS15)", "5.2.3", "500-orbit IAS15 adaptive Gauss-Radau integration & MEGNO"],
            ["AI & Config", "google-genai / python-dotenv", "1.47.0 / 1.2.1", "Gemini Flash abductive synthesis & Copilot + .env loading"],
            ["Frontend Framework", "react / react-dom / vite", "^19.3.1 / ^19.3.1 / ^8.4.0", "Single-page Mission Control UI & production bundler"],
            ["3D WebGL Engine", "three / @react-three/fiber / @react-three/drei", "^0.187.0 / ^9.8.2 / ^10.7.9", "Interactive 3D star, orbital ellipses, planets & rogue injectors"],
            ["Scientific Charting", "plotly.js-dist-min / react-plotly.js / lucide-react", "^4.3.1 / ^4.1.0 / ^1.85.0", "Raw/detrended & phase-folded light curves, MEGNO timelapse, icons"],
        ],
        col_widths_in=[1.10, 1.55, 1.35, 1.77],
        font_pt=8.5,
    )

    add_h1(doc, tracker, "4.2 System Requirements")
    add_h2(doc, tracker, "4.2.1 Hardware Requirements")
    add_body(
        doc, tracker,
        "CosmoHunt was developed and calibrated on Apple Silicon (M3 Pro, ARM64) so that native C-compiled REBOUND "
        "integrations and BoxLeastSquares periodograms complete in under 300 ms without GPU acceleration. Table 4.2 "
        "summarizes minimum and recommended workstation hardware specifications."
    )
    add_styled_table(
        doc, tracker,
        caption="Table 4.2: Minimum and recommended hardware operational specifications",
        headers=["Hardware Component", "Minimum Specification", "Recommended Specification (Tested)"],
        rows=[
            ["Processor (CPU)", "64-bit multi-core CPU (x86_64 or ARM64, 4+ cores)", "Apple M-Series (M1/M2/M3 Pro, 8+ cores) or Intel Core i7+"],
            ["System Memory (RAM)", "8 GB Unified / DDR4 RAM", "16 GB+ Unified / DDR5 RAM (concurrent Vite + FastAPI + WebGL)"],
            ["Graphics / WebGL", "Integrated GPU supporting WebGL 2.0", "Apple Integrated GPU / Discrete GPU for 60 fps 3D Twin"],
            ["Storage", "2 GB free SSD space (.venv + node_modules + JSON)", "10+ GB NVMe SSD (supports future sky_memory.db cache)"],
            ["Network Connectivity", "Offline capable (0% network required for core)", "Broadband internet for live Gemini API & planned TAP cone searches"],
        ],
        col_widths_in=[1.45, 2.15, 2.17],
        font_pt=8.9,
    )

    add_h2(doc, tracker, "4.2.2 Software Requirements")
    add_styled_table(
        doc, tracker,
        caption="Table 4.3: Software environment prerequisites",
        headers=["Component", "Requirement", "Notes"],
        rows=[
            ["Operating System", "macOS (ARM64/x86_64) or Linux / WSL2", "Developed on macOS; start_demo.sh uses bash & Chrome/open"],
            ["Python Toolchain", "Python ≥ 3.9 with venv & pip", "C compiler (Clang/GCC) needed only if building rebound from source"],
            ["Node.js Toolchain", "Node.js ≥ 20 LTS & npm", "Required for Vite 8.4.0 dev server and production build"],
            ["Web Browser", "Google Chrome / Chromium / Safari / Firefox", "WebGL 2.0 enabled for Stage 6 Three.js Digital Twin"],
        ],
        col_widths_in=[1.45, 2.00, 2.32],
        font_pt=8.9,
    )

    add_h2(doc, tracker, "4.2.3 Execution Environment & Configuration")
    add_body(
        doc, tracker,
        "The backend loads environment configuration via python-dotenv from backend/.env (Table 4.4). Running "
        "./start_demo.sh spawns Uvicorn on http://127.0.0.1:8000 and Vite on http://localhost:5173 simultaneously, "
        "automatically trapping SIGINT/SIGTERM for clean shutdown."
    )
    add_styled_table(
        doc, tracker,
        caption="Table 4.4: Runtime configuration variables and service bindings",
        headers=["Configuration / Binding", "Default / Source", "Operational Purpose"],
        rows=[
            ["GEMINI_API_KEY", "backend/.env (loaded via load_dotenv)", "Enables live Gemini synthesis in Stage 5 and /api/chat; falls back offline if unset/unreachable"],
            ["DATA_DIR", "backend/data/ (Path resolved)", "Directory holding CASE_*.json benchmark files and anomaly_vault.json"],
            ["FastAPI Bind", "127.0.0.1:8000 (uvicorn main:app)", "Serves REST APIs, Swagger /docs, and WebSocket /ws/sandbox"],
            ["Vite Frontend Bind", "localhost:5173 (npm run dev)", "Serves React 19 SPA with API_BASE=http://localhost:8000 & WS_URL=ws://localhost:8000/ws/sandbox"],
        ],
        col_widths_in=[1.45, 1.85, 2.47],
        font_pt=8.8,
    )

    add_h1(doc, tracker, "4.3 Modules Description")
    add_body(
        doc, tracker,
        "Each implemented subsystem in backend/ and frontend/ maps directly to one or more stages of the Cosmic "
        "Seismometer pipeline. Table 4.5 provides a module-level verification matrix prior to detailed descriptions."
    )
    add_styled_table(
        doc, tracker,
        caption="Table 4.5: Module inventory and empirical verification status",
        headers=["Module / Function", "Source Location", "Primary Responsibility", "Status"],
        rows=[
            ["Deterministic Seed Generator", "backend/seed_data.py", "Generates 5 benchmark JSONs (1,200 cadences each) & 5-entry Anomaly Vault", "Verified / Simulated"],
            ["Stage 1: run_stage_1()", "backend/pipeline.py", "3-MAD clipped deg-3 Savitzky-Golay detrending + < 0.05 px centroid check", "Verified"],
            ["Stage 2: run_stage_2()", "backend/pipeline.py", "BoxLeastSquares + upward Z > 6.5σ spike + IsolationForest + TTV (O − C) monitor", "Verified"],
            ["Stage 3: run_stage_3()", "backend/pipeline.py", "Astropy bulk density (< 25 g/cm³), fluid Roche limit, mutual Hill spacing (> 3.5 r_H)", "Verified"],
            ["Stage 4: run_stage_4()", "backend/pipeline.py", "Two-tier REBOUND IAS15 500-orbit ⟨Y⟩ + 25-step timelapse + 2:1 MMR injection", "Verified"],
            ["Stage 5: run_stage5_synthesis()", "backend/pipeline.py", "Anomaly Vault ≥ 3 trigger + Gemini synthesis / case-specific offline fallback", "Verified (Fallback) / Implemented (Gemini)"],
            ["Copilot: run_chat_assistant()", "backend/pipeline.py", "Case-grounded Q&A via gemini-2.5-flash + stage-aware offline heuristic", "Verified (Fallback) / Implemented (Gemini)"],
            ["Sandbox: _simulate_sandbox()", "backend/main.py", "WebSocket 500-orbit REBOUND perturbation & up to 3 rogue bodies", "Verified"],
            ["Mission Control SPA & 3D Twin", "frontend/src/App.jsx", "Stepper, Dossiers, Plotly charts, Three.js Canvas, Copilot drawer, PDF modal", "Verified (Vite build + UI captures)"],
            ["Layer 0 TAP & 4-Branch Router", "v2.0 Engineering Manual", "SQLite sky_memory.db, NASA/Gaia TAP, TLS/batman/emcee, 4-branch Autopsy, 8D Vault", "Planned"],
        ],
        col_widths_in=[1.45, 1.35, 1.97, 1.00],
        font_pt=8.4,
    )

    add_h2(doc, tracker, "4.3.1 Backend Seed Data & Layer 0 Residual Context (backend/seed_data.py)")
    add_body(
        doc, tracker,
        "In the full Cosmic Seismometer architecture, Layer 0 (backend/catalog_watchdog.py) precedes Stage 1 by "
        "querying NASA Exoplanet Archive (pscomppars) ephemerides and ESA Gaia DR3 astrometry (RUWE multiplicity "
        "and pixel-aperture flux dilution δ_obs = δ_true / (1 + D)) to synthesize a predicted baseline light curve "
        "F_pred(t) and isolate unexplained gravitational residuals R(t) = F_obs(t) − F_pred(t). For deterministic "
        "offline reproducibility in the Vertical Slice prototype, backend/seed_data.py constructs five 1,200-cadence "
        "synthetic light curves spanning 27.4-day TESS-like baselines using NumPy random generator seed 42, plus a "
        "five-entry Cold Case Anomaly Vault (anomaly_vault.json). Transit cases inject trapezoidal dips over a "
        "sinusoidal stellar rotation baseline and Gaussian photon noise (150–240 ppm), while CASE_4_MICROLENSING_BH "
        "synthesizes a symmetric Paczyński point-source point-lens (PSPL) magnification peak with A_max = 4.8× "
        "(impact parameter u₀ ≈ 0.2108, Einstein crossing time t_E = 0.85 days). Each JSON file also stores stellar "
        "parameters, planetary orbital architectures, and pre-computed 10⁵-year Monte Carlo survival references."
    )

    add_h2(doc, tracker, "4.3.2 Stages 1–3 Photometric Vetting, Triage & Autopsy (backend/pipeline.py)")
    add_body(
        doc, tracker,
        "Stage 1 (run_stage_1) computes the median and scaled Median Absolute Deviation (1.4826 × MAD) of raw flux, "
        "masks excursions exceeding 3.0 × MAD before fitting a degree-3 Savitzky-Golay filter (window ≤ 101 cadences) "
        "so deep transits or upward microlensing spikes are never smoothed away, and divides F_raw(t) by the fitted "
        "baseline trend while enforcing max(|Δx|) < 0.05 px, max(|Δy|) < 0.05 px, and zero quality flags. "
        "Stage 2 (run_stage_2) performs multi-stream morphological separation across Periodic Transits (BoxLeastSquares "
        "over 250 periods in [0.8P, 1.2P] and durations [0.04, 0.07, 0.10] days in the prototype; planned v2.0 "
        "upgrade to Transit Least Squares TLS Mandel–Agol limb-darkened ingress/egress kernels + batman forward "
        "modeling + emcee affine-invariant MCMC posterior sampling), Upward Paczyński PSPL Gravitational Microlensing "
        "(Z_up = (F_max − 1.0) / MAD_σ > 6.5σ and F_max > 1.5), Unsupervised IsolationForest manifold outliers "
        "(contamination = 0.03, random_state = 42 over [F_det − 1.0, ΔF_det]), and Transit Timing Variation (O − C) "
        "drift detection. Stage 3 (run_stage_3) evaluates bulk density ρ_p < 25.0 g/cm³, fluid Roche limit "
        "a > 2.44 × R_★ × (ρ_★ / ρ_p)^(1/3), and mutual Hill spacing min(Δa / r_H) > 3.5, paired with the planned "
        "4-branch Failure Autopsy Router (ERR_S1_NOISE_LEAK, ERR_S2_ML_MISCLASS with τ/T > 0.45, σ_OE > 3.0, and "
        "phase-0.5 secondary eclipse/dilution checks, ESC_HIDDEN_BODY, and ESC_EXTREME_PHYS)."
    )

    add_h2(doc, tracker, "4.3.3 Stages 4–5 Two-Tier Dynamics, 8D Vault & Copilot (backend/pipeline.py, main.py)")
    add_body(
        doc, tracker,
        "Stage 4 implements a Two-Tier Hybrid Dynamics Architecture. In Tier 1, when Stage 3 passes or "
        "ESC_HIDDEN_BODY escalates, run_stage_4 invokes _run_rebound_with_history() to integrate all system bodies "
        "for 500 inner-planet orbits in < 300 ms using REBOUND's IAS15 integrator in units of (AU, yr, M☉), recording "
        "25 checkpoint samples of MEGNO ⟨Y⟩ and inner eccentricity. In Tier 2, these fast chaos screens pair with "
        "pre-computed 10⁵-year Monte Carlo secular survival baselines and planned inverse TTV perturber optimization "
        "(TTVFast / REBOUND). Specifically, CASE_3_HIDDEN_BODY_GALACTIC (TIC-402710280, 4.2-minute TTV) demonstrates "
        "the ESC_HIDDEN_BODY workflow by contrasting the chaotic baseline (⟨Y⟩ ≥ 5.6) against the post-injection state "
        "containing a 1.8 M⊕ companion at 2:1 MMR (a = 0.0778 AU), stabilizing ⟨Y⟩ to ≈ 1.94–2.04. Stage 5 "
        "(run_stage5_synthesis) queries anomaly_vault.json by anomaly_signature (planned upgrade to an 8-dimensional "
        "feature vector [period_norm, depth_ppm, duration_hr, ttv_min, upward_sigma, iso_score, rho_p, megno] with "
        "cosine similarity ≥ 0.85 across ≥ 3 independent sky sectors) to block LLM hallucination on single-target "
        "noise, unlocking structured 4-key Gemini synthesis backed by deterministic offline fallbacks and the "
        "case-aware /api/chat Mission Copilot (gemini-2.5-flash)."
    )

    add_h2(doc, tracker, "4.3.4 Frontend Observatory Dashboard & 3D WebGL Twin (frontend/src/App.jsx)")
    add_body(
        doc, tracker,
        "The single-file React 19 interface renders a three-column Mission Control workspace beneath a Mission Briefing "
        "Banner and a 6-stage interactive Stepper Bar. Selecting a target resets state to STANDBY (zero-spoiler reveal) "
        "until 'Run Full 6-Stage Pipeline' streams the Stage 1–6 response and animates sequentially through all six stages. "
        "Clicking any stage opens its Execution Dossier displaying Substituted Physics Calculations, Discarded Data/Artifacts "
        "Log, Plain-English Explainer, and—for Stage 4—a dual-axis Plotly REBOUND Orbital Evolution Timelapse chart. "
        "The left column renders Raw/Detrended vs. Phase-Folded Plotly light curves alongside Stage 1–3 summary cards with "
        "InfoTooltip popovers; the center column embeds a React Three Fiber WebGL Canvas (PlanetMesh, buildEllipsePoints, "
        "OrbitControls, and Telescope Line-of-Sight CameraController); and the right column provides live WebSocket sliders "
        "(mass multiplier 0.2x–5.0x, eccentricity 0.0–0.6, 2:1 MMR toggle, and up to 3 custom rogue-body injections), the "
        "Anomaly Vault tab, and the Stage 5 AI & JWST tab, supplemented by the Ask CosmoHunt AI drawer and printable "
        "Executive Discovery Report modal."
    )

    add_h1(doc, tracker, "4.4 Algorithms / Logic Used")
    add_body(
        doc, tracker,
        "The core scientific computation and neuro-symbolic routing logic of CosmoHunt is formalized across four "
        "algorithms matching the implemented codebase and v2.0 engineering specifications."
    )

    add_algorithm_box(
        doc, tracker,
        caption="Algorithm 4.1: Adaptive BLS/TLS Transit & Multi-Stream MoE Detection",
        algo_title="ALGORITHM 1: Adaptive BLS/TLS Transit & Multi-Stream MoE Detection",
        lines=[
            "Input : Raw flux F_raw(t), timestamps t, uncertainties dy, centroids (Δx, Δy), flags Q",
            "Output: Detrended flux F_det(t), classification C, BLS & outlier metrics",
            "1.  med ← median(F_raw); MAD ← 1.4826 × median(|F_raw − med|)",
            "2.  inliers ← |F_raw − med| ≤ 3.0 × max(MAD, 10⁻⁶)  // Preserve sharp dips/peaks",
            "3.  trend ← SavitzkyGolay(interp(t, t[inliers], F_raw[inliers]), win≤101, deg=3)",
            "4.  F_det ← F_raw / trend; assert max(|Δx|) < 0.05 and max(|Δy|) < 0.05 and sum(Q≠0)==0",
            "5.  // Stream 1: BoxLeastSquares (or TLS + batman + emcee MCMC in v2.0)",
            "6.  periods ← linspace(max(0.25, 0.8×P_cand), min(35.0, 1.2×P_cand), 250)",
            "7.  power ← BoxLeastSquares(t, F_det, dy).power(periods, [0.04, 0.07, 0.10])",
            "8.  (P_best, depth, dur, SNR) ← argmax(power)",
            "9.  // Stream 2: Amplified Paczyński PSPL Microlensing Spike Check",
            "10. Z_up ← (max(F_det) − 1.0) / max(1.4826 × MAD(F_det), 10⁻⁶)",
            "11. // Stream 3: Unsupervised IsolationForest on [F_det − 1.0, diff(F_det)]",
            "12. anom_frac ← mean(IsolationForest(contamination=0.03, seed=42).fit_predict(X) == -1)",
            "13. If Z_up > 6.5 and max(F_det) > 1.5: C ← 'MICROLENSING_CANDIDATE'",
            "14. Else If ttv_minutes ≥ 2.0:         C ← 'TRANSIT_WITH_TTV_ANOMALY'",
            "15. Else:                              C ← 'TRANSIT_CANDIDATE'",
            "16. Return (F_det, C, P_best, depth, dur, SNR, Z_up, anom_frac)",
        ],
    )

    add_algorithm_box(
        doc, tracker,
        caption="Algorithm 4.2: Two-Tier REBOUND IAS15 MEGNO Chaos Integration & Hidden-Body Injection",
        algo_title="ALGORITHM 2: Two-Tier REBOUND IAS15 MEGNO & Hidden-Body Injection",
        lines=[
            "Input : Stellar mass M_star (M☉), planet list P, Stage 3 status S3, TTV drift ttv_min",
            "Output: Baseline ⟨Y⟩, post-injection ⟨Y⟩, 25-step timelapse series, stability verdict",
            "1.  If S3 == 'REJECT': Return status='SKIPPED', orbits=0  // Conserve N-body compute",
            "2.  Function IntegrateSystem(M_star, bodies, N_orbits=500, N_samples=25):",
            "3.      sim ← rebound.Simulation(integrator='ias15', G=4π²)",
            "4.      sim.add(m=M_star); For p in bodies: sim.add(m=p.mass×M⊕_to_M☉, a=p.a, e=p.e)",
            "5.      sim.move_to_com(); sim.init_megno(); P_inner ← bodies[0].period_days / 365.25",
            "6.      For orb in checkpoints(step=N_orbits//N_samples, end=N_orbits):",
            "7.          sim.integrate(orb × P_inner)",
            "8.          Record (orb, sim.megno(), sim.particles[1].e)",
            "9.      Return (sim.megno(), timelapse_series)",
            "10. (megno_base, series) ← IntegrateSystem(M_star, P)",
            "11. If ttv_min ≥ 2.0 and hidden_perturber is not None:",
            "12.     megno_base ← max(megno_base, 5.6)  // Unmodeled TTV chaos signature",
            "13.     (megno_post, series) ← IntegrateSystem(M_star, P + [hidden_perturber])",
            "14. final_megno ← megno_post if megno_post is not None else megno_base",
            "15. verdict ← 'STABLE' if final_megno < 3.0 else 'CHAOTIC'",
            "16. Return (megno_base, megno_post, series, verdict)  // Paired with 10⁵-yr MC baseline",
        ],
    )

    add_algorithm_box(
        doc, tracker,
        caption="Algorithm 4.3: 4-Branch Stage 3 Failure Autopsy & Hidden-Body Escalation Router",
        algo_title="ALGORITHM 3: 4-Branch Failure Autopsy & Hidden-Body Escalation Router",
        lines=[
            "Input : Stage 1 metrics S1, Stage 2 metrics S2, Stage 3 guardrails S3, Gaia context G",
            "Output: Autopsy branch code B, escalation action A, audit log entry",
            "1.  // Deterministic Astropy Guardrails (Implemented in run_stage_3)",
            "2.  ρ_p ← M_p / ((4/3)π R_p³);  d_roche ← 2.44 × R_star × (ρ_star / ρ_p)^(1/3)",
            "3.  roche_ok ← (a > d_roche);  density_ok ← (ρ_p < 25.0);  hill_ok ← (min_Δa/r_H > 3.5)",
            "4.  If roche_ok and density_ok and hill_ok and (ttv_min < 2.0):",
            "5.      Return ('PASS', 'ADVANCE_STAGE_4')",
            "6.  // 4-Branch Rejection Attribution Router (v2.0 Diagnostic Specification)",
            "7.  If (not roche_ok) and (S1.max_dx > 0.15 or S1.rms_ppm > rms_thresh):",
            "8.      Return ('ERR_S1_NOISE_LEAK', 'REQUEUE_STAGE_1_TIGHTER_SG_MASK')",
            "9.  Else If (not density_ok) or (S2.odd_even_σ > 3.0) or (S2.uv_ratio > 0.45):",
            "10.     Return ('ERR_S2_ML_MISCLASS', 'RECLASSIFY_ECLIPSING_BINARY_SKIP_S4')",
            "11. Else If (not hill_ok) or (ttv_min ≥ 2.0) or (G.ruwe > 1.4):",
            "12.     Return ('ESC_HIDDEN_BODY', 'ESCALATE_STAGE_4_PERTURBER_SOLVER')",
            "13. Else:  // Clean telemetry + high ML confidence yet violates bounds",
            "14.     Return ('ESC_EXTREME_PHYS', 'QUARANTINE_STAGE_5_8D_ANOMALY_VAULT')",
        ],
    )

    add_algorithm_box(
        doc, tracker,
        caption="Algorithm 4.4: Grounded Scientific Copilot & 8D Reproducibility-Gated Synthesis",
        algo_title="ALGORITHM 4: Grounded Copilot & 8D Reproducibility-Gated Synthesis",
        lines=[
            "Input : Active case_data C, Stage 4 metrics S4, Anomaly Vault V, optional user question Q",
            "Output: Grounded discovery report R (Stage 5) or Copilot answer (answer, engine)",
            "1.  // Part A: Stage 5 8D Vector Reproducibility Gate (≥ 3 sectors, cosine ≥ 0.85)",
            "2.  vec ← [period_norm, depth_ppm, duration_hr, ttv_min, upward_σ, iso_score, ρ_p, ⟨Y⟩]",
            "3.  matches ← [e for e in V if e.sig == C.sig or cosine(vec, e.vec_8d) ≥ 0.85]",
            "4.  reproducibility_triggered ← (len(matches) ≥ 3)",
            "5.  report ← BuildCaseSpecificDeterministicReport(C, S4, len(matches))",
            "6.  If reproducibility_triggered and env('GEMINI_API_KEY') is set:",
            "7.      Try: parsed ← JSON(Gemini.generate(grounded_prompt(C, S4, matches)))",
            "8.           If all 4 required keys in parsed: report ← parsed; engine ← 'gemini'",
            "9.      Catch Exception: retain deterministic fallback report",
            "10. // Part B: Conversational Mission Copilot (POST /api/chat)",
            "11. If Q is provided:",
            "12.     If env('GEMINI_API_KEY') is set:",
            "13.         Try: ans ← Gemini(model='gemini-2.5-flash', prompt=Ground(C, S4, Q))",
            "14.              If non_empty(ans): Return {'answer': ans, 'engine': 'gemini'}",
            "15.         Catch Exception: log fallback event",
            "16.     Return {'answer': StageKeywordHeuristic(C, Q), 'engine': 'offline-heuristic'}",
        ],
    )
