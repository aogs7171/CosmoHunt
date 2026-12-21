"""Generate 8 publication-grade 300 DPI architectural, UML, DFD, ER, and workflow diagrams
for CosmoHunt_Major_Project_Report.docx in docs/diagrams/.

Visual style matches ATMOSERA Report.pdf and RECALL_ERP_AI_Report.pdf:
clean white canvas, crisp sans-serif labels, muted slate/blue/emerald/amber/indigo fills,
orthogonal/curved arrows with clear arrowheads, and zero overlapping text.
"""

from __future__ import annotations

from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Circle, Polygon, Ellipse

OUT_DIR = Path(__file__).resolve().parent.parent / "docs" / "diagrams"
OUT_DIR.mkdir(parents=True, exist_ok=True)

# Consistent academic color palette
C_NAVY = "#1e3a5f"
C_BLUE_BG = "#e8f1fb"
C_BLUE_BD = "#3b82f6"
C_TEAL_BG = "#e6f7f4"
C_TEAL_BD = "#0d9488"
C_AMBER_BG = "#fef6e7"
C_AMBER_BD = "#d97706"
C_PURPLE_BG = "#f2ecfe"
C_PURPLE_BD = "#7c3aed"
C_RED_BG = "#fdecec"
C_RED_BD = "#dc2626"
C_SLATE_BG = "#f8fafc"
C_SLATE_BD = "#475569"
C_DARK = "#0f172a"
C_MUTED = "#334155"


def new_fig(w: float, h: float, title: str | None = None, xlim=None, ylim=None):
    fig, ax = plt.subplots(figsize=(w, h), dpi=300)
    ax.set_xlim(*(xlim if xlim is not None else (0, w)))
    ax.set_ylim(*(ylim if ylim is not None else (0, h + 0.35)))
    ax.axis("off")
    fig.patch.set_facecolor("white")
    ax.set_facecolor("white")
    if title:
        top_y = (ylim[1] - 0.30) if ylim is not None else (h + 0.06)
        cx = ((xlim[0] + xlim[1]) / 2) if xlim is not None else (w / 2)
        ax.text(
            cx, top_y, title,
            ha="center", va="center",
            fontsize=12.5, fontweight="bold", color=C_DARK,
            fontfamily="DejaVu Sans",
        )
    return fig, ax


def draw_box(
    ax, x, y, w, h, title, subtitle="",
    fc=C_SLATE_BG, ec=C_SLATE_BD, lw=1.2,
    title_size=9.5, sub_size=7.8, title_color=C_DARK,
    rounding=0.12, title_bold=True, align="center", header_band=False,
    band_h=None,
):
    box = FancyBboxPatch(
        (x, y), w, h,
        boxstyle=f"round,pad=0.02,rounding_size={rounding}",
        facecolor=fc, edgecolor=ec, linewidth=lw, zorder=2
    )
    ax.add_patch(box)
    if header_band:
        bh = band_h if band_h is not None else min(0.38, h * 0.32)
        band = FancyBboxPatch(
            (x, y + h - bh), w, bh,
            boxstyle=f"round,pad=0.02,rounding_size={rounding}",
            facecolor=ec, edgecolor=ec, linewidth=0.8, zorder=3
        )
        ax.add_patch(band)
        ax.text(
            x + w / 2, y + h - bh / 2, title,
            ha="center", va="center", fontsize=title_size,
            fontweight="bold", color="white", zorder=4, fontfamily="DejaVu Sans",
            linespacing=1.2,
        )
        if subtitle:
            ax.text(
                x + w / 2, y + (h - bh) / 2, subtitle,
                ha="center", va="center", fontsize=sub_size,
                color=C_MUTED, zorder=4, fontfamily="DejaVu Sans", linespacing=1.35
            )
    else:
        cx = x + w / 2 if align == "center" else x + 0.14
        if subtitle:
            ax.text(
                cx, y + h * 0.64, title,
                ha=align, va="center", fontsize=title_size,
                fontweight="bold" if title_bold else "normal",
                color=title_color, zorder=4, fontfamily="DejaVu Sans"
            )
            ax.text(
                cx, y + h * 0.30, subtitle,
                ha=align, va="center", fontsize=sub_size,
                color=C_MUTED, zorder=4, fontfamily="DejaVu Sans", linespacing=1.3
            )
        else:
            ax.text(
                cx, y + h / 2, title,
                ha=align, va="center", fontsize=title_size,
                fontweight="bold" if title_bold else "normal",
                color=title_color, zorder=4, fontfamily="DejaVu Sans", linespacing=1.25
            )
    return box


def draw_arrow(ax, p1, p2, label="", color=C_MUTED, lw=1.2, ls="-", rad=0.0,
               label_pos=(0, 0), label_size=7.5, style="-|>", label_pad=0.18):
    arr = FancyArrowPatch(
        p1, p2,
        connectionstyle=f"arc3,rad={rad}",
        arrowstyle=style,
        mutation_scale=12,
        linewidth=lw, linestyle=ls, color=color, zorder=5
    )
    ax.add_patch(arr)
    if label:
        mx = (p1[0] + p2[0]) / 2 + label_pos[0]
        my = (p1[1] + p2[1]) / 2 + label_pos[1]
        ax.text(
            mx, my, label, ha="center", va="center",
            fontsize=label_size, color=C_DARK, zorder=7,
            fontfamily="DejaVu Sans",
            bbox=dict(boxstyle=f"round,pad={label_pad}", facecolor="white", edgecolor="none", alpha=1.0)
        )


def draw_stick_actor(ax, x, y, label, scale=1.0):
    head = Circle((x, y + 0.42 * scale), 0.14 * scale, facecolor="white", edgecolor=C_NAVY, lw=1.5, zorder=4)
    ax.add_patch(head)
    # body
    ax.plot([x, x], [y + 0.28 * scale, y - 0.12 * scale], color=C_NAVY, lw=1.5, zorder=4)
    # arms
    ax.plot([x - 0.22 * scale, x + 0.22 * scale], [y + 0.14 * scale, y + 0.14 * scale], color=C_NAVY, lw=1.5, zorder=4)
    # legs
    ax.plot([x, x - 0.18 * scale], [y - 0.12 * scale, y - 0.42 * scale], color=C_NAVY, lw=1.5, zorder=4)
    ax.plot([x, x + 0.18 * scale], [y - 0.12 * scale, y - 0.42 * scale], color=C_NAVY, lw=1.5, zorder=4)
    ax.text(x, y - 0.62 * scale, label, ha="center", va="top", fontsize=8.5, fontweight="bold", color=C_DARK, fontfamily="DejaVu Sans")


