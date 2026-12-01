"""CosmoHunt FastAPI Server (REST + WebSocket /ws/sandbox)."""

from __future__ import annotations

import json
import math
from typing import Any, Dict, List

import astropy.constants as const
import rebound
from fastapi import FastAPI, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware

from pipeline import DATA_DIR, load_case, run_pipeline

app = FastAPI(title="CosmoHunt API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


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

    stage6 = {
        "stage": 6,
        "name": "3D Digital Twin & Scenario Sandbox",
        "status": "READY",
        "elapsed_ms": 0.0,
        "metrics": {
            "ws_endpoint": "/ws/sandbox",
            "planet_count": len(result.get("planets", [])),
            "has_hidden_perturber": result.get("hidden_perturber") is not None,
        },
    }
    result["stages"].append(stage6)
    return result


def _simulate_sandbox(
    case_id: str,
    mass_multiplier: float = 1.0,
    eccentricity: float = 0.02,
    inject_rogue_body: bool = False,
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

    for idx, p in enumerate(planets):
        a_au = float(p["a_au"])
        m_p = float(p["mass_earth"]) * earth_to_msun * max(0.01, mass_multiplier)
        ecc = min(0.95, max(0.0, float(eccentricity) if idx == 0 else float(p.get("eccentricity", 0.02))))
        inc = float(p.get("inclination_rad", 0.02 * (idx + 1)))
        sim.add(m=m_p, a=a_au, e=ecc, inc=inc, f=(idx * 1.2))
        p_yr = math.sqrt((a_au**3) / m_star)
        if p_yr < p_min_yr:
            p_min_yr = p_yr

    if inject_rogue_body:
        pert = case_data.get("hidden_perturber") or {
            "mass_earth": 1.8,
            "a_au": float(planets[0]["a_au"]) * (2.0 ** (2.0 / 3.0)) if planets else 0.08,
            "eccentricity": 0.04,
        }
        sim.add(
            m=float(pert["mass_earth"]) * earth_to_msun,
            a=float(pert["a_au"]),
            e=float(pert.get("eccentricity", 0.04)),
            inc=0.03,
            f=2.1,
        )

    sim.move_to_com()
    sim.init_megno()
    sim.integrate(500.0 * p_min_yr)
    megno = float(sim.megno())

    bodies = []
    for i, particle in enumerate(sim.particles[1:], start=1):
        bodies.append(
            {
                "id": f"body_{i}",
                "x": round(float(particle.x), 6),
                "y": round(float(particle.y), 6),
                "z": round(float(particle.z), 6),
                "a_au": round(float(particle.a), 6),
                "e": round(float(particle.e), 4),
            }
        )

    return {
        "case_id": case_id,
        "megno": round(megno, 3),
        "stability": "STABLE" if megno < 3.0 else "CHAOTIC",
        "orbits_integrated": 500,
        "inject_rogue_body": inject_rogue_body,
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

            try:
                result = _simulate_sandbox(
                    case_id=case_id,
                    mass_multiplier=mass_multiplier,
                    eccentricity=eccentricity,
                    inject_rogue_body=inject_rogue_body,
                )
                await websocket.send_json(result)
            except FileNotFoundError as exc:
                await websocket.send_json({"error": str(exc)})
    except WebSocketDisconnect:
        pass
