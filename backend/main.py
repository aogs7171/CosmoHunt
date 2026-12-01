"""CosmoHunt FastAPI Server (REST + WebSocket /ws/sandbox)."""

from __future__ import annotations

import json
import math
from typing import Any, Dict, List, Optional

import astropy.constants as const
import rebound
from fastapi import FastAPI, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from pipeline import DATA_DIR, load_case, run_chat_assistant, run_pipeline

app = FastAPI(title="CosmoHunt API", version="1.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class ChatRequest(BaseModel):
    case_id: str
    question: str


@app.get("/api/cases")
def get_cases() -> Dict[str, List[Dict[str, Any]]]:
    """Return metadata for all curated benchmark cases."""
    cases: List[Dict[str, Any]] = []
    for path in sorted(DATA_DIR.glob("CASE_*.json")):
        data = json.loads(path.read_text())
        cases.append(
            {
                "case_id": data.get("case_id", path.stem),
                "target_name": data.get("target_name", path.stem),
                "sector": data.get("sector", "Unknown"),
                "description": data.get("description", ""),
            }
        )
    return {"cases": cases}


@app.post("/api/analyze/{case_id}")
def analyze_case(case_id: str) -> Dict[str, Any]:
    """Run Stages 1-5 and return structured objects for all 6 stages."""
    try:
        result = run_pipeline(case_id)
    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc

    target_name = result.get("target_name", case_id)
    planet_count = len(result.get("planets", []))
    has_perturber = result.get("hidden_perturber") is not None
    m_star = result.get("stellar_params", {}).get("mass_solar", 1.0)

    stage6 = {
        "stage": 6,
        "name": "3D Digital Twin & Scenario Sandbox",
        "status": "READY",
        "elapsed_ms": 0.0,
        "metrics": {
            "ws_endpoint": "/ws/sandbox",
            "planet_count": planet_count,
            "has_hidden_perturber": has_perturber,
        },
        "detailed_report": {
            "calculations": [
                f"3D Keplerian + REBOUND IAS15 Sandbox: M_star = {m_star} M_sun, N_planets = {planet_count}, live WebSocket /ws/sandbox",
                "Interactive Perturbation Controls: mass_multiplier, eccentricity, inject_rogue_body, and up to 3 custom injected_bodies (name, mass_earth, semi_major_axis_au, angle_deg)",
                "Phase-Folded Sync: telemetry.phase [-0.5, +0.5] paired with telemetry.folded_flux and 3D orbital phase markers",
            ],
            "discarded_items": [
                "Static pre-rendered animations replaced by live 500-orbit REBOUND IAS15 WebSocket state updates.",
            ],
            "plain_english_summary": (
                f"Stage 6 builds an interactive 3D Digital Twin of {target_name} directly in your browser, synced with its phase-folded light curve. "
                f"You can adjust planet masses, stretch orbital eccentricities, or inject up to three custom rogue planets at chosen distances and angles. "
                f"Every slider or rogue-planet change streams over a WebSocket to the REBOUND physics engine, which re-simulates 500 orbits in a fraction of a second. "
                f"This lets you test 'what-if' scenarios in real time and watch whether the system stays harmonious or descends into gravitational chaos."
            ),
        },
    }
    result["stages"].append(stage6)
    return result


@app.post("/api/chat")
def chat_endpoint(req: ChatRequest) -> Dict[str, str]:
    """Answer questions about the active test case or CosmoHunt's architecture."""
    return run_chat_assistant(case_id=req.case_id, question=req.question)


def _simulate_sandbox(
    case_id: str,
    mass_multiplier: float = 1.0,
    eccentricity: float = 0.02,
    inject_rogue_body: bool = False,
    injected_bodies: Optional[List[Dict[str, Any]]] = None,
) -> Dict[str, Any]:
    """Run a 500-orbit REBOUND IAS15 simulation and return 3D coordinates + MEGNO."""
    case_data = load_case(case_id)
    m_star = float(case_data["stellar_params"]["mass_solar"])
    planets = case_data.get("planets", [])

    sim = rebound.Simulation()
    sim.units = ("AU", "yr", "Msun")
    sim.integrator = "ias15"
    sim.add(m=m_star)

    earth_to_msun = float(const.M_earth.value / const.M_sun.value)
    p_min_yr = 1.0
    body_meta: List[Dict[str, Any]] = []

    for idx, p in enumerate(planets):
        a_au = float(p["a_au"])
        m_p = float(p["mass_earth"]) * earth_to_msun * max(0.01, mass_multiplier)
        ecc = min(0.95, max(0.0, float(eccentricity) if idx == 0 else float(p.get("e", p.get("eccentricity", 0.02)))))
        inc = float(p.get("inclination_rad", 0.02 * (idx + 1)))
        sim.add(m=m_p, a=a_au, e=ecc, inc=inc, f=(idx * 1.2))
        body_meta.append({"name": p.get("name", f"body_{idx + 1}"), "is_rogue": False})
        p_yr = math.sqrt((a_au**3) / m_star)
        if p_yr < p_min_yr:
            p_min_yr = p_yr

    if inject_rogue_body:
        pert = case_data.get("hidden_perturber") or {
            "name": "Injected Perturber",
            "mass_earth": 1.8,
            "a_au": float(planets[0]["a_au"]) * (2.0 ** (2.0 / 3.0)) if planets else 0.08,
            "eccentricity": 0.04,
        }
        a_pert = float(pert["a_au"])
        sim.add(
            m=float(pert["mass_earth"]) * earth_to_msun,
            a=a_pert,
            e=float(pert.get("e", pert.get("eccentricity", 0.04))),
            inc=0.03,
            f=2.1,
        )
        body_meta.append({"name": pert.get("name", "Injected Perturber"), "is_rogue": True})
        p_yr = math.sqrt((a_pert**3) / m_star)
        if p_yr < p_min_yr:
            p_min_yr = p_yr

    custom_rogues = (injected_bodies or [])[:3]
    for r_idx, rb in enumerate(custom_rogues):
        r_name = str(rb.get("name") or f"Rogue-{r_idx + 1}")
        r_mass = max(0.01, float(rb.get("mass_earth", 1.0)))
        r_a = max(0.005, float(rb.get("semi_major_axis_au", 0.1)))
        r_angle_rad = math.radians(float(rb.get("angle_deg", 0.0)))
        sim.add(
            m=r_mass * earth_to_msun,
            a=r_a,
            e=0.02,
            inc=0.02 * (r_idx + 1),
            f=r_angle_rad,
        )
        body_meta.append({"name": r_name, "is_rogue": True})
        p_yr = math.sqrt((r_a**3) / m_star)
        if p_yr < p_min_yr:
            p_min_yr = p_yr

    sim.move_to_com()
    sim.init_megno()
    sim.integrate(500.0 * p_min_yr)
    megno = float(sim.megno())
    if math.isnan(megno) or math.isinf(megno):
        megno = 99.9

    bodies = []
    for i, particle in enumerate(sim.particles[1:], start=1):
        meta = body_meta[i - 1] if (i - 1) < len(body_meta) else {"name": f"body_{i}", "is_rogue": False}
        a_val = float(particle.a) if not (math.isnan(particle.a) or math.isinf(particle.a)) else 0.0
        e_val = float(particle.e) if not (math.isnan(particle.e) or math.isinf(particle.e)) else 0.99
        bodies.append(
            {
                "id": f"body_{i}",
                "name": meta["name"],
                "is_rogue": meta["is_rogue"],
                "x": round(float(particle.x), 6),
                "y": round(float(particle.y), 6),
                "z": round(float(particle.z), 6),
                "a_au": round(a_val, 6),
                "e": round(e_val, 4),
            }
        )

    return {
        "case_id": case_id,
        "megno": round(megno, 3),
        "stability": "STABLE" if megno < 3.0 else "CHAOTIC",
        "orbits_integrated": 500,
        "inject_rogue_body": inject_rogue_body,
        "injected_bodies_count": len(custom_rogues),
        "bodies": bodies,
    }


@app.websocket("/ws/sandbox")
async def websocket_sandbox(websocket: WebSocket) -> None:
    """Interactive 3D sandbox WebSocket running live 500-orbit REBOUND updates."""
    await websocket.accept()
    try:
        while True:
            payload = await websocket.receive_json()
            case_id = str(payload.get("case_id", "CASE_1_VALIDATED"))
            mass_multiplier = float(payload.get("mass_multiplier", 1.0))
            eccentricity = float(payload.get("eccentricity", 0.02))
            inject_rogue_body = bool(payload.get("inject_rogue_body", False))
            raw_injected = payload.get("injected_bodies")
            injected_bodies = raw_injected if isinstance(raw_injected, list) else []

            try:
                result = _simulate_sandbox(
                    case_id=case_id,
                    mass_multiplier=mass_multiplier,
                    eccentricity=eccentricity,
                    inject_rogue_body=inject_rogue_body,
                    injected_bodies=injected_bodies,
                )
                await websocket.send_json(result)
            except FileNotFoundError as exc:
                await websocket.send_json({"error": str(exc)})
    except WebSocketDisconnect:
        pass