def save_fig(fig, name: str):
    path = OUT_DIR / name
    fig.savefig(path, dpi=300, bbox_inches="tight", pad_inches=0.30, facecolor="white")
    plt.close(fig)
    print(f"Saved {path}")


# ---------------------------------------------------------------------------
# Figure 3.1: Multi-Tier System Architecture
# ---------------------------------------------------------------------------
def gen_fig_3_1():
    fig, ax = new_fig(11.2, 8.3, "COSMOHUNT — MULTI-TIER SYSTEM ARCHITECTURE", xlim=(0, 11.2), ylim=(-0.15, 8.70))

    # Tier 1: Client Presentation Layer
    t1 = FancyBboxPatch((0.4, 6.15), 10.4, 1.45, boxstyle="round,pad=0.04,rounding_size=0.15",
                        fc="#f0f9ff", ec=C_BLUE_BD, lw=1.3, zorder=1)
    ax.add_patch(t1)
    ax.text(0.6, 7.42, "TIER 1: CLIENT PRESENTATION LAYER (React 19 + Vite 8 — Port 5173)",
            fontsize=9.2, fontweight="bold", color=C_NAVY, va="center")
    draw_box(ax, 0.6, 6.32, 2.35, 0.88, "Mission Control UI", "5-Case Selector, Progressive\nReveal, Stage Dossiers", fc="white", ec=C_BLUE_BD, title_size=8.5, sub_size=7.2)
    draw_box(ax, 3.15, 6.32, 2.35, 0.88, "Telemetry & Timelapse", "Plotly.js Light Curves\n(Raw / Phase / MEGNO)", fc="white", ec=C_BLUE_BD, title_size=8.5, sub_size=7.2)
    draw_box(ax, 5.7, 6.32, 2.45, 0.88, "3D WebGL Digital Twin", "Three.js + R3F OrbitControls\nRogue Body Injector (0–3)", fc="white", ec=C_BLUE_BD, title_size=8.5, sub_size=7.2)
    draw_box(ax, 8.35, 6.32, 2.25, 0.88, "Copilot & Export", "Ask CosmoHunt AI Drawer\nExecutive Dossier Print", fc="white", ec=C_BLUE_BD, title_size=8.5, sub_size=7.2)

    # Tier 2: FastAPI ASGI Gateway
    t2 = FancyBboxPatch((0.4, 4.55), 10.4, 1.15, boxstyle="round,pad=0.04,rounding_size=0.15",
                        fc=C_AMBER_BG, ec=C_AMBER_BD, lw=1.3, zorder=1)
    ax.add_patch(t2)
    ax.text(0.6, 5.52, "TIER 2: FASTAPI ASGI GATEWAY (Uvicorn — Port 8000, CORS Enabled)",
            fontsize=9.2, fontweight="bold", color="#92400e", va="center")
    draw_box(ax, 0.6, 4.72, 2.25, 0.62, "GET /api/cases", "Curated Target Catalog", fc="white", ec=C_AMBER_BD, title_size=8.2, sub_size=7.1)
    draw_box(ax, 3.10, 4.72, 2.50, 0.62, "POST /api/analyze/{case_id}", "Executes Stages 1–5 + S6 Meta", fc="white", ec=C_AMBER_BD, title_size=8.2, sub_size=7.1)
    draw_box(ax, 5.85, 4.72, 2.25, 0.62, "POST /api/chat", "Grounded Copilot Q&A", fc="white", ec=C_AMBER_BD, title_size=8.2, sub_size=7.1)
    draw_box(ax, 8.35, 4.72, 2.25, 0.62, "WS /ws/sandbox", "Live 500-Orbit Perturbations", fc="white", ec=C_AMBER_BD, title_size=8.2, sub_size=7.1)

    # Tier 3: 6-Stage Astrophysics & AI Engine
    t3 = FancyBboxPatch((0.4, 2.25), 10.4, 1.85, boxstyle="round,pad=0.04,rounding_size=0.15",
                        fc=C_TEAL_BG, ec=C_TEAL_BD, lw=1.3, zorder=1)
    ax.add_patch(t3)
    ax.text(0.6, 3.92, "TIER 3: 6-STAGE ASTROPHYSICS, GUARDRAILS & AI COPILOT ENGINE (backend/pipeline.py)",
            fontsize=9.2, fontweight="bold", color="#115e59", va="center")
    draw_box(ax, 0.6, 2.42, 1.85, 1.28, "Stage 1: Detrending", "Savitzky-Golay (3-MAD)\nCentroid < 0.05 px\nQuality Flag Gate", fc="white", ec=C_TEAL_BD, title_size=8.1, sub_size=6.9)
    draw_box(ax, 2.62, 2.42, 1.95, 1.28, "Stage 2: MoE Triage", "Astropy BLS Transit\nAmplified Microlens\nIsolationForest + TTV", fc="white", ec=C_TEAL_BD, title_size=8.1, sub_size=6.9)
    draw_box(ax, 4.74, 2.42, 1.98, 1.28, "Stage 3: Guardrails", "Roche Tidal Limit\nHill Spacing (>3.5 r_H)\n4-Branch Autopsy*", fc="white", ec=C_TEAL_BD, title_size=8.1, sub_size=6.9)
    draw_box(ax, 6.89, 2.42, 1.85, 1.28, "Stage 4: REBOUND", "IAS15 (500 Orbits)\nMEGNO ⟨Y⟩ Chaos\n2:1 MMR Injection", fc="white", ec=C_TEAL_BD, title_size=8.1, sub_size=6.9)
    draw_box(ax, 8.91, 2.42, 1.69, 1.28, "Stage 5: Synthesis", "Vault ≥ 3 Trigger\nGemini API + Offline\nJWST Prescription", fc="white", ec=C_TEAL_BD, title_size=8.1, sub_size=6.9)

    # Tier 4: Persistence & External TAP Layer
    t4 = FancyBboxPatch((0.4, 0.35), 10.4, 1.45, boxstyle="round,pad=0.04,rounding_size=0.15",
                        fc=C_PURPLE_BG, ec=C_PURPLE_BD, lw=1.3, zorder=1)
    ax.add_patch(t4)
    ax.text(0.6, 1.62, "TIER 4: PERSISTENCE, ANOMALY VAULT & LAYER 0 SKY MEMORY TAP LAYER",
            fontsize=9.2, fontweight="bold", color="#4c1d95", va="center")
    draw_box(ax, 0.6, 0.52, 2.45, 0.88, "Benchmark Datasets", "backend/data/CASE_*.json\n(5 Curated Targets) [Verified]", fc="white", ec=C_PURPLE_BD, title_size=8.3, sub_size=7.0)
    draw_box(ax, 3.25, 0.52, 2.35, 0.88, "Cold Case Anomaly Vault", "anomaly_vault.json (AV-001..005)\n8D Cosine ≥ 0.85 [Verified/Plan*]", fc="white", ec=C_PURPLE_BD, title_size=8.3, sub_size=7.0)
    draw_box(ax, 5.80, 0.52, 2.40, 0.88, "SQLite WAL Sky Memory*", "sky_memory.db (6-Table Schema)\nHEALPix + RUWE Cache [Planned]", fc="white", ec=C_PURPLE_BD, title_size=8.3, sub_size=7.0)
    draw_box(ax, 8.40, 0.52, 2.20, 0.88, "Cloud LLM & TAP Feeds", "Google Gemini 2.5 Flash\nNASA Archive / Gaia DR3*", fc="white", ec=C_PURPLE_BD, title_size=8.3, sub_size=7.0)

    # Arrows between tiers
    for x_pos, lbl in [(1.72, "REST"), (4.35, "HTTP/JSON"), (6.95, "POST"), (9.47, "WebSocket")]:
        draw_arrow(ax, (x_pos, 6.15), (x_pos, 5.70), label=lbl, lw=1.2)
    for x_pos in [1.72, 4.35, 6.95, 9.47]:
        draw_arrow(ax, (x_pos, 4.55), (x_pos, 4.10), lw=1.2)
    draw_arrow(ax, (2.45, 3.06), (2.62, 3.06), lw=1.1)
    draw_arrow(ax, (4.57, 3.06), (4.74, 3.06), lw=1.1)
    draw_arrow(ax, (6.72, 3.06), (6.89, 3.06), lw=1.1)
    draw_arrow(ax, (8.74, 3.06), (8.91, 3.06), lw=1.1)
    for x_pos, lbl in [(1.82, "Load JSON"), (4.42, "Match ≥ 3"), (7.00, "Cache*"), (9.50, "API/TAP*")]:
        draw_arrow(ax, (x_pos, 2.25), (x_pos, 1.80), label=lbl, lw=1.1, style="<|-|>")

    ax.text(0.45, 0.04, "* Note: Local JSON datasets, Stages 1–6, REBOUND IAS15, and Gemini/Fallback are Verified; Layer 0 TAP, 8D vector index, & SQLite WAL cache are Blueprint/Planned.",
            fontsize=7.3, style="italic", color=C_MUTED)
    save_fig(fig, "fig_3_1_system_architecture.png")


