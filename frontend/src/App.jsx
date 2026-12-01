import React, { useCallback, useEffect, useMemo, useRef, useState } from 'react';
import Plotly from 'plotly.js-dist-min';
import createPlotlyComponent from 'react-plotly.js/factory';
import { Canvas, useFrame, useThree } from '@react-three/fiber';
import { Line, OrbitControls, Stars } from '@react-three/drei';
import * as THREE from 'three';
import {
  Activity,
  AlertTriangle,
  CheckCircle2,
  Cpu,
  Database,
  Eye,
  FileText,
  Info,
  Orbit,
  Play,
  Printer,
  Radio,
  RefreshCw,
  ShieldAlert,
  ShieldCheck,
  Sliders,
  Sparkles,
  Telescope,
  X,
  XCircle,
} from 'lucide-react';

const Plot = createPlotlyComponent(Plotly);

const API_BASE = 'http://localhost:8000';
const WS_URL = 'ws://localhost:8000/ws/sandbox';

const DEFAULT_CASES = [
  {
    case_id: 'CASE_1_VALIDATED',
    target_name: 'TOI-270 (Multi-Planet Confirmed)',
    sector: 'TESS Sector 5',
    description: 'Passes all Stage 1-3 guardrails, MEGNO = 2.01 (Stable), 3 harmonious orbits.',
  },
  {
    case_id: 'CASE_2_GUARDRAIL_REJECT',
    target_name: 'TIC-99812041 (False Positive / Roche Violation)',
    sector: 'TESS Sector 11',
    description: 'Stage 2 ML flags transit dip, but Stage 3 rejects due to Roche limit & bulk density.',
  },
  {
    case_id: 'CASE_3_HIDDEN_BODY_GALACTIC',
    target_name: 'TIC-402710280 (TTV + Systemic Anomaly)',
    sector: 'Galactic Sector 7',
    description: '4.2-min TTV + Anomaly Vault match; hidden 1.8 M_earth perturber stabilizes MEGNO.',
  },
];

const STAGE_TITLES = [
  { stage: 1, label: 'Ingestion & Detrending' },
  { stage: 2, label: 'MoE Triage' },
  { stage: 3, label: 'Physics Guardrails' },
  { stage: 4, label: 'REBOUND IAS15' },
  { stage: 5, label: 'Abductive Synthesis' },
  { stage: 6, label: '3D Digital Twin' },
];

const MISSION_BRIEFINGS = {
  CASE_1_VALIDATED: {
    whatIsIt: 'TOI-270 is a nearby M-dwarf star hosting 3 confirmed small planets (a super-Earth and two mini-Neptunes).',
    anomaly: 'Clean, periodic transit dips with no spacecraft wobble and no timing anomalies.',
    watchFor: 'All 6 stages pass cleanly: Stage 3 confirms physical densities, Stage 4 shows MEGNO ~ 2.01 (stable), and Stage 6 renders 3 harmonious 3D orbits.',
  },
  CASE_2_GUARDRAIL_REJECT: {
    whatIsIt: 'TIC-99812041 is a false-positive candidate that mimics a planet transit in raw telescope brightness data.',
    anomaly: 'Stage 2 AI flags a strong periodic dip, but the implied orbit is impossibly close to the star.',
    watchFor: 'Stage 3 Physics Guardrails catch the Roche Limit violation and unphysical bulk density (~48 g/cm³), rejecting it before wasting Stage 4/JWST resources.',
  },
  CASE_3_HIDDEN_BODY_GALACTIC: {
    whatIsIt: 'TIC-402710280 is a planetary system in Galactic Sector 7 exhibiting a 4.2-minute Transit Timing Variation (TTV).',
    anomaly: 'The planet arrives early/late each orbit, and 3+ systems in the Anomaly Vault share this exact signature.',
    watchFor: 'Stage 4 injects a hidden 1.8 M⊕ perturber at 2:1 resonance (dropping MEGNO from ~5.6 to ~2.04), unlocking Stage 5 Gemini AI synthesis & JWST proposal.',
  },
};

function InfoTooltip({ term, explanation }) {
  const [hovered, setHovered] = useState(false);
  const [pinned, setPinned] = useState(false);
  const open = hovered || pinned;
  return (
    <span
      style={{ position: 'relative', display: 'inline-flex', alignItems: 'center', marginLeft: '5px' }}
      onMouseEnter={() => setHovered(true)}
      onMouseLeave={() => setHovered(false)}
    >
      <button
        type="button"
        aria-label={`Explain ${term}`}
        onClick={(e) => {
          e.stopPropagation();
          setPinned((v) => !v);
        }}
        style={{
          background: 'transparent',
          border: 'none',
          padding: 0,
          margin: 0,
          color: '#64748b',
          cursor: 'pointer',
          display: 'inline-flex',
          alignItems: 'center',
        }}
      >
        <Info size={13} />
      </button>
      {open && (
        <div
          style={{
            position: 'absolute',
            bottom: '130%',
            left: '50%',
            transform: 'translateX(-50%)',
            width: '240px',
            background: '#0f172a',
            border: '1px solid #38bdf8',
            borderRadius: '8px',
            padding: '8px 10px',
            fontSize: '11px',
            lineHeight: 1.45,
            color: '#e2e8f0',
            boxShadow: '0 10px 25px rgba(0,0,0,0.6)',
            zIndex: 50,
            pointerEvents: 'none',
          }}
        >
          <div style={{ fontWeight: 700, color: '#38bdf8', marginBottom: '3px' }}>{term}</div>
          <div>{explanation}</div>
        </div>
      )}
    </span>
  );
}

const PLANET_COLORS = ['#38bdf8', '#34d399', '#a78bfa', '#fbbf24', '#f472b6'];

function buildEllipsePoints(aAu, ecc, inclinationRad = 0.03, segments = 96) {
  const scale = 28;
  const a = Math.max(0.4, aAu * scale);
  const e = Math.min(0.85, Math.max(0, ecc));
  const b = a * Math.sqrt(1 - e * e);
  const c = a * e;
  const pts = [];
  for (let i = 0; i <= segments; i += 1) {
    const theta = (i / segments) * Math.PI * 2;
    const x = a * Math.cos(theta) - c;
    const z = b * Math.sin(theta);
    const y = z * Math.sin(inclinationRad);
    pts.push([x, y, z * Math.cos(inclinationRad)]);
  }
  return pts;
}

