"""Chapter 2: Literature Review / Analysis."""

from docx import Document
from .styles_and_xml import (
    PageTracker,
    add_body,
    add_bullet,
    add_chapter_title,
    add_h1,
    add_h2,
    add_styled_table,
)


def build_chapter_2(doc: Document, tracker: PageTracker) -> None:
    add_chapter_title(doc, tracker, "CHAPTER 2: LITERATURE REVIEW / ANALYSIS", page_break=True, toc_label="CHAPTER 2: LITERATURE REVIEW / ANALYSIS")

    add_h1(doc, tracker, "2.1 Related Work")
    add_body(
        doc, tracker,
        "Space-based transit photometry missions, beginning with NASA's Kepler/K2 mission [1] and continuing with the "
        "all-sky Transiting Exoplanet Survey Satellite (TESS) [2], have discovered thousands of transiting exoplanets "
        "by monitoring stellar brightness continuously across 27.4-day sectors and multi-year baselines. However, "
        "extracting genuine planetary signals from raw photometric time series requires overcoming stellar rotational "
        "variability, spacecraft momentum-dump jitter, and photometric aperture blending. Because TESS pixels subtend "
        "roughly 21 arcseconds on the sky, faint Background Eclipsing Binaries (BEBs) falling inside the photometric "
        "aperture undergo flux dilution according to δ_obs = δ_true / (1 + D), where D is the neighbor-to-target flux "
        "ratio, mimicking small rocky or sub-Neptune planets. Professional validation frameworks such as TRICERATOPS "
        "(Giacalone et al., 2021) [3] combine light-curve morphology checks, Gaia DR3 astrometry [4] (including "
        "Renormalised Unit Weight Error RUWE > 1.4 multiplicity flags), and Bayesian False Positive Probability (FPP) "
        "estimation to distinguish bona fide worlds from stellar blends."
    )
    add_body(
        doc, tracker,
        "In automated signal detection, the Box Least Squares (BLS) algorithm introduced by Kovács, Zucker, and Mazeh "
        "(2002) [5] remains the foundational workhorse for periodic transit detection, folding trial light curves over "
        "candidate periods and durations to maximize the signal-to-pink-noise residual power of box-shaped dips. "
        "Subsequent refinements, notably the Transit Least Squares (TLS) algorithm by Hippke and Heller (2019) [6], "
        "replace the rectangular box kernel with realistic Mandel–Agol limb-darkened ingress/egress templates, "
        "improving sensitivity to small Earth-sized planets at the cost of higher computational overhead. Once a "
        "candidate period is flagged, physical transit characterization routinely employs analytical light-curve "
        "forward models such as Kreidberg's batman package (2015) [7] coupled with affine-invariant Markov Chain Monte "
        "Carlo (MCMC) posterior sampling via Foreman-Mackey et al.'s emcee (2013) [8] to constrain impact parameter, "
        "eccentricity, and radius ratio uncertainties. In parallel, unsupervised outlier detection methods such as "
        "Liu et al.'s Isolation Forest (2008) [9] offer distribution-free anomaly scoring in residual manifold space, "
        "while Paczyński's (1986) point-source point-lens (PSPL) microlensing equation [10], A(u) = (u² + 2)/[u√(u² + 4)], "
        "underpins the detection of dark compact lenses (Z_up > 6.5σ)—exemplified by Sahu et al.'s (2022) landmark "
        "confirmation of an isolated stellar-mass black hole via OGLE-2011-BLG-0462 [11]."
    )
    add_body(
        doc, tracker,
        "Beyond photometric vetting, multi-planet systems and Transit Timing Variation (TTV, O − C residual) discoveries—"
        "first demonstrated by Holman et al. (2010) in Kepler-9 [12]—require direct N-body gravitational integration to "
        "verify long-term dynamical stability and infer non-transiting perturbers. Rein and Liu (2012) [13] developed "
        "REBOUND as a modular C/Python gravitational dynamics framework, and Rein and Spiegel (2015) [14] introduced "
        "the IAS15 (15th-order adaptive Gauss-Radau) integrator capable of resolving close encounters and arbitrary "
        "eccentricities down to machine precision. To quantify orbital chaos rapidly without integrating for billions "
        "of years, Cincotta and Simó (2000) [15] formulated MEGNO (Mean Exponential Growth factor of Nearby Orbits), "
        "a variational chaos indicator that converges cleanly to ⟨Y⟩ ≈ 2.0 for regular quasi-periodic orbits while "
        "diverging rapidly (⟨Y⟩ ≫ 2.0) along chaotic separatrices. CosmoHunt couples IAS15 and MEGNO into a two-tier "
        "hybrid dynamics architecture combining sub-second 500-orbit live screening with 10⁵-year Monte Carlo baselines."
    )
    add_body(
        doc, tracker,
        "Finally, recent applications of Large Language Models (LLMs) in scientific workflows highlight a critical "
        "reliability gap: unconstrained models frequently hallucinate numerical measurements, physical constants, or "
        "causal explanations when interpreting noisy telemetry [16]. Retrieval-Augmented Generation (RAG) [17] and "
        "neuro-symbolic tool-grounded orchestration mitigate this risk by anchoring natural-language synthesis strictly "
        "to deterministic tool outputs. CosmoHunt advances this principle by enforcing a dual barrier: deterministic "
        "Astropy and REBOUND equations hold absolute veto power over physical validity, and automated abductive AI "
        "synthesis triggers only when an 8-dimensional anomaly vector reproduces (cosine similarity ≥ 0.85) across "
        "at least three independent sky sectors in the Cold Case Anomaly Vault."
    )

    add_h1(doc, tracker, "2.2 Comparative Study")
    add_body(
        doc, tracker,
        "To situate CosmoHunt's architectural contributions relative to existing astrophysical discovery workflows, "
        "Table 2.1 compares four established system classes against the CosmoHunt Cosmic Seismometer platform across "
        "detection scope, physical vetting, dynamical simulation, AI grounding, and interactive visualization."
    )
    add_styled_table(
        doc, tracker,
        caption="Table 2.1: Comparative architectural matrix of astrophysical discovery platforms",
        headers=["Dimension", "Classical BLS Transit Pipeline", "Deep-Learning Vetters (e.g. Astronet)", "Standalone N-Body Suites (Batch REBOUND)", "CosmoHunt Platform"],
        rows=[
            ["Primary Signal Scope", "Periodic box-shaped transit dips only", "Fixed transit/EB binary classification", "None (requires pre-fitted orbital elements)", "Multi-stream MoE: BLS/TLS* transits, upward microlensing, IsolationForest, TTV"],
            ["Telemetry & Layer 0", "Simple spline or moving-median detrending", "Pre-processed phase-folded segments", "N/A (numerical initial conditions)", "3-MAD clipped deg-3 SG + < 0.05 px guard; Layer 0 R(t) = F_obs − F_pred*"],
            ["Deterministic Physics Gate", "Post-hoc manual researcher check", "Probabilistic softmax score; no hard veto", "Manual energy/angular momentum checks", "Mandatory Stage 3 Astropy Roche, Hill (> 3.5 r_H), density (< 25 g/cm³) gate"],
            ["Rejected Candidate Handling", "Silently discarded as non-planet", "Low-score drop without root cause", "Simulation crashes or diverges", "Audit log + 4-branch Failure Autopsy & Escalation Router design"],
            ["Orbital Chaos Verification", "Not integrated", "Not integrated", "High-precision batch CLI scripts", "Two-tier: live 500-orbit IAS15 MEGNO (< 0.3 s) + 10⁵-yr MC baselines"],
            ["AI Synthesis & Hallucination Control", "None", "Black-box saliency maps only", "None", "8D Vault ≥ 3 sectors (cosine ≥ 0.85) + Gemini Flash with offline fallback"],
            ["Interactive 3D Twin", "Static matplotlib PNG plots", "Static phase-fold plots", "Offline post-processing plots", "Three.js WebGL 3D Twin + live WebSocket rogue-body sandbox"],
        ],
        col_widths_in=[1.05, 1.15, 1.18, 1.15, 1.24],
        font_pt=8.4,
    )

    add_h1(doc, tracker, "2.3 Feasibility Study")
    add_body(
        doc, tracker,
        "A three-dimensional feasibility analysis was conducted prior to and during implementation to verify that "
        "CosmoHunt can execute deterministically on standard university or developer hardware without relying on "
        "cloud GPU clusters or petabyte-scale data centers."
    )

    add_h2(doc, tracker, "2.3.1 Technical Feasibility")
    add_body(
        doc, tracker,
        "Technical feasibility was confirmed across the entire compute stack on ARM64 Apple Silicon (Apple M3 Pro) "
        "and standard x86_64 workstations. First, replacing heavy TensorFlow/PyTorch Astronet models with Astropy "
        "BoxLeastSquares (250 trial periods over 1,200 cadences) and scikit-learn IsolationForest reduces Stage 2 "
        "ML triage latency to 62–82 ms per target with zero GPU dependency. Second, native compilation of REBOUND "
        "with the C-backed IAS15 integrator executes 500 full orbits with 25 timelapse checkpoints in 88–282 ms, "
        "enabling real-time WebSocket perturbation updates (≈ 167–191 ms round-trip) paired with pre-computed 10⁵-year "
        "Monte Carlo secular survival baselines. Third, as established in the CosmoHunt v2.0 Practical Engineering "
        "Manual, substituting 100+ PB offline FITS archives with on-demand NASA Exoplanet Archive (pscomppars) and "
        "Gaia DR3 HTTP TAP cone searches cached in local SQLite WAL (sky_memory.db) makes full-sky watchdog extensions "
        "feasible within a single local NVMe drive."
    )

    add_h2(doc, tracker, "2.3.2 Economic Feasibility")
    add_body(
        doc, tracker,
        "CosmoHunt incurs zero mandatory software licensing or cloud hosting expenditure. Every core scientific and "
        "web framework—Python, FastAPI, Uvicorn, Astropy, REBOUND, NumPy, SciPy, scikit-learn, React, Vite, "
        "Three.js, and Plotly.js—is permissively licensed open-source software. Table 2.2 summarizes the qualitative "
        "cost drivers of the platform."
    )
    add_styled_table(
        doc, tracker,
        caption="Table 2.2: Qualitative economic feasibility and cost-driver summary",
        headers=["Component / Resource", "Operational Observation", "Economic Consequence"],
        rows=[
            ["Backend & Physics Stack", "FastAPI, Astropy, REBOUND, SciPy, scikit-learn (BSD/MIT)", "Zero license fee; runs locally on student/lab laptops"],
            ["Frontend & 3D WebGL Stack", "React 19, Vite 8, Three.js, React Three Fiber, Plotly.js", "Zero license fee; client-side WebGL rendering"],
            ["Curated & TAP Datasets", "Local JSON benchmarks + public NASA/ESA TAP endpoints", "Zero data acquisition fee; zero cloud storage billing"],
            ["Gemini LLM API (Stage 5 & Chat)", "Google Gemini 2.5 Flash gated by ≥ 3 Vault trigger", "Minimal/free-tier token usage; offline heuristic avoids cost"],
            ["Compute Infrastructure", "Single workstation (8–16 GB RAM); no dedicated GPU server", "Eliminates cloud GPU cluster capital expenditure"],
        ],
        col_widths_in=[1.55, 2.25, 1.97],
        font_pt=9.2,
    )

    add_h2(doc, tracker, "2.3.3 Operational Feasibility")
    add_body(
        doc, tracker,
        "Operational feasibility addresses usability for both domain astrophysicists and non-physics evaluators during "
        "live demonstrations, academic vivas, and classroom exploration. Because university presentation rooms often "
        "have restricted or unstable internet connectivity—and live telescope streams rarely produce a textbook black "
        "hole or Roche-violating candidate on demand—CosmoHunt's offline-guaranteed canonical benchmark suite ensures "
        "100% deterministic responsiveness under zero-network conditions. Simultaneously, clickable Stage Execution "
        "Dossiers, plain-English explainers, inline metric tooltips, and the grounded AI Mission Copilot lower the "
        "domain expertise barrier without sacrificing quantitative mathematical rigor."
    )