# ---------------------------------------------------------------------------
# Figure 3.2: UML Use Case Diagram
# ---------------------------------------------------------------------------
def gen_fig_3_2():
    fig, ax = new_fig(10.5, 7.6, "COSMOHUNT — UML USE CASE DIAGRAM", xlim=(0, 10.5), ylim=(-0.05, 8.00))

    # System boundary
    sb = patches.Rectangle((2.5, 0.45), 5.5, 6.4, facecolor="#fafcff", edgecolor=C_NAVY, lw=1.6, zorder=1)
    ax.add_patch(sb)
    ax.text(5.25, 6.62, "CosmoHunt Platform Boundary", ha="center", va="center",
            fontsize=10.5, fontweight="bold", color=C_NAVY, zorder=2)

    use_cases = [
        (5.25, 6.05, "Select Benchmark Target / Sector"),
        (5.25, 5.45, "Execute 6-Stage Discovery Pipeline"),
        (5.25, 4.85, "Inspect Light Curves & Phase-Folded Flux"),
        (5.25, 4.25, "Audit Stage 1–5 Execution Dossiers"),
        (5.25, 3.65, "Trigger 4-Branch Failure Autopsy Router*"),
        (5.25, 3.05, "Explore 3D WebGL Twin & Rogue Injector"),
        (5.25, 2.45, "Query Grounded AI Mission Copilot"),
        (5.25, 1.85, "Export Executive Discovery Report (PDF)"),
        (5.25, 1.25, "Seed Benchmark Data & Anomaly Vault"),
        (5.25, 0.72, "Configure Gemini Key & TAP Cache Health"),
    ]
    for cx, cy, txt in use_cases:
        el = Ellipse((cx, cy), 4.4, 0.44, facecolor=C_BLUE_BG, edgecolor=C_BLUE_BD, lw=1.1, zorder=2)
        ax.add_patch(el)
        ax.text(cx, cy, txt, ha="center", va="center", fontsize=8.3, color=C_DARK, fontweight="medium", zorder=3)

    # Actors
    draw_stick_actor(ax, 1.1, 5.1, "Astrophysics\nResearcher", scale=0.9)
    draw_stick_actor(ax, 1.1, 2.3, "Student /\nEducator", scale=0.9)
    draw_stick_actor(ax, 9.4, 2.0, "System\nOperator", scale=0.9)

    for _, cy, _ in use_cases[:8]:
        ax.plot([1.45, 3.05], [5.15, cy], color=C_MUTED, lw=0.95, zorder=1)

    for idx in [0, 1, 2, 3, 5, 6, 7]:
        cy = use_cases[idx][1]
        ax.plot([1.45, 3.05], [2.35, cy], color=C_TEAL_BD, lw=0.9, ls="--", zorder=1)

    for idx in [1, 8, 9]:
        cy = use_cases[idx][1]
        ax.plot([9.05, 7.45], [2.05, cy], color=C_AMBER_BD, lw=1.0, zorder=1)

    ax.text(5.25, 0.14, "Solid lines: Researcher & Operator primary associations | Dashed teal lines: Student / Educator exploration flows (*Planned v2.0 extension)",
            ha="center", fontsize=7.5, style="italic", color=C_MUTED)
    save_fig(fig, "fig_3_2_use_case.png")


