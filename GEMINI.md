# CosmoHunt — Architectural Blueprint & Agent Rules

## 1. Project Identity & Goal
CosmoHunt is an autonomous, physics-grounded astrophysical discovery & characterization pipeline ("Galactic Seismometer" / "Continuous Watchman"). 
For this university major project demo, we are building a **Vertical Slice Reference Prototype** that demonstrates all 6 architectural stages end-to-end on 3 curated benchmark targets with sub-second live interactivity.

## 2. Strict Quota & Execution Guardrails (CRITICAL)
- **DO NOT** fetch live data from NASA MAST API during runtime; use pre-cached local files/datasets in `backend/data/`.
- **DO NOT** install heavy TensorFlow/PyTorch weights for `Astronet`; use `astropy.timeseries.BoxLeastSquares` + `scikit-learn` `IsolationForest` for instant, deterministic Stage 2 classification.
- **DO NOT** run `REBOUND` for 100,000 orbits synchronously during API calls; cap live `REBOUND` (`IAS15`) runs to **500 orbits** (< 0.5s execution) and pair them with pre-computed 100,000-year Monte Carlo stability metrics in JSON.
- **DO NOT** run unprompted `/browser` loops or full-repo scans unless explicitly requested.
- **Keep `.venv/` and `node_modules/` out of context.**

## 3. Repository Structure
cosmohunt/
├── GEMINI.md                  # This architectural reference file
├── backend/
│   ├── .env                   # GEMINI_API_KEY
│   ├── main.py                # FastAPI server (REST + WebSocket /ws/sandbox)
│   ├── pipeline.py            # Stages 1–5 deterministic math, Astropy, REBOUND & Gemini RAG
│   ├── seed_data.py           # Generates/caches 3 curated test cases + Anomaly Vault JSON
│   ├── requirements.txt       # fastapi, uvicorn, websockets, numpy, scipy, astropy, lightkurve, rebound, scikit-learn, google-genai, python-dotenv, pydantic
│   └── data/                  # Pre-cached telemetry & Anomaly Vault JSONs
└── frontend/
    ├── package.json           # react, vite, three, @react-three/fiber, @react-three/drei, plotly.js-dist-min, react-plotly.js, lucide-react
    └── src/
        └── App.jsx            # Single-file 6-Stage Observatory Dashboard & 3D WebGL Sandbox

## 4. The 6-Stage Pipeline Specification
- **Stage 1 (Ingestion & Detrending):** Loads light curve (t, F, sigma_F), applies CBV/Savitzky-Golay detrending, checks spacecraft telemetry flags & centroid shift (dx, dy < 0.05 px) to reject instrument noise.
- **Stage 2 (Mixture-of-Experts Triage):** Runs 3 parallel streams:
  1. Flattened Stream (BoxLeastSquares) -> Exoplanet transit period P, depth dF, duration T_dur.
  2. Amplified Stream -> Upward bell-curve spike check (Gravitational Microlensing / Black Hole candidate).
  3. Anomaly Stream (IsolationForest) -> Unclassified residual score.
- **Stage 3 (Physics Guardrails — Astropy):** Deterministic rules engine checking Roche Limit, Hill Sphere spacing, and Keplerian transit duration vs. bulk density (rejecting grazing eclipsing binaries).
- **Stage 4 (Orbital Simulation & Hidden Body Injection — REBOUND):** Integrates system using IAS15 (500 orbits live) and computes MEGNO chaos indicator (~2.0 = stable; >4.0 = chaotic). For TTV anomalies, injects a candidate perturber at 2:1 or 3:2 Mean Motion Resonance and re-evaluates MEGNO.
- **Stage 5 (Abductive Synthesis & Cold Case Anomaly Vault):** Checks if anomaly reproduces across >= 3 systems in anomaly_vault.json (Reproducibility Trigger). Loads GEMINI_API_KEY via python-dotenv and calls Gemini API (google-genai SDK, model gemini-2.5-flash) with a rich deterministic offline fallback if offline/rate-limited.
- **Stage 6 (3D Digital Twin & Scenario Sandbox — React + Three.js):** Renders 3D host star + elliptical orbits + animated planets synced to a Plotly.js phase-folded light curve, plus interactive sliders (Mass multiplier, Eccentricity, Inject Rogue Body) wired to /ws/sandbox.

## 5. The 3 Curated Demo Test Cases (seed_data.py)
1. CASE_1_VALIDATED: TOI-270 (Multi-Planet Confirmed) — Passes all Stage 1–3 guardrails, MEGNO = 2.01 (Stable), renders 3 harmonious 3D orbits.
2. CASE_2_GUARDRAIL_REJECT: TIC-99812041 (False Positive / Roche Violation) — Stage 2 ML flags a transit dip, but Stage 3 rejects it (a < d_roche and bulk density = 48 g/cm^3).
3. CASE_3_HIDDEN_BODY_GALACTIC: TIC-402710280 (TTV + Systemic Anomaly) — Exhibits a 4.2-minute Transit Timing Variation + cross-system match in the Anomaly Vault (Galactic Sector 7). Stage 4 Hidden Body Injection places a 1.8 Earth-mass perturber at 2:1 resonance, dropping MEGNO from 5.6 to 2.04 and unlocking Stage 5 Abductive Synthesis.