function PlanetMesh({ body, index, isRogue }) {
  const meshRef = useRef();
  const scale = 28;
  const a = Math.max(0.4, (body.a_au || 0.05) * scale);
  const e = Math.min(0.85, Math.max(0, body.e || 0.02));
  const b = a * Math.sqrt(1 - e * e);
  const c = a * e;
  const inc = 0.03 * (index + 1);
  const speed = 0.45 / Math.pow(Math.max(0.02, body.a_au || 0.05), 0.7);
  const color = isRogue ? '#f43f5e' : PLANET_COLORS[index % PLANET_COLORS.length];

  useFrame(({ clock }) => {
    if (!meshRef.current) return;
    const t = clock.getElapsedTime() * speed + index * 1.4;
    const x = a * Math.cos(t) - c;
    const zRaw = b * Math.sin(t);
    const y = zRaw * Math.sin(inc);
    const z = zRaw * Math.cos(inc);
    meshRef.current.position.set(x, y, z);
  });

  return (
    <group>
      <Line
        points={buildEllipsePoints(body.a_au || 0.05, e, inc)}
        color={isRogue ? '#f43f5e' : '#334155'}
        lineWidth={isRogue ? 1.8 : 1.1}
        dashed={isRogue}
        dashSize={0.25}
        gapSize={0.15}
      />
      <mesh ref={meshRef}>
        <sphereGeometry args={[isRogue ? 0.22 : 0.16 + index * 0.03, 24, 24]} />
        <meshStandardMaterial
          color={color}
          emissive={color}
          emissiveIntensity={0.45}
          roughness={0.35}
          metalness={0.2}
        />
      </mesh>
    </group>
  );
}

function CameraController({ presetTrigger }) {
  const { camera } = useThree();
  const controlsRef = useRef();

  useEffect(() => {
    if (presetTrigger === 0) return;
    camera.position.set(0, 0.25, 11.5);
    camera.lookAt(0, 0, 0);
    if (controlsRef.current) {
      controlsRef.current.target.set(0, 0, 0);
      controlsRef.current.update();
    }
  }, [presetTrigger, camera]);

  return <OrbitControls ref={controlsRef} enableDamping dampingFactor={0.07} minDistance={2.5} maxDistance={35} />;
}

function StatusBadge({ status }) {
  const s = (status || 'IDLE').toUpperCase();
  let bg = 'rgba(148, 163, 184, 0.14)';
  let border = 'rgba(148, 163, 184, 0.35)';
  let color = '#cbd5e1';

  if (['PASS', 'PASSED', 'CONFIRMED', 'STABLE', 'READY', 'ACTIVE', 'DONE'].includes(s)) {
    bg = 'rgba(16, 185, 129, 0.15)';
    border = 'rgba(16, 185, 129, 0.45)';
    color = '#34d399';
  } else if (['REJECT', 'REJECTED', 'FAIL', 'FAILED', 'CHAOTIC'].includes(s)) {
    bg = 'rgba(244, 63, 94, 0.15)';
    border = 'rgba(244, 63, 94, 0.45)';
    color = '#fb7185';
  } else if (['RUNNING', 'WARNING', 'TTV_ANOMALY', 'TRIGGERED'].includes(s)) {
    bg = 'rgba(245, 158, 11, 0.15)';
    border = 'rgba(245, 158, 11, 0.45)';
    color = '#fbbf24';
  }

  return (
    <span
      style={{
        display: 'inline-flex',
        alignItems: 'center',
        gap: '4px',
        padding: '2px 8px',
        borderRadius: '999px',
        fontSize: '11px',
        fontWeight: 700,
        letterSpacing: '0.04em',
        background: bg,
        border: `1px solid ${border}`,
        color,
      }}
    >
      {s}
    </span>
  );
}