# ---------------------------------------------------------------------------
# Figure 3.3: UML Activity Diagram
# ---------------------------------------------------------------------------
def gen_fig_3_3():
    fig, ax = new_fig(12.0, 9.8, "UML ACTIVITY DIAGRAM — 6-STAGE PIPELINE & FAILURE AUTOPSY", xlim=(0, 12.0), ylim=(0.0, 10.35))

    cx = 7.4  # Shifted right to give generous horizontal clearance around Stage 3 Failure Autopsy*

    # Start node
    ax.add_patch(Circle((cx, 9.35), 0.14, facecolor=C_DARK, edgecolor=C_DARK, zorder=4))
    draw_arrow(ax, (cx, 9.21), (cx, 8.82))

    # Stage 1
    draw_box(ax, 4.6, 8.00, 5.6, 0.80, "Stage 1: Ingestion & Savitzky-Golay Detrending",
             "Mask > 3×MAD excursions; deg-3 SG filter; verify centroid < 0.05 px & flags = 0",
             fc=C_BLUE_BG, ec=C_BLUE_BD, title_size=8.6, sub_size=7.0)
    draw_arrow(ax, (cx, 8.00), (cx, 7.62))

    # Stage 2
    draw_box(ax, 4.3, 6.76, 6.2, 0.84, "Stage 2: Mixture-of-Experts (MoE) Parallel Triage",
             "Stream A: BoxLeastSquares | Stream B: Amplified Spike (Z > 6.5) | Stream C: IsolationForest",
             fc=C_BLUE_BG, ec=C_BLUE_BD, title_size=8.6, sub_size=6.9)
    draw_arrow(ax, (cx, 6.76), (cx, 6.38))

    # Stage 3
    draw_box(ax, 4.4, 5.54, 6.0, 0.82, "Stage 3: Deterministic Astropy Physics Guardrails",
             "Evaluate Roche Limit (a > d_roche), Hill Spacing (> 3.5 r_H), Bulk Density (< 25 g/cm³)",
             fc=C_TEAL_BG, ec=C_TEAL_BD, title_size=8.6, sub_size=6.9)
    draw_arrow(ax, (cx, 5.54), (cx, 5.18))

    # Decision Diamond: Guardrails Passed?
    diam = Polygon([[cx, 5.18], [cx + 1.25, 4.64], [cx, 4.10], [cx - 1.25, 4.64]],
                   facecolor=C_AMBER_BG, edgecolor=C_AMBER_BD, lw=1.3, zorder=3)
    ax.add_patch(diam)
    ax.text(cx, 4.64, "Guardrails\nPassed?", ha="center", va="center", fontsize=8.3, fontweight="bold", color=C_DARK, zorder=4)

    # Branch NO -> Failure Autopsy (generous gap x=3.20..6.15)
    draw_arrow(ax, (cx - 1.25, 4.64), (3.25, 4.64), label="NO (REJECT)", label_pos=(0.0, 0.24), color=C_RED_BD)
    draw_box(ax, 0.30, 3.48, 2.95, 1.92, "Stage 3 Failure Autopsy*",
             "Dissect root cause:\n• ERR_S1_NOISE_LEAK\n• ERR_S2_ML_MISCLASS\n• ESC_HIDDEN_BODY\n• ESC_EXTREME_PHYS",
             fc=C_RED_BG, ec=C_RED_BD, header_band=True, title_size=8.1, sub_size=7.0)
    # Skip S4 line routed cleanly down the left margin to Stage 5
    ax.plot([1.77, 1.77], [3.48, 1.72], color=C_RED_BD, lw=1.2, zorder=2)
    draw_arrow(ax, (1.77, 1.72), (4.5, 1.72), label="Skip Stage 4", label_pos=(0.0, 0.22), color=C_RED_BD)

    # Branch YES -> Stage 4
    draw_arrow(ax, (cx, 4.10), (cx, 3.45), label="YES (PASS)", label_pos=(0.62, 0.02), color=C_TEAL_BD)
    draw_box(ax, 4.55, 2.55, 5.7, 0.88, "Stage 4: REBOUND IAS15 (500-Orbit N-Body)",
             "Compute MEGNO ⟨Y⟩ & eccentricity timelapse; if TTV ≥ 2.0 min, inject 2:1 MMR",
             fc=C_TEAL_BG, ec=C_TEAL_BD, title_size=8.6, sub_size=6.9)

    # Escalation dashed arrow cleanly routed through the open x=3.25..4.55 gap
    draw_arrow(ax, (3.25, 3.80), (4.55, 2.98), label="ESC_HIDDEN_BODY*", ls="--", color=C_PURPLE_BD, label_pos=(-0.05, 0.42), rad=0.18)

    # Merge to Stage 5
    draw_arrow(ax, (cx, 2.55), (cx, 2.15))

    draw_box(ax, 4.5, 1.30, 5.8, 0.84, "Stage 5: Anomaly Vault & Abductive Synthesis",
             "Check ≥ 3 Vault matches (cosine ≥ 0.85); invoke Gemini Flash or offline fallback",
             fc=C_PURPLE_BG, ec=C_PURPLE_BD, title_size=8.6, sub_size=6.9)
    draw_arrow(ax, (cx, 1.30), (cx, 0.98))

    draw_box(ax, 4.5, 0.24, 5.8, 0.72, "Stage 6: 3D WebGL Digital Twin & Sandbox Ready",
             "Stream 3D orbits + phase-folded flux; bind WebSocket /ws/sandbox perturbations",
             fc=C_BLUE_BG, ec=C_BLUE_BD, title_size=8.6, sub_size=6.9)

    # End node
    ax.add_patch(Circle((11.15, 0.60), 0.16, facecolor="white", edgecolor=C_DARK, lw=1.4, zorder=4))
    ax.add_patch(Circle((11.15, 0.60), 0.09, facecolor=C_DARK, edgecolor=C_DARK, zorder=5))
    draw_arrow(ax, (10.3, 0.60), (10.99, 0.60))

    save_fig(fig, "fig_3_3_activity.png")


