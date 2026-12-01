"""Deterministic seed data generator for CosmoHunt's 5 curated benchmark targets
and the 5-entry Cold Case Anomaly Vault.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List

import numpy as np

DATA_DIR = Path(__file__).resolve().parent / "data"


def _to_native(obj: Any) -> Any:
    """Recursively convert NumPy types to native Python types for JSON serialization."""
    if isinstance(obj, np.ndarray):
        return [_to_native(x) for x in obj.tolist()]
    if isinstance(obj, (np.floating, np.float32, np.float64)):
        return float(obj)
    if isinstance(obj, (np.integer, np.int32, np.int64)):
        return int(obj)
    if isinstance(obj, (np.bool_,)):
        return bool(obj)
    if isinstance(obj, dict):
        return {str(k): _to_native(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [_to_native(v) for v in obj]
    return obj


def _generate_transit_light_curve(
    rng: np.random.Generator,
    n_points: int = 1200,
    duration_days: float = 27.4,
    period_days: float = 3.36,
    t0_days: float = 0.85,
    depth: float = 0.0012,
    transit_dur_days: float = 0.085,
    ttv_amp_days: float = 0.0,
    ttv_period_epochs: float = 6.0,
    noise_ppm: float = 180.0,
    centroid_jitter_px: float = 0.008,
) -> Dict[str, List[float]]:
    """Generate a realistic detrended-ready light curve with optional TTVs and stellar trend."""
    time = np.linspace(0.0, duration_days, n_points)
    # Smooth stellar rotation / instrumental baseline
    baseline = 1.0 + 0.0006 * np.sin(2.0 * np.pi * time / 11.3) + 0.00025 * np.cos(2.0 * np.pi * time / 5.7)
    flux = baseline.copy()

    # Inject box/trapezoid-like transits
    n_epochs = int(np.ceil(duration_days / period_days)) + 1
    for epoch in range(n_epochs):
        ttv_shift = ttv_amp_days * np.sin(2.0 * np.pi * epoch / ttv_period_epochs) if ttv_amp_days > 0 else 0.0
        tc = t0_days + epoch * period_days + ttv_shift
        dt = np.abs(time - tc)
        in_transit = dt < (transit_dur_days / 2.0)
        # Soft ingress/egress
        ingress = (dt >= transit_dur_days * 0.35) & in_transit
        core = dt < (transit_dur_days * 0.35)
        flux[core] -= depth
        flux[ingress] -= depth * 0.5

    sigma = noise_ppm * 1e-6
    flux += rng.normal(0.0, sigma, size=n_points)
    flux_err = np.full(n_points, sigma)

    centroid_x = rng.normal(0.0, centroid_jitter_px, size=n_points)
    centroid_y = rng.normal(0.0, centroid_jitter_px, size=n_points)

    return _to_native({
        "time": time,
        "flux": flux,
        "flux_err": flux_err,
        "centroid_x": centroid_x,
        "centroid_y": centroid_y,
    })


def _generate_microlensing_light_curve(
    rng: np.random.Generator,
    n_points: int = 1200,
    duration_days: float = 27.4,
    t0_days: float = 13.7,
    t_e_days: float = 0.85,
    a_max: float = 4.8,
    noise_ppm: float = 220.0,
    centroid_jitter_px: float = 0.007,
) -> Dict[str, List[float]]:
    """Generate a Paczynski point-source point-lens (PSPL) microlensing light curve."""
    time = np.linspace(0.0, duration_days, n_points)
    # Solve u_0 from A_max = (u_0^2 + 2) / (u_0 * sqrt(u_0^2 + 4))
    # For A_max = 4.8, u_0 ~ 0.2108
    u0 = float(np.sqrt(2.0 * (a_max / np.sqrt(a_max**2 - 1.0) - 1.0)))
    u = np.sqrt(u0**2 + ((time - t0_days) / t_e_days) ** 2)
    amplification = (u**2 + 2.0) / (u * np.sqrt(u**2 + 4.0))

    # Subtle long-period baseline drift so Savitzky-Golay detrending has realistic work
    baseline = 1.0 + 0.0004 * np.sin(2.0 * np.pi * time / 19.5)
    sigma = noise_ppm * 1e-6
    flux = baseline * amplification + rng.normal(0.0, sigma, size=n_points)
    flux_err = np.full(n_points, sigma)

    centroid_x = rng.normal(0.0, centroid_jitter_px, size=n_points)
    centroid_y = rng.normal(0.0, centroid_jitter_px, size=n_points)

    return _to_native({
        "time": time,
        "flux": flux,
        "flux_err": flux_err,
        "centroid_x": centroid_x,
        "centroid_y": centroid_y,
    })


def build_cases() -> Dict[str, Dict[str, Any]]:
    """Build the 5 curated benchmark targets."""
    rng = np.random.default_rng(42)

    # CASE 1: TOI-270 (Multi-Planet Confirmed)
    case1_lc = _generate_transit_light_curve(
        rng,
        n_points=1200,
        duration_days=27.4,
        period_days=3.3601,
        t0_days=0.85,
        depth=0.0014,
        transit_dur_days=0.078,
        ttv_amp_days=0.0,
        noise_ppm=160.0,
        centroid_jitter_px=0.006,
    )
    case_1 = {
        "case_id": "CASE_1_VALIDATED",
        "target_name": "TOI-270",
        "sector": "TESS Sector 4",
        "description": "Multi-planet M-dwarf system (TOI-270 b, c, d) in near-resonant chain.",
        "stellar_params": {
            "mass_solar": 0.386,
            "radius_solar": 0.380,
            "teff_k": 3506,
            "luminosity_solar": 0.019,
        },
        "candidate_params": {
            "period_days": 3.3601,
            "t0_days": 0.85,
            "semi_major_axis_au": 0.03197,
            "planet_mass_earth": 1.58,
            "planet_radius_earth": 1.206,
            "eccentricity": 0.015,
            "inclination_deg": 89.3,
        },
        "planets": [
            {"name": "TOI-270 b", "mass_earth": 1.58, "radius_earth": 1.206, "period_days": 3.3601, "a_au": 0.03197, "e": 0.015, "color": "#38bdf8"},
            {"name": "TOI-270 c", "mass_earth": 6.15, "radius_earth": 2.355, "period_days": 5.6605, "a_au": 0.04526, "e": 0.021, "color": "#818cf8"},
            {"name": "TOI-270 d", "mass_earth": 4.78, "radius_earth": 2.133, "period_days": 11.3796, "a_au": 0.07210, "e": 0.018, "color": "#34d399"},
        ],
        "telemetry": case1_lc,
        "quality_flags": [0] * len(case1_lc["time"]),
        "monte_carlo_100kyr": {
            "survival_probability": 0.994,
            "median_megno": 2.01,
            "max_eccentricity_drift": 0.012,
        },
        "ttv_minutes": 0.2,
        "galactic_sector": "Sector 4 (Orion)",
        "anomaly_signature": None,
    }

    # CASE 2: TIC-99812041 (False Positive / Roche Violation)
    case2_lc = _generate_transit_light_curve(
        rng,
        n_points=1200,
        duration_days=27.4,
        period_days=0.42,
        t0_days=0.31,
        depth=0.0085,
        transit_dur_days=0.055,
        ttv_amp_days=0.0,
        noise_ppm=240.0,
        centroid_jitter_px=0.008,
    )
    case_2 = {
        "case_id": "CASE_2_GUARDRAIL_REJECT",
        "target_name": "TIC-99812041",
        "sector": "TESS Sector 19",
        "description": "Ultra-short-period false positive violating Roche limit & bulk density.",
        "stellar_params": {
            "mass_solar": 1.05,
            "radius_solar": 1.12,
            "teff_k": 5840,
            "luminosity_solar": 1.31,
        },
        "candidate_params": {
            "period_days": 0.42,
            "t0_days": 0.31,
            "semi_major_axis_au": 0.0072,
            "planet_mass_earth": 14.5,
            "planet_radius_earth": 1.18,
            "eccentricity": 0.04,
            "inclination_deg": 86.1,
        },
        "planets": [
            {"name": "TIC-99812041.01", "mass_earth": 14.5, "radius_earth": 1.18, "period_days": 0.42, "a_au": 0.0072, "e": 0.04, "color": "#f87171"},
        ],
        "telemetry": case2_lc,
        "quality_flags": [0] * len(case2_lc["time"]),
        "monte_carlo_100kyr": {
            "survival_probability": 0.02,
            "median_megno": 6.84,
            "max_eccentricity_drift": 0.41,
        },
        "ttv_minutes": 0.4,
        "galactic_sector": "Sector 19 (Perseus)",
        "anomaly_signature": None,
    }

    # CASE 3: TIC-402710280 (TTV + Systemic Anomaly)
    case3_lc = _generate_transit_light_curve(
        rng,
        n_points=1200,
        duration_days=27.4,
        period_days=4.12,
        t0_days=1.15,
        depth=0.0022,
        transit_dur_days=0.095,
        ttv_amp_days=4.2 / (24.0 * 60.0),  # 4.2 minutes TTV
        ttv_period_epochs=3.5,
        noise_ppm=190.0,
        centroid_jitter_px=0.009,
    )
    case_3 = {
        "case_id": "CASE_3_HIDDEN_BODY_GALACTIC",
        "target_name": "TIC-402710280",
        "sector": "TESS Sector 7",
        "description": "Exhibits 4.2-min TTVs + cross-system anomaly in Galactic Sector 7; 2:1 MMR perturber stabilizes orbit.",
        "stellar_params": {
            "mass_solar": 0.92,
            "radius_solar": 0.89,
            "teff_k": 5320,
            "luminosity_solar": 0.57,
        },
        "candidate_params": {
            "period_days": 4.12,
            "t0_days": 1.15,
            "semi_major_axis_au": 0.049,
            "planet_mass_earth": 3.8,
            "planet_radius_earth": 1.65,
            "eccentricity": 0.22,
            "inclination_deg": 88.9,
        },
        "planets": [
            {"name": "TIC-402710280 b", "mass_earth": 3.8, "radius_earth": 1.65, "period_days": 4.12, "a_au": 0.049, "e": 0.22, "color": "#fbbf24"},
        ],
        "hidden_perturber": {
            "name": "TIC-402710280 c (Injected 2:1 MMR)",
            "mass_earth": 1.8,
            "radius_earth": 1.15,
            "period_days": 8.24,
            "a_au": 0.0778,
            "e": 0.03,
            "color": "#a78bfa",
        },
        "telemetry": case3_lc,
        "quality_flags": [0] * len(case3_lc["time"]),
        "monte_carlo_100kyr": {
            "survival_probability": 0.961,
            "median_megno": 2.04,
            "max_eccentricity_drift": 0.028,
        },
        "ttv_minutes": 4.2,
        "galactic_sector": "Galactic Sector 7",
        "anomaly_signature": "SEC7_TTV_HARMONIC_DRIFT",
    }

    # CASE 4: OGLE-2026-BLG-0412 (Isolated Stellar-Mass Black Hole / Microlensing)
    case4_lc = _generate_microlensing_light_curve(
        rng,
        n_points=1200,
        duration_days=27.4,
        t0_days=13.7,
        t_e_days=0.85,
        a_max=4.8,
        noise_ppm=220.0,
        centroid_jitter_px=0.007,
    )
    case_4 = {
        "case_id": "CASE_4_MICROLENSING_BH",
        "target_name": "OGLE-2026-BLG-0412",
        "sector": "OGLE Galactic Bulge",
        "description": "Isolated stellar-mass black hole (M_lens = 7.4 M_sun) detected via upward symmetric Paczynski microlensing peak (A_max = 4.8x).",
        "stellar_params": {
            "mass_solar": 7.4,
            "radius_solar": 0.000031,  # Schwarzschild/compact lens scale for display; source star is 1.0 R_sun
            "teff_k": 5750,
            "luminosity_solar": 0.001,
        },
        "candidate_params": {
            "period_days": 27.4,
            "t0_days": 13.7,
            "semi_major_axis_au": 1.85,
            "planet_mass_earth": 333000.0,  # 1.0 M_sun lensed background source star
            "planet_radius_earth": 109.1,   # 1.0 R_sun
            "eccentricity": 0.02,
            "inclination_deg": 89.8,
            "lens_mass_solar": 7.4,
            "a_max": 4.8,
            "einstein_crossing_days": 0.85,
        },
        "planets": [
            {
                "name": "OGLE-2026-BLG-0412 Source-Lens Trajectory",
                "mass_earth": 333000.0,
                "radius_earth": 109.1,
                "period_days": 338.0,
                "a_au": 1.85,
                "e": 0.02,
                "color": "#c084fc",
            },
        ],
        "telemetry": case4_lc,
        "quality_flags": [0] * len(case4_lc["time"]),
        "monte_carlo_100kyr": {
            "survival_probability": 0.999,
            "median_megno": 2.00,
            "max_eccentricity_drift": 0.001,
        },
        "ttv_minutes": 0.0,
        "galactic_sector": "Galactic Bulge",
        "anomaly_signature": "MICROLENS_BELL_AMPLIFICATION",
    }

    # CASE 5: K2-138 (Resonant 4-Planet Chain)
    case5_lc = _generate_transit_light_curve(
        rng,
        n_points=1200,
        duration_days=27.4,
        period_days=2.353,
        t0_days=0.72,
        depth=0.00095,
        transit_dur_days=0.072,
        ttv_amp_days=0.0,
        noise_ppm=150.0,
        centroid_jitter_px=0.005,
    )
    case_5 = {
        "case_id": "CASE_5_RESONANT_CHAIN_TRAPPIST",
        "target_name": "K2-138",
        "sector": "K2 Campaign 12",
        "description": "Four sub-Neptunes (K2-138 b, c, d, e) locked in a 3:2 Mean Motion Resonance chain passing Hill Sphere spacing (delta_a > 3.5 r_H).",
        "stellar_params": {
            "mass_solar": 0.93,
            "radius_solar": 0.86,
            "teff_k": 5378,
            "luminosity_solar": 0.53,
        },
        "candidate_params": {
            "period_days": 2.353,
            "t0_days": 0.72,
            "semi_major_axis_au": 0.0338,
            "planet_mass_earth": 3.1,
            "planet_radius_earth": 1.51,
            "eccentricity": 0.015,
            "inclination_deg": 88.8,
        },
        "planets": [
            {"name": "K2-138 b", "mass_earth": 3.1, "radius_earth": 1.51, "period_days": 2.353, "a_au": 0.0338, "e": 0.015, "color": "#38bdf8"},
            {"name": "K2-138 c", "mass_earth": 6.3, "radius_earth": 2.30, "period_days": 3.560, "a_au": 0.0446, "e": 0.018, "color": "#818cf8"},
            {"name": "K2-138 d", "mass_earth": 7.9, "radius_earth": 2.39, "period_days": 5.405, "a_au": 0.0589, "e": 0.016, "color": "#34d399"},
            {"name": "K2-138 e", "mass_earth": 13.0, "radius_earth": 3.39, "period_days": 8.261, "a_au": 0.0782, "e": 0.014, "color": "#f472b6"},
        ],
        "telemetry": case5_lc,
        "quality_flags": [0] * len(case5_lc["time"]),
        "monte_carlo_100kyr": {
            "survival_probability": 0.992,
            "median_megno": 2.02,
            "max_eccentricity_drift": 0.014,
        },
        "ttv_minutes": 0.3,
        "galactic_sector": "Campaign 12 (Aquarius)",
        "anomaly_signature": None,
    }

    return _to_native({
        "CASE_1_VALIDATED": case_1,
        "CASE_2_GUARDRAIL_REJECT": case_2,
        "CASE_3_HIDDEN_BODY_GALACTIC": case_3,
        "CASE_4_MICROLENSING_BH": case_4,
        "CASE_5_RESONANT_CHAIN_TRAPPIST": case_5,
    })


def build_anomaly_vault() -> List[Dict[str, Any]]:
    """Create the 5-entry Cold Case Anomaly Vault."""
    return _to_native([
        {
            "vault_id": "AV-001",
            "target_name": "TIC-402710280",
            "galactic_sector": "Galactic Sector 7",
            "anomaly_signature": "SEC7_TTV_HARMONIC_DRIFT",
            "ttv_minutes": 4.2,
            "residual_sigma": 4.7,
            "notes": "Primary TTV + chaotic MEGNO prior to 2:1 MMR perturber injection.",
        },
        {
            "vault_id": "AV-002",
            "target_name": "TIC-389104412",
            "galactic_sector": "Galactic Sector 7",
            "anomaly_signature": "SEC7_TTV_HARMONIC_DRIFT",
            "ttv_minutes": 3.9,
            "residual_sigma": 4.1,
            "notes": "Co-located Sector 7 K-dwarf exhibiting identical 2:1 phase drift.",
        },
        {
            "vault_id": "AV-003",
            "target_name": "TIC-411029384",
            "galactic_sector": "Galactic Sector 7",
            "anomaly_signature": "SEC7_TTV_HARMONIC_DRIFT",
            "ttv_minutes": 4.5,
            "residual_sigma": 4.9,
            "notes": "Third independent Sector 7 system confirming systemic perturbation.",
        },
        {
            "vault_id": "AV-004",
            "target_name": "KIC-8462852-REF",
            "galactic_sector": "Cygnus Field",
            "anomaly_signature": "APERIODIC_DUST_OCCULTATION",
            "ttv_minutes": 0.0,
            "residual_sigma": 6.2,
            "notes": "Aperiodic deep dimming benchmark (non-resonant).",
        },
        {
            "vault_id": "AV-005",
            "target_name": "OGLE-2016-BLG-1195",
            "galactic_sector": "Galactic Bulge",
            "anomaly_signature": "MICROLENS_BELL_AMPLIFICATION",
            "ttv_minutes": 0.0,
            "residual_sigma": 5.4,
            "notes": "Upward gravitational microlensing amplification reference.",
        },
    ])


def main() -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    cases = build_cases()
    for case_id, payload in cases.items():
        out_path = DATA_DIR / f"{case_id}.json"
        out_path.write_text(json.dumps(payload, indent=2))
        print(f"Wrote {out_path}")

    vault_path = DATA_DIR / "anomaly_vault.json"
    vault_path.write_text(json.dumps(build_anomaly_vault(), indent=2))
    print(f"Wrote {vault_path}")


if __name__ == "__main__":
    main()