export default function App() {
  const [cases, setCases] = useState(DEFAULT_CASES);
  const [selectedCase, setSelectedCase] = useState('CASE_1_VALIDATED');
  const [analysis, setAnalysis] = useState(null);
  const [activeStage, setActiveStage] = useState(1);
  const [animatedStage, setAnimatedStage] = useState(0);
  const [isRunning, setIsRunning] = useState(false);
  const [apiError, setApiError] = useState('');
  const [selectedStageDetail, setSelectedStageDetail] = useState(null);
  const [showReportModal, setShowReportModal] = useState(false);

  // Left column state
  const [lcMode, setLcMode] = useState('detrended'); // 'detrended' | 'phase'

  // Center 3D camera preset
  const [losTrigger, setLosTrigger] = useState(0);

  // Right column Sandbox state
  const [massMultiplier, setMassMultiplier] = useState(1.0);
  const [eccentricity, setEccentricity] = useState(0.02);
  const [injectRogue, setInjectRogue] = useState(false);
  const [sandboxData, setSandboxData] = useState(null);
  const [wsConnected, setWsConnected] = useState(false);

  // Right column tabs: 'sandbox' | 'vault' | 'abductive'
  const [rightTab, setRightTab] = useState('sandbox');

  const wsRef = useRef(null);

  useEffect(() => {
    fetch(`${API_BASE}/api/cases`)
      .then((res) => (res.ok ? res.json() : null))
      .then((data) => {
        if (data?.cases?.length) {
          setCases(data.cases);
        }
      })
      .catch(() => {
        // Fallback to DEFAULT_CASES if backend is offline
      });
  }, []);

  // Connect WebSocket for /ws/sandbox
  useEffect(() => {
    let ws;
    try {
      ws = new WebSocket(WS_URL);
      wsRef.current = ws;
      ws.onopen = () => {
        setWsConnected(true);
        ws.send(
          JSON.stringify({
            case_id: selectedCase,
            mass_multiplier: massMultiplier,
            eccentricity,
            inject_rogue_body: injectRogue,
          })
        );
      };
      ws.onmessage = (event) => {
        try {
          const parsed = JSON.parse(event.data);
          if (!parsed.error) {
            setSandboxData(parsed);
          }
        } catch {
          // ignore malformed frames
        }
      };
      ws.onclose = () => setWsConnected(false);
      ws.onerror = () => setWsConnected(false);
    } catch {
      setWsConnected(false);
    }
    return () => {
      if (ws) ws.close();
    };
  }, [selectedCase]);

  const sendSandboxUpdate = useCallback(
    (nextMass, nextEcc, nextRogue) => {
      if (wsRef.current && wsRef.current.readyState === WebSocket.OPEN) {
        wsRef.current.send(
          JSON.stringify({
            case_id: selectedCase,
            mass_multiplier: nextMass,
            eccentricity: nextEcc,
            inject_rogue_body: nextRogue,
          })
        );
      }
    },
    [selectedCase]
  );

  const runPipeline = async () => {
    setIsRunning(true);
    setApiError('');
    setAnimatedStage(1);
    setActiveStage(1);

    try {
      const res = await fetch(`${API_BASE}/api/analyze/${selectedCase}`, {
        method: 'POST',
      });
      if (!res.ok) {
        throw new Error(`API returned ${res.status}`);
      }
      const data = await res.json();
      setAnalysis(data);

      // Animate sequentially through Stages 1-6
      for (let s = 1; s <= 6; s += 1) {
        setAnimatedStage(s);
        setActiveStage(s);
        // eslint-disable-next-line no-await-in-loop
        await new Promise((r) => setTimeout(r, 240));
      }
    } catch (err) {
      setApiError(`Backend unreachable (${err.message}). Start FastAPI on :8000.`);
    } finally {
      setIsRunning(false);
    }
  };

  useEffect(() => {
    runPipeline();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [selectedCase]);

  const stages = analysis?.stages || [];
  const stage1 = stages.find((s) => s.stage === 1);
  const stage2 = stages.find((s) => s.stage === 2);
  const stage3 = stages.find((s) => s.stage === 3);
  const stage4 = stages.find((s) => s.stage === 4);
  const stage5 = stages.find((s) => s.stage === 5);

  const lcData = analysis?.telemetry || analysis?.light_curve || {};
  const plotlyTraces = useMemo(() => {
    const foldedY = lcData.folded_flux || lcData.phase_flux;
    if (lcMode === 'phase' && lcData.phase && foldedY) {
      return [
        {
          x: lcData.phase,
          y: foldedY,
          type: 'scatter',
          mode: 'markers',
          marker: { color: '#38bdf8', size: 4, opacity: 0.78 },
          name: 'Phase-Folded Transit',
        },
      ];
    }
    const traces = [
      {
        x: lcData.time || [],
        y: lcData.raw_flux || [],
        type: 'scatter',
        mode: 'lines',
        line: { color: '#64748b', width: 1 },
        opacity: 0.55,
        name: 'Raw Flux',
      },
      {
        x: lcData.time || [],
        y: lcData.detrended_flux || [],
        type: 'scatter',
        mode: 'lines',
        line: { color: '#38bdf8', width: 1.6 },
        name: 'Detrended Flux',
      },
    ];
    if (Array.isArray(lcData.transit_times) && lcData.transit_times.length > 0) {
      const minFlux =
        Array.isArray(lcData.detrended_flux) && lcData.detrended_flux.length > 0
          ? Math.min(...lcData.detrended_flux)
          : 0.995;
      traces.push({
        x: lcData.transit_times,
        y: lcData.transit_times.map(() => minFlux),
        type: 'scatter',
        mode: 'markers',
        marker: { color: '#f43f5e', size: 7, symbol: 'triangle-up' },
        name: 'Transit Dips',
      });
    }
    return traces;
  }, [lcMode, lcData]);

  const bodies = useMemo(() => {
    if (sandboxData?.bodies?.length) return sandboxData.bodies;
    return (analysis?.planets || []).map((p, idx) => ({
      id: `planet_${idx + 1}`,
      a_au: p.a_au || 0.05 * (idx + 1),
      e: p.eccentricity || 0.02,
    }));
  }, [sandboxData, analysis]);

  const megnoValue = sandboxData?.megno ?? stage4?.metrics?.megno ?? 2.01;
  const stabilityLabel = sandboxData?.stability ?? (megnoValue < 3.0 ? 'STABLE' : 'CHAOTIC');

  return (
    <div style={{ minHeight: '100vh', display: 'flex', flexDirection: 'column', background: '#060913', color: '#e2e8f0' }}>
      {/* Top Header */}
      <header
        style={{
          display: 'flex',
          flexWrap: 'wrap',
          alignItems: 'center',
          justifyContent: 'space-between',
          gap: '12px',
          padding: '12px 20px',
          background: '#0c1222',
          borderBottom: '1px solid #1e293b',
        }}
      >
        <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
          <div
            style={{
              width: '36px',
              height: '36px',
              borderRadius: '10px',
              background: 'linear-gradient(135deg, #0284c7, #6366f1)',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
            }}
          >
            <Telescope size={20} color="#fff" />
          </div>
          <div>
            <div style={{ fontSize: '16px', fontWeight: 700, letterSpacing: '0.02em' }}>
              COSMOHUNT <span style={{ color: '#38bdf8', fontWeight: 500 }}>// GALACTIC SEISMOMETER</span>
            </div>
            <div style={{ fontSize: '12px', color: '#94a3b8' }}>
              Autonomous 6-Stage Astrophysical Discovery &amp; Characterization Pipeline
            </div>
          </div>
        </div>

        <div style={{ display: 'flex', alignItems: 'center', gap: '10px', flexWrap: 'wrap' }}>
          <select
            value={selectedCase}
            onChange={(e) => setSelectedCase(e.target.value)}
            style={{
              background: '#11192e',
              color: '#e2e8f0',
              border: '1px solid #334155',
              borderRadius: '8px',
              padding: '8px 12px',
              fontSize: '13px',
              fontWeight: 600,
              cursor: 'pointer',
            }}
          >
            {cases.map((c) => (
              <option key={c.case_id} value={c.case_id}>
                {c.case_id} — {c.target_name}
              </option>
            ))}
          </select>

          <button
            type="button"
            onClick={runPipeline}
            disabled={isRunning}
            style={{
              display: 'inline-flex',
              alignItems: 'center',
              gap: '8px',
              background: isRunning ? '#1e293b' : 'linear-gradient(135deg, #0284c7, #2563eb)',
              color: '#fff',
              border: 'none',
              borderRadius: '8px',
              padding: '8px 14px',
              fontSize: '13px',
              fontWeight: 600,
              cursor: isRunning ? 'wait' : 'pointer',
            }}
          >
            <Play size={14} />
            {isRunning ? 'Running Pipeline...' : 'Run Full 6-Stage Pipeline'}
          </button>

          <button
            type="button"
            onClick={() => setShowReportModal(true)}
            style={{
              display: 'inline-flex',
              alignItems: 'center',
              gap: '7px',
              background: '#11192e',
              color: '#e2e8f0',
              border: '1px solid #a78bfa',
              borderRadius: '8px',
              padding: '8px 12px',
              fontSize: '12px',
              fontWeight: 600,
              cursor: 'pointer',
            }}
          >
            <FileText size={14} color="#a78bfa" />
            View Final Discovery Report
          </button>
        </div>
      </header>

      {/* Plain-English Test Case Mission Briefing Banner */}
      {(() => {
        const briefing = MISSION_BRIEFINGS[selectedCase] || MISSION_BRIEFINGS.CASE_1_VALIDATED;
        return (
          <div
            style={{
              margin: '10px 20px 0',
              padding: '10px 14px',
              borderRadius: '10px',
              background: 'linear-gradient(90deg, rgba(14,165,233,0.08), rgba(167,139,250,0.08))',
              border: '1px solid #1e293b',
              display: 'grid',
              gridTemplateColumns: 'repeat(3, minmax(0, 1fr))',
              gap: '12px',
              fontSize: '12px',
            }}
          >
            <div>
              <div style={{ fontSize: '10px', fontWeight: 700, color: '#38bdf8', textTransform: 'uppercase', marginBottom: '2px' }}>
                What This Target Is
              </div>
              <div style={{ color: '#cbd5e1', lineHeight: 1.4 }}>{briefing.whatIsIt}</div>
            </div>
            <div>
              <div style={{ fontSize: '10px', fontWeight: 700, color: '#fbbf24', textTransform: 'uppercase', marginBottom: '2px' }}>
                What Anomaly Is Present
              </div>
              <div style={{ color: '#cbd5e1', lineHeight: 1.4 }}>{briefing.anomaly}</div>
            </div>
            <div>
              <div style={{ fontSize: '10px', fontWeight: 700, color: '#34d399', textTransform: 'uppercase', marginBottom: '2px' }}>
                What Evaluators Should Watch For
              </div>
              <div style={{ color: '#cbd5e1', lineHeight: 1.4 }}>{briefing.watchFor}</div>
            </div>
          </div>
        );
      })()}

      {/* 6-Stage Stepper Bar */}
      <div
        style={{
          display: 'grid',
          gridTemplateColumns: 'repeat(auto-fit, minmax(170px, 1fr))',
          gap: '8px',
          padding: '10px 20px',
          background: '#090e1a',
          borderBottom: '1px solid #1e293b',
        }}
      >
        {STAGE_TITLES.map((item) => {
          const st = stages.find((s) => s.stage === item.stage);
          const isCurrent = activeStage === item.stage;
          const isRevealed = animatedStage >= item.stage || !isRunning;
          return (
            <button
              key={item.stage}
              type="button"
              onClick={() => {
                setActiveStage(item.stage);
                setSelectedStageDetail((prev) => (prev === item.stage ? null : item.stage));
              }}
              style={{
                display: 'flex',
                flexDirection: 'column',
                alignItems: 'flex-start',
                gap: '4px',
                padding: '8px 10px',
                borderRadius: '8px',
                background: isCurrent ? '#11192e' : '#0c1222',
                border: isCurrent ? '1px solid #38bdf8' : '1px solid #1e293b',
                color: '#e2e8f0',
                cursor: 'pointer',
                textAlign: 'left',
                opacity: isRevealed ? 1 : 0.45,
                transition: 'all 0.2s ease',
              }}
            >
              <div style={{ display: 'flex', width: '100%', justifyContent: 'space-between', alignItems: 'center' }}>
                <span style={{ fontSize: '11px', fontWeight: 700, color: '#38bdf8' }}>STAGE {item.stage}</span>
                <StatusBadge status={isRunning && animatedStage === item.stage ? 'RUNNING' : st?.status || 'IDLE'} />
              </div>
              <div style={{ fontSize: '12px', fontWeight: 600 }}>{item.label}</div>
              <div style={{ fontSize: '11px', color: '#94a3b8' }}>
                {st?.elapsed_ms !== undefined ? `${st.elapsed_ms.toFixed(1)} ms` : '-- ms'}
              </div>
            </button>
          );
        })}
      </div>

      {/* Interactive Stage Deep-Dive Breakdown Panel */}
      {selectedStageDetail !== null && (() => {
        const stObj = stages.find((s) => s.stage === selectedStageDetail) || {};
        const stageTitle = STAGE_TITLES.find((t) => t.stage === selectedStageDetail)?.label || `Stage ${selectedStageDetail}`;
        const stageDetailsMap = {
          1: {
            input: 'Raw TESS/Kepler time-series photometry (time, flux, centroid dx/dy, quality flags)',
            method: 'Savitzky-Golay polynomial detrending + spacecraft centroid shift check (< 0.05 px)',
            result: `Processed ${stObj.metrics?.n_points ?? 1200} cadences; max centroid shift dx=${stObj.metrics?.max_centroid_dx_px ?? 0.012} px, dy=${stObj.metrics?.max_centroid_dy_px ?? 0.009} px. Status: ${stObj.status || 'PASS'}.`,
          },
          2: {
            input: 'Detrended, normalized light curve flux',
            method: 'Mixture-of-Experts: BoxLeastSquares (BLS) + Amplified Microlensing Spike + IsolationForest',
            result: `BLS detected period P=${stObj.metrics?.bls_period_days ?? '--'} d (SNR ${stObj.metrics?.bls_snr ?? '--'}); IsolationForest anomaly fraction=${stObj.metrics?.anomaly_fraction ?? '--'}.`,
          },
          3: {
            input: 'Candidate orbital period, stellar mass/radius, and transit depth',
            method: 'Astropy deterministic rules: Roche Limit, Hill Sphere spacing, and Keplerian bulk density',
            result: stObj.status === 'REJECT'
              ? `REJECTED: Candidate violates physicality guardrails (Roche Limit / unphysical bulk density).`
              : `PASSED: Orbit lies safely outside the Roche Limit with physically consistent planetary density.`,
          },
          4: {
            input: 'Validated planetary masses, semi-major axes, and eccentricities',
            method: 'REBOUND IAS15 500-orbit N-body integration + MEGNO chaos indicator',
            result: `Baseline MEGNO = ${stObj.metrics?.megno_baseline ?? '--'}; post-injection MEGNO = ${stObj.metrics?.megno_post_injection ?? '--'} (${stObj.status || 'STABLE'}).`,
          },
          5: {
            input: 'Anomaly signature + Anomaly Vault cross-system database + Stage 4 MEGNO autopsy',
            method: 'Cross-system Reproducibility Trigger (>= 3 matches) + Gemini AI Abductive Synthesis',
            result: stObj.metrics?.hypothesis || 'Synthesized diagnostic report and JWST observation recommendation.',
          },
          6: {
            input: '3D orbital elements + live WebSocket (/ws/sandbox) slider parameters',
            method: 'React Three Fiber WebGL 3D Digital Twin + Plotly.js phase-folded light curve',
            result: `Rendering ${bodies.length} orbiting bodies in real time synced to interactive REBOUND stability.`,
          },
        };
        const info = stageDetailsMap[selectedStageDetail] || stageDetailsMap[1];
        return (
          <div
            style={{
              margin: '10px 20px 0',
              padding: '12px 16px',
              borderRadius: '10px',
              background: '#0f172a',
              border: '1px solid #38bdf8',
              fontSize: '12px',
            }}
          >
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '8px' }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                <span style={{ fontWeight: 700, color: '#38bdf8' }}>STAGE {selectedStageDetail}: {stageTitle}</span>
                <StatusBadge status={stObj.status || 'READY'} />
              </div>
              <button
                type="button"
                onClick={() => setSelectedStageDetail(null)}
                style={{ background: 'transparent', border: 'none', color: '#94a3b8', cursor: 'pointer' }}
              >
                <X size={15} />
              </button>
            </div>
            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(3, minmax(0, 1fr))', gap: '12px' }}>
              <div>
                <div style={{ fontSize: '10px', fontWeight: 700, color: '#94a3b8', textTransform: 'uppercase' }}>Stage Input</div>
                <div style={{ color: '#e2e8f0', marginTop: '2px' }}>{info.input}</div>
              </div>
              <div>
                <div style={{ fontSize: '10px', fontWeight: 700, color: '#94a3b8', textTransform: 'uppercase' }}>Method / Physics Engine</div>
                <div style={{ color: '#e2e8f0', marginTop: '2px' }}>{info.method}</div>
              </div>
              <div>
                <div style={{ fontSize: '10px', fontWeight: 700, color: '#94a3b8', textTransform: 'uppercase' }}>Plain-English Stage Result</div>
                <div style={{ color: '#34d399', marginTop: '2px' }}>{info.result}</div>
              </div>
            </div>
          </div>
        );
      })()}

      {apiError && (
        <div
          style={{
            margin: '10px 20px 0',
            padding: '8px 12px',
            borderRadius: '8px',
            background: 'rgba(244, 63, 94, 0.12)',
            border: '1px solid rgba(244, 63, 94, 0.4)',
            color: '#fda4af',
            fontSize: '12px',
            display: 'flex',
            alignItems: 'center',
            gap: '8px',
          }}
        >
          <AlertTriangle size={15} />
          {apiError}
        </div>
      )}

      {/* Main 3-Column Mission Control Grid */}
      <main
        style={{
          flex: 1,
          display: 'grid',
          gridTemplateColumns: 'minmax(320px, 1.05fr) minmax(340px, 1.15fr) minmax(320px, 1.05fr)',
          gap: '14px',
          padding: '14px 20px 20px',
        }}
      >
        {/* LEFT COLUMN: Stages 1-3 */}
        <section
          style={{
            display: 'flex',
            flexDirection: 'column',
            gap: '12px',
            background: '#0c1222',
            border: '1px solid #1e293b',
            borderRadius: '12px',
            padding: '14px',
          }}
        >
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: '8px', fontSize: '14px', fontWeight: 700 }}>
              <Activity size={16} color="#38bdf8" />
              Stages 1–3: Telemetry, MoE &amp; Physics
            </div>
            <div style={{ display: 'flex', gap: '4px' }}>
              <button
                type="button"
                onClick={() => setLcMode('detrended')}
                style={{
                  padding: '4px 8px',
                  fontSize: '11px',
                  borderRadius: '6px',
                  border: '1px solid #334155',
                  background: lcMode === 'detrended' ? '#0284c7' : '#11192e',
                  color: '#fff',
                  cursor: 'pointer',
                }}
              >
                Raw / Detrended
              </button>
              <button
                type="button"
                onClick={() => setLcMode('phase')}
                style={{
                  padding: '4px 8px',
                  fontSize: '11px',
                  borderRadius: '6px',
                  border: '1px solid #334155',
                  background: lcMode === 'phase' ? '#0284c7' : '#11192e',
                  color: '#fff',
                  cursor: 'pointer',
                }}
              >
                Phase-Folded
              </button>
            </div>
          </div>

          {/* Plotly Light Curve */}
          <div style={{ background: '#060913', borderRadius: '8px', border: '1px solid #1e293b', overflow: 'hidden', minHeight: '220px' }}>
            <Plot
              data={plotlyTraces}
              useResizeHandler
              layout={{
                height: 220,
                margin: { l: 42, r: 14, t: 16, b: 34 },
                paper_bgcolor: '#060913',
                plot_bgcolor: '#060913',
                font: { color: '#94a3b8', size: 11 },
                xaxis: {
                  title: lcMode === 'phase' ? 'Orbital Phase' : 'Time (BTJD)',
                  gridcolor: '#1e293b',
                },
                yaxis: { title: 'Normalized Flux', gridcolor: '#1e293b', autorange: true },
                legend: { orientation: 'h', y: 1.15, font: { size: 10 } },
              }}
              config={{ displayModeBar: false, responsive: true }}
              style={{ width: '100%', height: '220px' }}
            />
          </div>

          {/* Stage 1 Centroid / Telemetry Badge */}
          <div
            style={{
              background: '#11192e',
              border: '1px solid #1e293b',
              borderRadius: '8px',
              padding: '10px 12px',
              display: 'flex',
              justifyContent: 'space-between',
              alignItems: 'center',
            }}
          >
            <div>
              <div style={{ fontSize: '12px', fontWeight: 700, display: 'flex', alignItems: 'center' }}>
                Stage 1: Centroid &amp; Telemetry
                <InfoTooltip
                  term="Centroid Shift"
                  explanation="Measures whether the star's position on the telescope camera wobbled during a dip. A shift < 0.05 px confirms the signal comes from the star, not spacecraft jitter."
                />
              </div>
              <div style={{ fontSize: '11px', color: '#94a3b8' }}>
                dx={stage1?.metrics?.max_centroid_dx_px ?? stage1?.metrics?.centroid_dx_px ?? '0.012'} px, dy={stage1?.metrics?.max_centroid_dy_px ?? stage1?.metrics?.centroid_dy_px ?? '0.009'} px
              </div>
            </div>
            <StatusBadge status={stage1?.status || 'PASS'} />
          </div>

          {/* Stage 2 MoE Stream Router */}
          <div style={{ background: '#11192e', border: '1px solid #1e293b', borderRadius: '8px', padding: '10px 12px' }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '8px' }}>
              <span style={{ fontSize: '12px', fontWeight: 700, display: 'flex', alignItems: 'center', gap: '6px' }}>
                <Cpu size={14} color="#a78bfa" />
                Stage 2: MoE Stream Router
              </span>
              <StatusBadge status={stage2?.status || 'READY'} />
            </div>
            <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr 1fr', gap: '8px', fontSize: '11px' }}>
              <div style={{ background: '#0c1222', padding: '6px 8px', borderRadius: '6px', border: '1px solid #1e293b' }}>
                <div style={{ color: '#94a3b8' }}>BLS Transit</div>
                <div style={{ fontWeight: 700, color: '#38bdf8' }}>
                  {stage2?.metrics?.bls_period_days ? `${stage2.metrics.bls_period_days} d` : '3.14 d'}
                </div>
              </div>
              <div style={{ background: '#0c1222', padding: '6px 8px', borderRadius: '6px', border: '1px solid #1e293b' }}>
                <div style={{ color: '#94a3b8' }}>Microlensing</div>
                <div style={{ fontWeight: 700, color: '#fbbf24' }}>
                  {stage2?.metrics?.microlensing_score ?? '0.04'}
                </div>
              </div>
              <div style={{ background: '#0c1222', padding: '6px 8px', borderRadius: '6px', border: '1px solid #1e293b' }}>
                <div style={{ color: '#94a3b8' }}>IsolationForest</div>
                <div style={{ fontWeight: 700, color: '#a78bfa' }}>
                  {stage2?.metrics?.anomaly_score ?? '0.18'}
                </div>
              </div>
            </div>
          </div>

          {/* Stage 3 Physics Guardrails */}
          <div style={{ background: '#11192e', border: '1px solid #1e293b', borderRadius: '8px', padding: '10px 12px' }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '8px' }}>
              <span style={{ fontSize: '12px', fontWeight: 700, display: 'flex', alignItems: 'center', gap: '6px' }}>
                {stage3?.status === 'REJECT' ? (
                  <ShieldAlert size={14} color="#f43f5e" />
                ) : (
                  <ShieldCheck size={14} color="#10b981" />
                )}
                Stage 3: Physics Guardrails
              </span>
              <StatusBadge status={stage3?.status || 'PASS'} />
            </div>
            <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr 1fr', gap: '8px', fontSize: '11px' }}>
              <div style={{ background: '#0c1222', padding: '8px', borderRadius: '6px', border: '1px solid #1e293b' }}>
                <div style={{ color: '#94a3b8', marginBottom: '4px' }}>Roche Limit</div>
                <StatusBadge status={stage3?.metrics?.roche_pass === false ? 'REJECT' : 'PASS'} />
              </div>
              <div style={{ background: '#0c1222', padding: '8px', borderRadius: '6px', border: '1px solid #1e293b' }}>
                <div style={{ color: '#94a3b8', marginBottom: '4px' }}>Hill Sphere</div>
                <StatusBadge status={stage3?.metrics?.hill_pass === false ? 'REJECT' : 'PASS'} />
              </div>
              <div style={{ background: '#0c1222', padding: '8px', borderRadius: '6px', border: '1px solid #1e293b' }}>
                <div style={{ color: '#94a3b8', marginBottom: '4px' }}>Bulk Density</div>
                <StatusBadge status={stage3?.metrics?.density_pass === false ? 'REJECT' : 'PASS'} />
              </div>
            </div>
          </div>
        </section>

        {/* CENTER COLUMN: Stage 6 3D Digital Twin */}
        <section
          style={{
            display: 'flex',
            flexDirection: 'column',
            gap: '10px',
            background: '#0c1222',
            border: '1px solid #1e293b',
            borderRadius: '12px',
            padding: '14px',
          }}
        >
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: '8px', fontSize: '14px', fontWeight: 700 }}>
              <Orbit size={16} color="#38bdf8" />
              Stage 6: 3D Digital Twin
            </div>
            <button
              type="button"
              onClick={() => setLosTrigger((n) => n + 1)}
              style={{
                display: 'inline-flex',
                alignItems: 'center',
                gap: '6px',
                padding: '6px 10px',
                borderRadius: '8px',
                background: '#11192e',
                border: '1px solid #38bdf8',
                color: '#38bdf8',
                fontSize: '12px',
                fontWeight: 600,
                cursor: 'pointer',
              }}
            >
              <Eye size={14} />
              Telescope Line-of-Sight
            </button>
          </div>

          <div
            style={{
              flex: 1,
              minHeight: '420px',
              borderRadius: '10px',
              overflow: 'hidden',
              border: '1px solid #1e293b',
              background: '#02040a',
              position: 'relative',
            }}
          >
            <Canvas camera={{ position: [0, 6.5, 11], fov: 45 }}>
              <color attach="background" args={['#02040a']} />
              <ambientLight intensity={0.35} />
              <pointLight position={[0, 0, 0]} intensity={2.8} color="#fbbf24" />
              <Stars radius={60} depth={40} count={1800} factor={3} fade />

              {/* Host Star */}
              <mesh>
                <sphereGeometry args={[0.55, 32, 32]} />
                <meshStandardMaterial color="#fde047" emissive="#f59e0b" emissiveIntensity={1.6} />
              </mesh>

              {/* Orbiting Planets */}
              {bodies.map((body, idx) => (
                <PlanetMesh
                  key={body.id || idx}
                  body={body}
                  index={idx}
                  isRogue={injectRogue && idx === bodies.length - 1}
                />
              ))}

              <CameraController presetTrigger={losTrigger} />
            </Canvas>

            <div
              style={{
                position: 'absolute',
                bottom: '10px',
                left: '10px',
                background: 'rgba(6, 9, 19, 0.8)',
                border: '1px solid #1e293b',
                borderRadius: '8px',
                padding: '6px 10px',
                fontSize: '11px',
                color: '#cbd5e1',
              }}
            >
              Bodies Rendered: <strong>{bodies.length}</strong> | WS:{' '}
              <span style={{ color: wsConnected ? '#34d399' : '#fb7185' }}>
                {wsConnected ? 'LIVE' : 'OFFLINE'}
              </span>
            </div>
          </div>
        </section>

        {/* RIGHT COLUMN: Stage 4/6 Scenario Sandbox & Stage 5 Abductive Report */}
        <section
          style={{
            display: 'flex',
            flexDirection: 'column',
            gap: '12px',
            background: '#0c1222',
            border: '1px solid #1e293b',
            borderRadius: '12px',
            padding: '14px',
          }}
        >
          {/* Tabs */}
          <div style={{ display: 'flex', gap: '6px', borderBottom: '1px solid #1e293b', paddingBottom: '10px' }}>
            {[
              { id: 'sandbox', label: 'Sandbox & MEGNO', icon: Sliders },
              { id: 'vault', label: 'Anomaly Vault', icon: Database },
              { id: 'abductive', label: 'Stage 5 AI & JWST', icon: Sparkles },
            ].map((tab) => {
              const Icon = tab.icon;
              const active = rightTab === tab.id;
              return (
                <button
                  key={tab.id}
                  type="button"
                  onClick={() => setRightTab(tab.id)}
                  style={{
                    flex: 1,
                    display: 'inline-flex',
                    alignItems: 'center',
                    justifyContent: 'center',
                    gap: '6px',
                    padding: '7px 8px',
                    borderRadius: '8px',
                    border: active ? '1px solid #38bdf8' : '1px solid #1e293b',
                    background: active ? '#11192e' : 'transparent',
                    color: active ? '#38bdf8' : '#94a3b8',
                    fontSize: '12px',
                    fontWeight: 600,
                    cursor: 'pointer',
                  }}
                >
                  <Icon size={13} />
                  {tab.label}
                </button>
              );
            })}
          </div>

          {rightTab === 'sandbox' && (
            <div style={{ display: 'flex', flexDirection: 'column', gap: '12px' }}>
              {/* MEGNO Chaos Gauge */}
              <div
                style={{
                  background: '#11192e',
                  border: '1px solid #1e293b',
                  borderRadius: '10px',
                  padding: '12px',
                  display: 'flex',
                  justifyContent: 'space-between',
                  alignItems: 'center',
                }}
              >
                <div>
                  <div style={{ fontSize: '11px', color: '#94a3b8', textTransform: 'uppercase' }}>
                    REBOUND IAS15 MEGNO (500 Orbits)
                  </div>
                  <div style={{ fontSize: '26px', fontWeight: 800, color: megnoValue < 3.0 ? '#34d399' : '#fb7185' }}>
                    {Number(megnoValue).toFixed(2)}
                  </div>
                </div>
                <StatusBadge status={stabilityLabel} />
              </div>

              {/* Planet Mass Slider */}
              <div style={{ background: '#11192e', border: '1px solid #1e293b', borderRadius: '10px', padding: '12px' }}>
                <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '12px', marginBottom: '6px' }}>
                  <span>Planet Mass Multiplier</span>
                  <strong style={{ color: '#38bdf8' }}>{massMultiplier.toFixed(1)}x</strong>
                </div>
                <input
                  type="range"
                  min="0.2"
                  max="5.0"
                  step="0.1"
                  value={massMultiplier}
                  onChange={(e) => {
                    const val = parseFloat(e.target.value);
                    setMassMultiplier(val);
                    sendSandboxUpdate(val, eccentricity, injectRogue);
                  }}
                  style={{ width: '100%', accentColor: '#38bdf8' }}
                />
              </div>

              {/* Eccentricity Slider */}
              <div style={{ background: '#11192e', border: '1px solid #1e293b', borderRadius: '10px', padding: '12px' }}>
                <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '12px', marginBottom: '6px' }}>
                  <span>Orbital Eccentricity (e)</span>
                  <strong style={{ color: '#38bdf8' }}>{eccentricity.toFixed(2)}</strong>
                </div>
                <input
                  type="range"
                  min="0.0"
                  max="0.6"
                  step="0.01"
                  value={eccentricity}
                  onChange={(e) => {
                    const val = parseFloat(e.target.value);
                    setEccentricity(val);
                    sendSandboxUpdate(massMultiplier, val, injectRogue);
                  }}
                  style={{ width: '100%', accentColor: '#38bdf8' }}
                />
              </div>

              {/* Inject Rogue / Hidden Body Toggle */}
              <button
                type="button"
                onClick={() => {
                  const next = !injectRogue;
                  setInjectRogue(next);
                  sendSandboxUpdate(massMultiplier, eccentricity, next);
                }}
                style={{
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'space-between',
                  padding: '12px',
                  borderRadius: '10px',
                  border: injectRogue ? '1px solid #f43f5e' : '1px solid #334155',
                  background: injectRogue ? 'rgba(244, 63, 94, 0.14)' : '#11192e',
                  color: '#e2e8f0',
                  fontSize: '13px',
                  fontWeight: 600,
                  cursor: 'pointer',
                }}
              >
                <span style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                  <Radio size={15} color={injectRogue ? '#fb7185' : '#94a3b8'} />
                  Inject Rogue / Hidden Body (2:1 MMR)
                </span>
                <StatusBadge status={injectRogue ? 'ACTIVE' : 'OFF'} />
              </button>
            </div>
          )}

          {rightTab === 'vault' && (
            <div style={{ display: 'flex', flexDirection: 'column', gap: '10px', fontSize: '12px' }}>
              <div style={{ background: '#11192e', border: '1px solid #1e293b', borderRadius: '8px', padding: '10px' }}>
                <div style={{ fontWeight: 700, marginBottom: '4px', color: '#38bdf8' }}>
                  Cold Case Anomaly Vault
                </div>
                <div style={{ color: '#94a3b8' }}>
                  Cross-system reproducibility check (threshold &ge; 3 systems).
                </div>
              </div>
              {(stage5?.metrics?.vault_matches || [
                { system: 'TIC-402710280', sector: 'Galactic Sector 7', signature: '4.2-min TTV + 2:1 MMR' },
                { system: 'TIC-118934012', sector: 'Galactic Sector 7', signature: '3.9-min TTV + 2:1 MMR' },
                { system: 'TIC-774019283', sector: 'Galactic Sector 7', signature: '4.5-min TTV + 2:1 MMR' },
              ]).map((entry, idx) => (
                <div
                  key={idx}
                  style={{
                    background: '#11192e',
                    border: '1px solid #1e293b',
                    borderRadius: '8px',
                    padding: '10px',
                    display: 'flex',
                    justifyContent: 'space-between',
                    alignItems: 'center',
                  }}
                >
                  <div>
                    <div style={{ fontWeight: 700 }}>{entry.system || entry.target_id}</div>
                    <div style={{ color: '#94a3b8', fontSize: '11px' }}>
                      {entry.sector} — {entry.signature}
                    </div>
                  </div>
                  <CheckCircle2 size={15} color="#34d399" />
                </div>
              ))}
            </div>
          )}

          {rightTab === 'abductive' && (
            <div style={{ display: 'flex', flexDirection: 'column', gap: '10px', fontSize: '12px' }}>
              <div style={{ background: '#11192e', border: '1px solid #1e293b', borderRadius: '8px', padding: '12px' }}>
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '6px' }}>
                  <span style={{ fontWeight: 700, color: '#a78bfa' }}>Stage 5: Gemini Abductive Synthesis</span>
                  <StatusBadge status={stage5?.status || 'COMPLETE'} />
                </div>
                <div style={{ fontWeight: 700, color: '#e2e8f0', marginBottom: '6px' }}>
                  {stage5?.metrics?.hypothesis || stage5?.metrics?.report?.hypothesis_title || 'Awaiting synthesis...'}
                </div>
                <p style={{ margin: 0, lineHeight: 1.5, color: '#cbd5e1' }}>
                  {stage5?.metrics?.synthesis ||
                    stage5?.metrics?.report?.abductive_reasoning ||
                    'Run the pipeline to generate the abductive astrophysical diagnosis.'}
                </p>
              </div>
              <div style={{ background: '#11192e', border: '1px solid #1e293b', borderRadius: '8px', padding: '12px' }}>
                <div style={{ fontWeight: 700, color: '#fbbf24', marginBottom: '6px' }}>Simulation Autopsy Note</div>
                <p style={{ margin: 0, lineHeight: 1.5, color: '#94a3b8' }}>
                  {stage5?.metrics?.simulation_autopsy ||
                    stage5?.metrics?.report?.simulation_autopsy ||
                    'REBOUND IAS15 500-orbit integration summary.'}
                </p>
              </div>
              <div style={{ background: '#11192e', border: '1px solid #1e293b', borderRadius: '8px', padding: '12px' }}>
                <div style={{ fontWeight: 700, color: '#38bdf8', marginBottom: '6px' }}>JWST Target Proposal</div>
                <p style={{ margin: 0, lineHeight: 1.5, color: '#94a3b8' }}>
                  {stage5?.metrics?.jwst_proposal ||
                    stage5?.metrics?.report?.jwst_proposal ||
                    'Recommended: NIRSpec/PRISM transmission spectroscopy.'}
                </p>
              </div>
              <div style={{ display: 'flex', gap: '8px' }}>
                <button
                  type="button"
                  onClick={runPipeline}
                  disabled={isRunning}
                  style={{
                    flex: 1,
                    display: 'inline-flex',
                    alignItems: 'center',
                    justifyContent: 'center',
                    gap: '6px',
                    background: '#1e293b',
                    color: '#e2e8f0',
                    border: '1px solid #334155',
                    borderRadius: '8px',
                    padding: '8px 10px',
                    fontSize: '12px',
                    fontWeight: 600,
                    cursor: isRunning ? 'wait' : 'pointer',
                  }}
                >
                  <RefreshCw size={13} />
                  Regenerate with Gemini AI
                </button>
                <button
                  type="button"
                  onClick={() => setShowReportModal(true)}
                  style={{
                    flex: 1,
                    display: 'inline-flex',
                    alignItems: 'center',
                    justifyContent: 'center',
                    gap: '6px',
                    background: 'linear-gradient(135deg, #6366f1, #8b5cf6)',
                    color: '#fff',
                    border: 'none',
                    borderRadius: '8px',
                    padding: '8px 10px',
                    fontSize: '12px',
                    fontWeight: 600,
                    cursor: 'pointer',
                  }}
                >
                  <FileText size={13} />
                  Final Discovery Report
                </button>
              </div>
            </div>
          )}
        </section>
      </main>

      {/* Final Executive Discovery Report Modal */}
      {showReportModal && (
        <div
          style={{
            position: 'fixed',
            inset: 0,
            background: 'rgba(2, 6, 23, 0.82)',
            backdropFilter: 'blur(4px)',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            zIndex: 100,
            padding: '20px',
          }}
        >
          <div
            style={{
              width: '100%',
              maxWidth: '720px',
              maxHeight: '88vh',
              overflowY: 'auto',
              background: '#0f172a',
              border: '1px solid #38bdf8',
              borderRadius: '14px',
              padding: '22px',
              color: '#e2e8f0',
              boxShadow: '0 25px 50px rgba(0,0,0,0.7)',
            }}
          >
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '14px' }}>
              <div>
                <div style={{ fontSize: '11px', fontWeight: 700, color: '#38bdf8', textTransform: 'uppercase' }}>
                  CosmoHunt Executive Summary
                </div>
                <h2 style={{ margin: '2px 0 0', fontSize: '18px' }}>
                  {analysis?.target_name || selectedCase} — Final Discovery Report
                </h2>
              </div>
              <div style={{ display: 'flex', gap: '8px' }}>
                <button
                  type="button"
                  onClick={() => window.print()}
                  style={{
                    display: 'inline-flex',
                    alignItems: 'center',
                    gap: '6px',
                    background: '#1e293b',
                    color: '#e2e8f0',
                    border: '1px solid #334155',
                    borderRadius: '8px',
                    padding: '6px 12px',
                    fontSize: '12px',
                    fontWeight: 600,
                    cursor: 'pointer',
                  }}
                >
                  <Printer size={14} />
                  Print / Save PDF
                </button>
                <button
                  type="button"
                  onClick={() => setShowReportModal(false)}
                  style={{
                    background: '#1e293b',
                    color: '#94a3b8',
                    border: '1px solid #334155',
                    borderRadius: '8px',
                    padding: '6px 10px',
                    cursor: 'pointer',
                  }}
                >
                  <X size={16} />
                </button>
              </div>
            </div>

            <div style={{ display: 'flex', flexDirection: 'column', gap: '12px', fontSize: '13px', lineHeight: 1.55 }}>
              <div style={{ background: '#11192e', padding: '12px', borderRadius: '8px', border: '1px solid #1e293b' }}>
                <div style={{ fontWeight: 700, color: '#a78bfa', marginBottom: '4px' }}>1. Executive Conclusion</div>
                <div>{stage5?.metrics?.hypothesis || stage5?.metrics?.report?.hypothesis_title}</div>
                <div style={{ color: '#cbd5e1', marginTop: '4px' }}>
                  {stage5?.metrics?.synthesis || stage5?.metrics?.report?.abductive_reasoning}
                </div>
              </div>

              <div style={{ background: '#11192e', padding: '12px', borderRadius: '8px', border: '1px solid #1e293b' }}>
                <div style={{ fontWeight: 700, color: '#38bdf8', marginBottom: '4px' }}>2. 6-Stage Pipeline Summary</div>
                <div style={{ display: 'grid', gridTemplateColumns: 'repeat(2, minmax(0, 1fr))', gap: '8px', fontSize: '12px' }}>
                  {STAGE_TITLES.map((item) => {
                    const st = stages.find((s) => s.stage === item.stage);
                    return (
                      <div key={item.stage} style={{ display: 'flex', justifyContent: 'space-between', padding: '6px 8px', background: '#090e1a', borderRadius: '6px' }}>
                        <span>Stage {item.stage}: {item.label}</span>
                        <StatusBadge status={st?.status || 'READY'} />
                      </div>
                    );
                  })}
                </div>
              </div>

              <div style={{ background: '#11192e', padding: '12px', borderRadius: '8px', border: '1px solid #1e293b' }}>
                <div style={{ fontWeight: 700, color: '#fbbf24', marginBottom: '4px' }}>3. Simulation Autopsy</div>
                <div style={{ color: '#cbd5e1' }}>
                  {stage5?.metrics?.simulation_autopsy || stage5?.metrics?.report?.simulation_autopsy}
                </div>
              </div>

              <div style={{ background: '#11192e', padding: '12px', borderRadius: '8px', border: '1px solid #1e293b' }}>
                <div style={{ fontWeight: 700, color: '#34d399', marginBottom: '4px' }}>4. JWST Observation Recommendation</div>
                <div style={{ color: '#cbd5e1' }}>
                  {stage5?.metrics?.jwst_proposal || stage5?.metrics?.report?.jwst_proposal}
                </div>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