# ---------------------------------------------------------------------------
# Figure 3.4: UML Sequence Diagram
# ---------------------------------------------------------------------------
def gen_fig_3_4():
    fig, ax = new_fig(11.2, 8.3, "UML SEQUENCE DIAGRAM — TARGET ANALYSIS, AUTOPSY ESCALATION & AI COPILOT", xlim=(0, 11.2), ylim=(0.3, 8.70))

    actors = [
        (1.00, "Researcher\n(Browser)"),
        (2.95, "React 3D\nDashboard"),
        (4.95, "FastAPI\nASGI API"),
        (6.95, "Pipeline &\nREBOUND"),
        (8.85, "Data / Vault\n& Cache"),
        (10.40, "Gemini AI /\nFallback"),
    ]
    top_y = 7.65
    bot_y = 0.55

    for x, lbl in actors:
        draw_box(ax, x - 0.68, top_y - 0.32, 1.36, 0.56, lbl, fc=C_BLUE_BG, ec=C_NAVY, title_size=8.0)
        ax.plot([x, x], [top_y - 0.34, bot_y], color=C_SLATE_BD, lw=1.0, ls="--", zorder=1)

    msgs = [
        (0, 1, 6.90, "1. Select Target & Click Run Pipeline", "-"),
        (1, 2, 6.55, "2. POST /api/analyze/{case_id}", "-"),
        (2, 3, 6.20, "3. run_pipeline(case_id)", "-"),
        (3, 4, 5.85, "4. load_case() [JSON / SQLite*]", "-"),
        (4, 3, 5.50, "5. Light Curve + Stellar Params", "--"),
        (3, 3, 5.12, "6. Stage 1 Detrending + Stage 2 MoE + Stage 3 Guardrails", "-"),
    ]
    for a, b, y, txt, ls in msgs:
        xa, xb = actors[a][0], actors[b][0]
        if a == b:
            ax.plot([xa, xa + 0.45, xa + 0.45, xa], [y, y, y - 0.24, y - 0.24], color=C_DARK, lw=1.1)
            draw_arrow(ax, (xa + 0.1, y - 0.24), (xa, y - 0.24), lw=1.1)
            ax.text(xa + 0.50, y - 0.10, txt, fontsize=7.5, va="center", color=C_DARK, zorder=7,
                    bbox=dict(boxstyle="round,pad=0.12", fc="white", ec="none"))
        else:
            draw_arrow(ax, (xa, y), (xb, y), label=txt, ls=ls, label_pos=(0, 0.14), label_size=7.4)

    # Alt frame for Stage 3 Pass / Escalate vs Reject
    alt = patches.Rectangle((4.40, 3.12), 6.45, 1.58, facecolor="#f8fafc", edgecolor=C_AMBER_BD, lw=1.1, ls="-", zorder=0)
    ax.add_patch(alt)
    ax.text(4.50, 4.54, "alt [Stage 3 PASS or ESC_HIDDEN_BODY* vs. REJECT]", fontsize=7.5, fontweight="bold", color="#92400e",
            bbox=dict(boxstyle="round,pad=0.08", fc="#f8fafc", ec="none"), zorder=7)
    draw_arrow(ax, (6.95, 4.24), (8.85, 4.24), label="7a. REBOUND IAS15 (500 orb) + Vault Match (≥ 3)", label_pos=(0, 0.14), label_size=7.2)
    draw_arrow(ax, (6.95, 3.82), (10.40, 3.82), label="7b. Synthesize Hypothesis (if ≥ 3 matches)", label_pos=(0, 0.14), label_size=7.2)
    draw_arrow(ax, (10.40, 3.40), (6.95, 3.40), label="7c. Structured Report / Fallback", ls="--", label_pos=(0, 0.14), label_size=7.2)

    # Return JSON & Reveal
    draw_arrow(ax, (6.95, 2.80), (4.95, 2.80), label="8. Stages 1–5 Telemetry & Dossiers", ls="--", label_pos=(0, 0.14), label_size=7.3)
    draw_arrow(ax, (4.95, 2.44), (2.95, 2.44), label="9. 200 OK JSON (+ Stage 6 Ready)", ls="--", label_pos=(0, 0.14), label_size=7.3)
    draw_arrow(ax, (2.95, 2.08), (1.00, 2.08), label="10. Render 3D Twin & Light Curves", ls="--", label_pos=(0, 0.14), label_size=7.3)

    # Copilot Query
    draw_arrow(ax, (1.00, 1.66), (2.95, 1.66), label="11. Ask Copilot Question", label_pos=(0, 0.13), label_size=7.3)
    draw_arrow(ax, (2.95, 1.34), (4.95, 1.34), label="12. POST /api/chat {case_id, question}", label_pos=(0, 0.13), label_size=7.3)
    draw_arrow(ax, (4.95, 1.02), (10.40, 1.02), label="13. Grounded Prompt → Gemini / Offline Heuristic", label_pos=(0, 0.13), label_size=7.3)
    draw_arrow(ax, (10.40, 0.70), (1.00, 0.70), label="14. Grounded Answer + Engine Tag", ls="--", label_pos=(0, 0.13), label_size=7.3)

    save_fig(fig, "fig_3_4_sequence.png")


# ---------------------------------------------------------------------------
# Figure 3.5: DFD Level 0 (Context Diagram)
# ---------------------------------------------------------------------------
def gen_fig_3_5():
    fig, ax = new_fig(10.8, 6.8, "DATA FLOW DIAGRAM — LEVEL 0 (CONTEXT DIAGRAM)", xlim=(-0.15, 10.95), ylim=(0.2, 7.25))

    # Central process (Yourdon-DeMarco circle)
    center = Circle((5.4, 3.25), 1.28, facecolor=C_BLUE_BG, edgecolor=C_NAVY, lw=1.8, zorder=2)
    ax.add_patch(center)
    ax.text(5.4, 3.25, "0.0\nCOSMOHUNT\nCOSMIC\nSEISMOMETER", ha="center", va="center",
            fontsize=9.6, fontweight="bold", color=C_DARK, zorder=3)

    # External entities (rectangles) placed with generous clearance
    draw_box(ax, 0.15, 4.70, 2.20, 0.85, "Astrophysics\nResearcher", fc="white", ec=C_DARK, rounding=0.03, title_size=8.8)
    draw_box(ax, 0.15, 0.75, 2.20, 0.85, "Student /\nEducator", fc="white", ec=C_DARK, rounding=0.03, title_size=8.8)
    draw_box(ax, 8.45, 4.70, 2.20, 0.85, "Google Gemini\nLLM API", fc="white", ec=C_DARK, rounding=0.03, title_size=8.8)
    draw_box(ax, 8.45, 0.75, 2.20, 0.85, "NASA Exoplanet\n& Gaia DR3 TAP*", fc="white", ec=C_DARK, rounding=0.03, title_size=8.8)
    draw_box(ax, 4.35, 5.55, 2.10, 0.65, "System Operator", fc="white", ec=C_DARK, rounding=0.03, title_size=8.8)

    # Curved flows with labels offset clearly away from actor boxes and arrows
    draw_arrow(ax, (2.35, 5.15), (4.35, 4.00), label="Target ID, Perturbations,\nCopilot Queries", rad=-0.16, label_pos=(0.25, 0.45), label_size=7.4)
    draw_arrow(ax, (4.15, 3.62), (2.35, 4.75), label="Dossiers, 3D Twin,\nJWST Report", rad=-0.16, label_pos=(-0.22, -0.45), label_size=7.4)

    draw_arrow(ax, (2.35, 1.45), (4.20, 2.65), label="Sandbox Sliders, Q&A", rad=-0.16, label_pos=(-0.15, 0.42), label_size=7.4)
    draw_arrow(ax, (4.40, 2.25), (2.35, 1.05), label="Tooltips, Light Curves,\nMEGNO Score", rad=-0.16, label_pos=(0.22, -0.45), label_size=7.4)

    draw_arrow(ax, (5.40, 5.55), (5.40, 4.53), label="Seed / Env Config", label_pos=(0.0, 0.04), label_size=7.4)

    draw_arrow(ax, (6.45, 3.98), (8.45, 5.15), label="Grounded Prompt", rad=-0.16, label_pos=(0.20, 0.34), label_size=7.4)
    draw_arrow(ax, (8.45, 4.75), (6.65, 3.60), label="JSON Synthesis / Answer", rad=-0.16, label_pos=(0.25, -0.42), label_size=7.4)

    draw_arrow(ax, (6.50, 2.55), (8.45, 1.45), label="Cone Search Query*", ls="--", rad=-0.16, label_pos=(0.25, 0.40), label_size=7.4)
    draw_arrow(ax, (8.45, 1.05), (6.25, 2.20), label="Ephemerides & RUWE*", ls="--", rad=-0.16, label_pos=(-0.22, -0.44), label_size=7.4)

    save_fig(fig, "fig_3_5_dfd_level0.png")


# ---------------------------------------------------------------------------
# Figure 3.6: DFD Level 1
# ---------------------------------------------------------------------------
def gen_fig_3_6():
    fig, ax = new_fig(11.6, 8.4, "DATA FLOW DIAGRAM — LEVEL 1 (SYSTEM DECOMPOSITION)", xlim=(-0.55, 11.45), ylim=(-0.15, 8.80))

    # External entities
    draw_box(ax, 0.45, 6.45, 2.05, 0.72, "Researcher /\nStudent", fc="white", ec=C_DARK, rounding=0.03, title_size=8.5)
    draw_box(ax, 8.85, 6.45, 2.05, 0.72, "Google Gemini\nAPI", fc="white", ec=C_DARK, rounding=0.03, title_size=8.5)
    draw_box(ax, 8.85, 0.55, 2.05, 0.72, "NASA / Gaia\nTAP Feeds*", fc="white", ec=C_DARK, rounding=0.03, title_size=8.5)

    # Processes arranged cleanly with non-crossing topology
    procs = [
        (3.85, 6.30, "1.0\nIngest &\nDetrend"),
        (6.45, 6.30, "2.0\nMoE Signal\nTriage"),
        (6.45, 3.65, "3.0\nGuardrails\n& Autopsy"),
        (4.05, 3.65, "4.0\nREBOUND\n& Sandbox"),
        (9.05, 3.65, "5.0\nAbductive AI\n& Copilot"),
        (1.48, 3.65, "6.0\n3D Twin\nRenderer"),
    ]
    for px, py, plbl in procs:
        c = Circle((px, py), 0.74, facecolor=C_BLUE_BG, edgecolor=C_NAVY, lw=1.4, zorder=2)
        ax.add_patch(c)
        ax.text(px, py, plbl, ha="center", va="center", fontsize=8.0, fontweight="bold", color=C_DARK, zorder=3)

    # Open-ended data stores
    def draw_store(x, y, w, h, label):
        ax.plot([x, x + w], [y + h, y + h], color=C_TEAL_BD, lw=1.6, zorder=2)
        ax.plot([x, x + w], [y, y], color=C_TEAL_BD, lw=1.6, zorder=2)
        ax.plot([x, x], [y, y + h], color=C_TEAL_BD, lw=1.6, zorder=2)
        ax.add_patch(patches.Rectangle((x, y), w, h, fc=C_TEAL_BG, ec="none", zorder=1))
        ax.text(x + w / 2, y + h / 2, label, ha="center", va="center", fontsize=8.0, fontweight="bold", color=C_DARK, zorder=3)

    draw_store(2.15, 0.62, 3.00, 0.56, "D1: Benchmark / Sky Memory*")
    draw_store(5.65, 0.62, 2.85, 0.56, "D2: Cold Case Anomaly Vault")

    # Flows (all non-overlapping and cleanly inside expanded xlim)
    draw_arrow(ax, (2.50, 6.80), (3.13, 6.45), label="case_id", label_pos=(0, 0.22), label_size=7.4)
    draw_arrow(ax, (4.59, 6.30), (5.71, 6.30), label="detrended", label_pos=(0, 0.18), label_size=7.4)
    draw_arrow(ax, (6.45, 5.56), (6.45, 4.39), label="BLS/ML cand", label_pos=(0.58, 0.0), label_size=7.4)
    draw_arrow(ax, (5.71, 3.65), (4.79, 3.65), label="PASS / ESC*", label_pos=(0, 0.18), label_size=7.4)
    draw_arrow(ax, (3.31, 3.65), (2.22, 3.65), label="orbits", label_pos=(0, 0.18), label_size=7.4)
    draw_arrow(ax, (1.48, 4.39), (1.48, 6.45), label="3D Twin + Dossiers", label_pos=(-0.20, 0.0), label_size=7.4)

    # 3.0/4.0 -> 5.0 (curve cleanly below 3.0)
    draw_arrow(ax, (4.65, 3.12), (8.45, 3.12), label="MEGNO + Autopsy Verdict", rad=0.22, label_pos=(0, -0.44), label_size=7.3)
    draw_arrow(ax, (9.35, 4.35), (9.80, 6.45), label="prompt / reply", style="<|-|>", label_pos=(-0.42, 0.0), label_size=7.4)

    # Store connections (route load LC cleanly between 6.0 and 4.0)
    draw_arrow(ax, (4.05, 1.18), (4.05, 2.91), label="read state", label_pos=(0.52, 0.0), label_size=7.2)
    draw_arrow(ax, (2.85, 1.18), (3.30, 5.78), label="load LC", rad=-0.16, label_pos=(-0.38, 1.18), label_size=7.2)
    draw_arrow(ax, (8.65, 3.00), (7.35, 1.18), label="match ≥ 3", style="<|-|>", label_pos=(0.50, 0.0), label_size=7.3)
    draw_arrow(ax, (3.65, 0.62), (8.85, 0.62), label="TAP cone search*", ls="--", rad=0.14, style="<|-|>", label_pos=(0.0, -0.34), label_size=7.2, label_pad=0.24)

    save_fig(fig, "fig_3_6_dfd_level1.png")


# ---------------------------------------------------------------------------
# Figure 3.7: Entity-Relationship Diagram (6-Table SQLite Schema)
# ---------------------------------------------------------------------------
def gen_fig_3_7():
    fig, ax = new_fig(11.0, 7.8, "ENTITY-RELATIONSHIP DIAGRAM (COSMOHUNT SQLITE WAL SCHEMA)", xlim=(0, 11.0), ylim=(0.0, 8.20))

    draw_box(ax, 0.45, 4.45, 3.0, 2.55, "targets",
             "PK  target_id : TEXT\n"
             "UQ  target_name : TEXT\n"
             "    sector : TEXT\n"
             "    ra_deg, dec_deg : REAL\n"
             "    mass_solar, radius_solar : REAL\n"
             "    gaia_ruwe, dilution : REAL\n"
             "    last_synced_utc : TEXT",
             fc="#f8fafc", ec=C_NAVY, header_band=True, title_size=9.2, sub_size=7.5)

    draw_box(ax, 4.00, 4.45, 3.0, 2.55, "light_curves",
             "PK  lc_id : INTEGER\n"
             "FK  target_id → targets\n"
             "    n_cadences : INTEGER\n"
             "    duration_days : REAL\n"
             "    rms_ppm : REAL\n"
             "    max_dx_px, max_dy_px : REAL\n"
             "    detrended_blob : TEXT",
             fc="#f8fafc", ec=C_BLUE_BD, header_band=True, title_size=9.2, sub_size=7.5)

    draw_box(ax, 7.55, 4.45, 3.0, 2.55, "transit_candidates",
             "PK  cand_id : INTEGER\n"
             "FK  lc_id → light_curves\n"
             "    classification : TEXT\n"
             "    bls_period_d, bls_snr : REAL\n"
             "    upward_sigma, iso_frac : REAL\n"
             "    roche_au, density_gcc : REAL\n"
             "    guardrail_status : TEXT",
             fc="#f8fafc", ec=C_TEAL_BD, header_band=True, title_size=9.2, sub_size=7.5)

    draw_box(ax, 0.45, 0.75, 3.0, 2.55, "copilot_sessions",
             "PK  session_id : INTEGER\n"
             "FK  target_id → targets\n"
             "    question : TEXT\n"
             "    answer_text : TEXT\n"
             "    engine_used : TEXT\n"
             "    grounded_megno : REAL\n"
             "    created_utc : TEXT",
             fc="#f8fafc", ec=C_PURPLE_BD, header_band=True, title_size=9.2, sub_size=7.5)

    draw_box(ax, 4.00, 0.75, 3.0, 2.55, "cold_case_anomalies",
             "PK  vault_id : TEXT\n"
             "FK  target_id → targets\n"
             "    galactic_sector : TEXT\n"
             "    anomaly_signature : TEXT\n"
             "    ttv_minutes, sigma : REAL\n"
             "    feature_vec_8d : TEXT\n"
             "    autopsy_branch : TEXT",
             fc="#f8fafc", ec=C_RED_BD, header_band=True, title_size=9.2, sub_size=7.5)

    draw_box(ax, 7.55, 0.75, 3.0, 2.55, "stability_runs",
             "PK  run_id : INTEGER\n"
             "FK  cand_id → transit_candidates\n"
             "    integrator : TEXT (IAS15)\n"
             "    orbits_integrated : INTEGER\n"
             "    megno_base, megno_post : REAL\n"
             "    hidden_body_injected : INT\n"
             "    verdict, mc_100kyr : TEXT",
             fc="#f8fafc", ec=C_AMBER_BD, header_band=True, title_size=9.2, sub_size=7.5)

    # Relationships
    draw_arrow(ax, (3.45, 5.72), (4.00, 5.72), label="1 : N", label_pos=(0, 0.18), lw=1.3)
    draw_arrow(ax, (7.00, 5.72), (7.55, 5.72), label="1 : N", label_pos=(0, 0.18), lw=1.3)
    draw_arrow(ax, (9.05, 4.45), (9.05, 3.30), label="1 : N", label_pos=(0.35, 0), lw=1.3)
    draw_arrow(ax, (1.95, 4.45), (1.95, 3.30), label="1 : N", label_pos=(0.35, 0), lw=1.3)
    draw_arrow(ax, (3.00, 4.45), (4.45, 3.30), label="1 : N", label_pos=(-0.2, 0.15), lw=1.3)

    ax.text(5.5, 0.20, "Schema Status: targets/light_curves/candidates/stability_runs currently serialized as JSON in backend/data/*.json; SQLite WAL tables represent the v2.0 persistence target.",
            ha="center", fontsize=7.6, style="italic", color=C_MUTED)
    save_fig(fig, "fig_3_7_er_diagram.png")


# ---------------------------------------------------------------------------
# Figure 3.8: 4-Branch Stage 3 Failure Autopsy & Hidden-Body Escalation Router
# ---------------------------------------------------------------------------
def gen_fig_3_8():
    fig, ax = new_fig(13.0, 8.6, "STAGE 3 FAILURE AUTOPSY & 4-BRANCH HIDDEN-BODY ESCALATION ROUTER", xlim=(0, 13.0), ylim=(0.0, 9.05))

    # Root trigger
    draw_box(ax, 4.1, 7.30, 4.8, 0.82, "Stage 3 Guardrail Flag / Rejection Event",
             "Inputs: Stage 1 Telemetry (RMS, dx/dy), Stage 2 MoE Scores,\nStage 3 Roche/Hill/Density & Gaia RUWE*",
             fc=C_AMBER_BG, ec=C_AMBER_BD, title_size=9.4, sub_size=7.6)

    # Decision Router Diamond
    diam = Polygon([[6.5, 6.90], [8.0, 6.28], [6.5, 5.66], [5.0, 6.28]],
                   facecolor=C_BLUE_BG, edgecolor=C_NAVY, lw=1.4, zorder=3)
    ax.add_patch(diam)
    ax.text(6.5, 6.28, "Rejection Attribution\nRouter", ha="center", va="center", fontsize=8.8, fontweight="bold", color=C_DARK, zorder=4)
    draw_arrow(ax, (6.5, 7.30), (6.5, 6.90))

    # 4 Branches across x (expanded widths so headers & symbols never clip)
    branches = [
        (0.25, C_BLUE_BD, C_BLUE_BG,
         "Branch 1: ERR_S1_NOISE_LEAK\n(Stellar Spot / Telemetry Drift)",
         "Trigger:\n• a < d_roche AND\n• (centroid > 0.15 px OR\n  high baseline RMS / spot mod)\n\n"
         "Probe:\n• Correlate dip timestamps vs.\n  thruster & spot rotation\n\n"
         "Action:\n• Re-queue to Stage 1 with\n  tighter Savitzky-Golay mask\n• Log discarded artifact",
         "Stage 1 Re-Detrend"),
        (3.45, C_AMBER_BD, C_AMBER_BG,
         "Branch 2: ERR_S2_ML_MISCLASS\n(Grazing Transit / EB Blend)",
         "Trigger:\n• ρ_p > 15–25 g/cm³ OR\n• V-shape τ/T > 0.45 OR\n• Odd-even σ_OE > 3.0\n\n"
         "Probe:\n• Check phase-0.5 secondary\n  eclipse & V-vs-U geometry\n\n"
         "Action:\n• Reclassify as Eclipsing\n  Binary; bypass Stage 4\n• Log hard negative feedback",
         "Archive False Positive"),
        (6.65, C_TEAL_BD, C_TEAL_BG,
         "Branch 3: ESC_HIDDEN_BODY\n(TTV Dynamical Perturbation)",
         "Trigger:\n• Hill spacing < 3.5 r_H OR\n• TTV O−C ≥ 2.0 min OR\n• Gaia RUWE > 1.4 (clean S1)\n\n"
         "Probe:\n• Inverse REBOUND search\n  over 2:1 & 3:2 MMR\n\n"
         "Action:\n• PROMOTE to Stage 4 Solver\n• Inject perturber & verify\n  ⟨Y⟩ → ~2.0 + JWST brief",
         "Stage 4 Perturber Fit"),
        (9.85, C_PURPLE_BD, C_PURPLE_BG,
         "Branch 4: ESC_EXTREME_PHYS\n(Unmodeled Compact / Cold Case)",
         "Trigger:\n• ML confidence > 98% AND\n• Clean S1 & low RUWE, yet\n  violates Roche/density\n\n"
         "Probe:\n• Test USP disintegrating\n  body or microlens remnant\n\n"
         "Action:\n• Quarantine in Stage 5\n  Cold Case Anomaly Vault\n• Cosine similarity ≥ 0.85 (≥ 3)",
         "Stage 5 Anomaly Vault"),
    ]

    bw = 2.90
    for bx, ec, fc, title, body, dest in branches:
        cx = bx + bw / 2
        ax.plot([6.5, cx], [5.66, 5.26], color=ec, lw=1.2, zorder=1)
        draw_arrow(ax, (cx, 5.26), (cx, 4.92), color=ec, lw=1.2)
        draw_box(ax, bx, 1.38, bw, 3.52, title, body, fc=fc, ec=ec, header_band=True, band_h=0.52, title_size=7.6, sub_size=7.3)
        draw_arrow(ax, (cx, 1.38), (cx, 0.94), color=ec, lw=1.2)
        draw_box(ax, bx + 0.18, 0.34, bw - 0.36, 0.56, dest, fc="white", ec=ec, title_size=8.2)

    save_fig(fig, "fig_3_8_autopsy_router.png")


if __name__ == "__main__":
    gen_fig_3_1()
    gen_fig_3_2()
    gen_fig_3_3()
    gen_fig_3_4()
    gen_fig_3_5()
    gen_fig_3_6()
    gen_fig_3_7()
    gen_fig_3_8()
    print("All 8 diagrams generated successfully.")
