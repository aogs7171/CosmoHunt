import React, { useCallback, useEffect, useMemo, useRef, useState } from 'react';
import Plotly from 'plotly.js-dist-min';
import createPlotlyComponent from 'react-plotly.js/factory';
import { Canvas, useFrame, useThree } from '@react-three/fiber';
import { Line, OrbitControls, Stars } from '@react-three/drei';
import {
  Activity,
  AlertTriangle,
  CheckCircle2,
  Cpu,
  Database,
  Eye,
  FileText,
  Info,
  MessageSquare,
  Orbit,
  Play,
  Plus,
  Printer,
  Radio,
  RefreshCw,
  RotateCcw,
  Send,
  ShieldAlert,
  ShieldCheck,
  Sliders,
  Sparkles,
  Telescope,
  Trash2,
  X,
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
  {
    case_id: 'CASE_4_MICROLENSING_BH',
    target_name: 'OGLE-2026-BLG-0412 (Isolated Stellar-Mass Black Hole)',
    sector: 'Galactic Bulge',
    description: 'Symmetric upward Paczynski microlensing spike (4.8x) from a 7.4 M_sun dark compact object.',
  },
  {
    case_id: 'CASE_5_RESONANT_CHAIN_TRAPPIST',
    target_name: 'K2-138 (Resonant 4-Planet Chain)',
    sector: 'K2 Campaign 12',
    description: 'Four sub-Neptunes in a synchronized 3:2 Mean Motion Resonance chain with MEGNO ~ 2.02.',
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
  CASE_4_MICROLENSING_BH: {
    whatIsIt: 'OGLE-2026-BLG-0412 — Galactic bulge background star monitored during a gravitational lensing event.',
    anomaly: 'Symmetric upward Paczyński brightness spike (A_max = 4.8x) caused by an invisible 7.4 M☉ dark compact object bending starlight, with zero transit dip.',
    watchFor: "Stage 2's Amplified MoE stream catching the upward magnification curve rather than discarding it as a false positive.",
  },
  CASE_5_RESONANT_CHAIN_TRAPPIST: {
    whatIsIt: 'K2-138 — Four closely packed sub-Neptune exoplanets orbiting a K-type star in a synchronized 3:2 Mean Motion Resonance chain.',
    anomaly: 'Overlapping multi-planet transit dips and gentle mutual gravitational nudges.',
    watchFor: 'Stage 3 confirming sufficient Hill Sphere spacing (Δa > 3.5 r_H) and Stage 4 REBOUND proving long-term orbital stability (MEGNO ≈ 2.02) despite tight packing.',
  },
};

const STARTER_QUESTIONS = [
  'Explain this target simply',
  'Why did Stage 3 pass or reject?',
  'What does MEGNO measure?',
  'How does CosmoHunt prevent hallucinations?',
];

const PLANET_COLORS = ['#38bdf8', '#34d399', '#a78bfa', '#fbbf24', '#f472b6'];
const ROGUE_COLORS = ['#f43f5e', '#fb923c', '#e879f9'];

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
          color: pinned ? '#38bdf8' : '#64748b',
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
            bottom: '135%',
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
            boxShadow: '0 10px 25px rgba(0,0,0,0.65)',
            zIndex: 70,
            pointerEvents: 'none',
            textAlign: 'left',
          }}
        >
          <div style={{ fontWeight: 700, color: '#38bdf8', marginBottom: '3px' }}>{term}</div>
          <div>{explanation}</div>
        </div>
      )}
    </span>
  );
}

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

function PlanetMesh({ body, index, rogueIndex }) {
  const meshRef = useRef();
  const scale = 28;
  const a = Math.max(0.4, (body.a_au || 0.05) * scale);
  const e = Math.min(0.85, Math.max(0, body.e || 0.02));
  const b = a * Math.sqrt(1 - e * e);
  const c = a * e;
  const inc = 0.03 * (index + 1);
  const speed = 0.45 / Math.pow(Math.max(0.02, body.a_au || 0.05), 0.7);
  const isRogue = Boolean(body.is_rogue) || rogueIndex >= 0;
  const color = isRogue
    ? ROGUE_COLORS[(rogueIndex >= 0 ? rogueIndex : 0) % ROGUE_COLORS.length]
    : PLANET_COLORS[index % PLANET_COLORS.length];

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
        color={isRogue ? color : '#334155'}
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
          emissiveIntensity={isRogue ? 0.65 : 0.45}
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

  if (['PASS', 'PASSED', 'CONFIRMED', 'STABLE', 'READY', 'ACTIVE', 'DONE', 'COMPLETE'].includes(s)) {
    bg = 'rgba(16, 185, 129, 0.15)';
    border = 'rgba(16, 185, 129, 0.45)';
    color = '#34d399';
  } else if (['REJECT', 'REJECTED', 'FAIL', 'FAILED', 'CHAOTIC'].includes(s)) {
    bg = 'rgba(244, 63, 94, 0.15)';
    border = 'rgba(244, 63, 94, 0.45)';
    color = '#fb7185';
  } else if (['RUNNING', 'WARNING', 'TTV_ANOMALY', 'TRIGGERED', 'MICROLENSING_CANDIDATE', 'SKIPPED'].includes(s)) {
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

function renderFormattedChatText(text) {
  if (!text) return null;
  const normalized = String(text).replace(/(^|\n)\s*\*\s+/g, '$1• ');
  const parts = normalized.split(/(\*\*[^*\n]+\*\*)/g);
  return parts.map((part, idx) => {
    if (part.startsWith('**') && part.endsWith('**') && part.length > 4) {
      return (
        <strong key={idx} style={{ color: '#f8fafc', fontWeight: 700 }}>
          {part.slice(2, -2)}
        </strong>
      );
    }
    return <React.Fragment key={idx}>{part.replace(/\*/g, '')}</React.Fragment>;
  });
}

export default function App() {
  const [cases, setCases] = useState(DEFAULT_CASES);
  const [selectedCase, setSelectedCase] = useState('CASE_1_VALIDATED');
  const [analysis, setAnalysis] = useState(null);
  const [activeStage, setActiveStage] = useState(0);
  const [animatedStage, setAnimatedStage] = useState(0);
  const [isRunning, setIsRunning] = useState(false);
  const [apiError, setApiError] = useState('');
  const [selectedStageDetail, setSelectedStageDetail] = useState(null);
  const [showReportModal, setShowReportModal] = useState(false);

  // Left column Light Curve toggle state: 'detrended' | 'phase'
  const [chartMode, setChartMode] = useState('detrended');

  // Center 3D camera preset
  const [losTrigger, setLosTrigger] = useState(0);

  // Right column Sandbox state
  const [massMultiplier, setMassMultiplier] = useState(1.0);
  const [eccentricity, setEccentricity] = useState(0.02);
  const [injectRogue, setInjectRogue] = useState(false);
  const [injectedBodies, setInjectedBodies] = useState([]);
  const [rogueDistanceAu, setRogueDistanceAu] = useState(0.45);
  const [rogueAngleDeg, setRogueAngleDeg] = useState(120);
  const [rogueMassEarth, setRogueMassEarth] = useState(15.0);
  const [sandboxData, setSandboxData] = useState(null);
  const [wsConnected, setWsConnected] = useState(false);

  // Right column tabs: 'sandbox' | 'vault' | 'abductive'
  const [rightTab, setRightTab] = useState('sandbox');

  // AI Mission Copilot Chatbot state
  const [chatOpen, setChatOpen] = useState(false);
  const [chatMessages, setChatMessages] = useState([
    {
      role: 'assistant',
      text: 'Hello! I am CosmoHunt AI. Ask me anything about the active benchmark target, physics guardrails, MEGNO stability, or how CosmoHunt prevents AI hallucinations.',
      engine: 'copilot',
    },
  ]);
  const [chatInput, setChatInput] = useState('');
  const [chatLoading, setChatLoading] = useState(false);
  const chatEndRef = useRef(null);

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

  useEffect(() => {
    if (chatOpen && chatEndRef.current) {
      chatEndRef.current.scrollIntoView({ behavior: 'smooth' });
    }
  }, [chatMessages, chatOpen]);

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
            injected_bodies: injectedBodies,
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
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [selectedCase]);

  const sendSandboxUpdate = useCallback(
    (nextMass, nextEcc, nextRogue, nextInjected = injectedBodies) => {
      if (wsRef.current && wsRef.current.readyState === WebSocket.OPEN) {
        wsRef.current.send(
          JSON.stringify({
            case_id: selectedCase,
            mass_multiplier: nextMass,
            eccentricity: nextEcc,
            inject_rogue_body: nextRogue,
            injected_bodies: nextInjected,
          })
        );
      }
    },
    [selectedCase, injectedBodies]
  );

  const handleInjectCustomRogue = () => {
    if (injectedBodies.length >= 3) return;
    const nextIdx = injectedBodies.length + 1;
    const newBody = {
      name: `Rogue-${nextIdx}`,
      mass_earth: rogueMassEarth,
      semi_major_axis_au: rogueDistanceAu,
      angle_deg: rogueAngleDeg,
    };
    const nextList = [...injectedBodies, newBody];
    setInjectedBodies(nextList);
    sendSandboxUpdate(massMultiplier, eccentricity, injectRogue, nextList);
  };

  const handleRemoveCustomRogue = (idxToRemove) => {
    const nextList = injectedBodies.filter((_, idx) => idx !== idxToRemove);
    setInjectedBodies(nextList);
    sendSandboxUpdate(massMultiplier, eccentricity, injectRogue, nextList);
  };

  const handleResetSandbox = () => {
    setMassMultiplier(1.0);
    setEccentricity(0.02);
    setInjectRogue(false);
    setInjectedBodies([]);
    sendSandboxUpdate(1.0, 0.02, false, []);
  };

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
        await new Promise((r) => setTimeout(r, 200));
      }
    } catch (err) {
      setApiError(`Backend unreachable (${err.message}). Start FastAPI on :8000.`);
      setAnimatedStage(0);
      setActiveStage(0);
    } finally {
      setIsRunning(false);
    }
  };

  useEffect(() => {
    setAnalysis(null);
    setSandboxData(null);
    setActiveStage(0);
    setAnimatedStage(0);
    setIsRunning(false);
    setSelectedStageDetail(null);
    setApiError('');
    setInjectedBodies([]);
    setInjectRogue(false);
    setMassMultiplier(1.0);
    setEccentricity(0.02);
  }, [selectedCase]);

  const askCopilot = async (questionText) => {
    const q = (questionText || '').trim();
    if (!q || chatLoading) return;
    setChatMessages((prev) => [...prev, { role: 'user', text: q }]);
    setChatInput('');
    setChatLoading(true);
    try {
      const res = await fetch(`${API_BASE}/api/chat`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ case_id: selectedCase, question: q }),
      });
      if (!res.ok) {
        throw new Error(`Chat API returned ${res.status}`);
      }
      const data = await res.json();
      setChatMessages((prev) => [
        ...prev,
        {
          role: 'assistant',
          text: data.answer || 'No response received.',
          engine: data.engine || 'offline-heuristic',
        },
      ]);
    } catch (err) {
      setChatMessages((prev) => [
        ...prev,
        {
          role: 'assistant',
          text: `Unable to reach CosmoHunt AI backend (${err.message}). Ensure FastAPI is running on :8000.`,
          engine: 'error',
        },
      ]);
    } finally {
      setChatLoading(false);
    }
  };

  const isPipelineComplete = Boolean(analysis) && !isRunning && animatedStage >= 6;

  const stages = analysis?.stages || [];
  const stage1 = stages.find((s) => s.stage === 1);
  const stage2 = stages.find((s) => s.stage === 2);
  const stage3 = stages.find((s) => s.stage === 3);
  const stage4 = stages.find((s) => s.stage === 4);
  const stage5 = stages.find((s) => s.stage === 5);

  const lcData = analysis?.telemetry || analysis?.light_curve || {};
  const plotlyTraces = useMemo(() => {
    const foldedY = lcData.folded_flux || lcData.phase_flux;
    if (chartMode === 'phase' && lcData.phase && foldedY) {
      return [
        {
          x: lcData.phase,
          y: foldedY,
          type: 'scatter',
          mode: 'markers',
          marker: { color: '#38bdf8', size: 4, opacity: 0.78 },
          name: 'Phase-Folded Flux',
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
  }, [chartMode, lcData]);

  const bodies = useMemo(() => {
    if (sandboxData?.bodies?.length) return sandboxData.bodies;
    return (analysis?.planets || []).map((p, idx) => ({
      id: `planet_${idx + 1}`,
      name: p.name || `Planet ${idx + 1}`,
      is_rogue: false,
      a_au: p.a_au || 0.05 * (idx + 1),
      e: p.eccentricity || p.e || 0.02,
    }));
  }, [sandboxData, analysis]);

  const megnoValue = sandboxData?.megno ?? stage4?.metrics?.megno_post_injection ?? stage4?.metrics?.megno_baseline ?? 2.01;
  const stabilityLabel = sandboxData?.stability ?? (megnoValue < 3.0 ? 'STABLE' : 'CHAOTIC');

  const aggregatedCalcs = useMemo(
    () =>
      stages.flatMap((st) =>
        (st.detailed_report?.calculations || []).map((calc) => ({
          stage: st.stage,
          text: calc,
        }))
      ),
    [stages]
  );

  const aggregatedDiscarded = useMemo(
    () =>
      stages.flatMap((st) =>
        (st.detailed_report?.discarded_items || []).map((item) => ({
          stage: st.stage,
          text: item,
        }))
      ),
    [stages]
  );

  const activeBriefing = MISSION_BRIEFINGS[selectedCase] || {
    whatIsIt: analysis?.description || 'Selected astrophysical benchmark target.',
    anomaly: 'Inspect Stage 1–3 telemetry and Stage 4 REBOUND stability diagnostics.',
    watchFor: 'Run the full 6-stage pipeline and click any stage card for its execution dossier.',
  };

  let rogueCounter = -1;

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
            onClick={() => setChatOpen((prev) => !prev)}
            style={{
              display: 'inline-flex',
              alignItems: 'center',
              gap: '7px',
              background: chatOpen ? 'rgba(56, 189, 248, 0.16)' : '#11192e',
              color: '#38bdf8',
              border: '1px solid #38bdf8',
              borderRadius: '8px',
              padding: '8px 12px',
              fontSize: '12px',
              fontWeight: 600,
              cursor: 'pointer',
            }}
          >
            <MessageSquare size={14} />
            Ask CosmoHunt AI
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
          <div style={{ color: '#cbd5e1', lineHeight: 1.4 }}>{activeBriefing.whatIsIt}</div>
        </div>
        <div>
          <div style={{ fontSize: '10px', fontWeight: 700, color: '#fbbf24', textTransform: 'uppercase', marginBottom: '2px' }}>
            What Anomaly Is Present
          </div>
          <div style={{ color: isPipelineComplete ? '#cbd5e1' : '#94a3b8', fontStyle: isPipelineComplete ? 'normal' : 'italic', lineHeight: 1.4 }}>
            {isPipelineComplete
              ? activeBriefing.anomaly
              : isRunning
                ? `Evaluating Stage ${animatedStage || 1} of 6...`
                : 'Awaiting pipeline execution...'}
          </div>
        </div>
        <div>
          <div style={{ fontSize: '10px', fontWeight: 700, color: '#34d399', textTransform: 'uppercase', marginBottom: '2px' }}>
            What Evaluators Should Watch For
          </div>
          <div style={{ color: isPipelineComplete ? '#cbd5e1' : '#94a3b8', fontStyle: isPipelineComplete ? 'normal' : 'italic', lineHeight: 1.4 }}>
            {isPipelineComplete
              ? activeBriefing.watchFor
              : isRunning
                ? `Evaluating Stage ${animatedStage || 1} of 6...`
                : 'Awaiting pipeline execution...'}
          </div>
        </div>
      </div>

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
          const isSelected = selectedStageDetail === item.stage;
          const isRevealed = animatedStage >= item.stage;
          const stageStatus =
            isRunning && animatedStage === item.stage
              ? 'RUNNING'
              : isRevealed && st?.status
                ? st.status
                : 'STANDBY';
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
                background: isSelected ? '#172542' : isCurrent ? '#11192e' : '#0c1222',
                border: isSelected ? '1px solid #a78bfa' : isCurrent ? '1px solid #38bdf8' : '1px solid #1e293b',
                color: '#e2e8f0',
                cursor: 'pointer',
                textAlign: 'left',
                opacity: !isRunning && !analysis ? 0.85 : isRevealed ? 1 : 0.45,
                transition: 'all 0.2s ease',
              }}
            >
              <div style={{ display: 'flex', width: '100%', justifyContent: 'space-between', alignItems: 'center' }}>
                <span style={{ fontSize: '11px', fontWeight: 700, color: '#38bdf8' }}>STAGE {item.stage}</span>
                <StatusBadge status={stageStatus} />
              </div>
              <div style={{ fontSize: '12px', fontWeight: 600 }}>{item.label}</div>
              <div style={{ fontSize: '11px', color: '#94a3b8', display: 'flex', justifyContent: 'space-between', width: '100%' }}>
                <span>{isRevealed && st?.elapsed_ms !== undefined ? `${st.elapsed_ms.toFixed(1)} ms` : '-- ms'}</span>
                <span style={{ color: '#64748b', fontSize: '10px' }}>{isSelected ? 'Hide Dossier' : 'View Dossier'}</span>
              </div>
            </button>
          );
        })}
      </div>

      {/* Interactive Stage Execution Dossier */}
      {selectedStageDetail !== null && (() => {
        const stObj = stages.find((s) => s.stage === selectedStageDetail) || {};
        const stageTitle = STAGE_TITLES.find((t) => t.stage === selectedStageDetail)?.label || `Stage ${selectedStageDetail}`;
        const report = stObj.detailed_report || {};
        const calculations = report.calculations || [
          `Run the pipeline to inspect substituted physics equations for Stage ${selectedStageDetail}.`,
        ];
        const discardedItems = report.discarded_items || [
          'No discarded data or artifacts logged for this stage.',
        ];
        const plainSummary =
          report.plain_english_summary ||
          `Stage ${selectedStageDetail} (${stageTitle}) executes deterministic astrophysics checks and telemetry processing for ${analysis?.target_name || selectedCase}.`;
        const evo = stObj.metrics?.evolution_series;
        const hasTimelapse = selectedStageDetail === 4 && evo && Array.isArray(evo.orbit_steps) && evo.orbit_steps.length > 0;

        return (
          <div
            style={{
              margin: '10px 20px 0',
              padding: '14px 18px',
              borderRadius: '10px',
              background: '#0f172a',
              border: '1px solid #38bdf8',
              fontSize: '12px',
              boxShadow: '0 12px 30px rgba(2, 6, 23, 0.55)',
            }}
          >
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '10px' }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
                <span style={{ fontWeight: 700, fontSize: '13px', color: '#38bdf8' }}>
                  STAGE {selectedStageDetail} EXECUTION DOSSIER — {stageTitle.toUpperCase()}
                </span>
                <StatusBadge status={stObj.status || 'READY'} />
                {stObj.elapsed_ms !== undefined && (
                  <span style={{ color: '#94a3b8', fontSize: '11px' }}>({stObj.elapsed_ms.toFixed(2)} ms)</span>
                )}
              </div>
              <button
                type="button"
                onClick={() => setSelectedStageDetail(null)}
                style={{ background: 'transparent', border: 'none', color: '#94a3b8', cursor: 'pointer' }}
              >
                <X size={16} />
              </button>
            </div>

            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(3, minmax(0, 1fr))', gap: '14px' }}>
              <div style={{ background: '#090e1a', padding: '10px 12px', borderRadius: '8px', border: '1px solid #1e293b' }}>
                <div style={{ fontSize: '10px', fontWeight: 700, color: '#38bdf8', textTransform: 'uppercase', marginBottom: '6px' }}>
                  Substituted Physics Calculations
                </div>
                <ul style={{ margin: 0, paddingLeft: '16px', color: '#e2e8f0', lineHeight: 1.5 }}>
                  {calculations.map((calc, i) => (
                    <li key={i} style={{ marginBottom: '4px', fontFamily: 'ui-monospace, SFMono-Regular, Menlo, monospace', fontSize: '11px' }}>
                      {calc}
                    </li>
                  ))}
                </ul>
              </div>

              <div style={{ background: '#090e1a', padding: '10px 12px', borderRadius: '8px', border: '1px solid #1e293b' }}>
                <div style={{ fontSize: '10px', fontWeight: 700, color: '#fbbf24', textTransform: 'uppercase', marginBottom: '6px' }}>
                  Discarded Data / Artifacts Log
                </div>
                <ul style={{ margin: 0, paddingLeft: '16px', color: '#cbd5e1', lineHeight: 1.5 }}>
                  {discardedItems.map((item, i) => (
                    <li key={i} style={{ marginBottom: '4px' }}>
                      {item}
                    </li>
                  ))}
                </ul>
              </div>

              <div style={{ background: '#090e1a', padding: '10px 12px', borderRadius: '8px', border: '1px solid #1e293b' }}>
                <div style={{ fontSize: '10px', fontWeight: 700, color: '#34d399', textTransform: 'uppercase', marginBottom: '6px' }}>
                  Plain-English Explainer
                </div>
                <p style={{ margin: 0, color: '#e2e8f0', lineHeight: 1.55 }}>{plainSummary}</p>
              </div>
            </div>

            {/* Stage 4 REBOUND Orbital Evolution Timelapse */}
            {selectedStageDetail === 4 && (
              <div style={{ marginTop: '12px', background: '#060913', borderRadius: '8px', border: '1px solid #1e293b', padding: '10px 12px' }}>
                <div style={{ fontSize: '11px', fontWeight: 700, color: '#a78bfa', marginBottom: '6px', display: 'flex', alignItems: 'center', gap: '6px' }}>
                  <Orbit size={14} />
                  REBOUND IAS15 Orbital Evolution Timelapse (MEGNO &amp; Eccentricity vs. Simulated Orbits)
                </div>
                {hasTimelapse ? (
                  <Plot
                    key={`timelapse-${selectedCase}`}
                    data={[
                      {
                        x: evo.orbit_steps,
                        y: evo.megno_history,
                        type: 'scatter',
                        mode: 'lines+markers',
                        name: 'MEGNO ⟨Y⟩',
                        line: { color: '#38bdf8', width: 2 },
                        marker: { size: 4 },
                        yaxis: 'y',
                      },
                      {
                        x: evo.orbit_steps,
                        y: evo.eccentricity_history,
                        type: 'scatter',
                        mode: 'lines',
                        name: 'Inner Eccentricity (e)',
                        line: { color: '#fbbf24', width: 2, dash: 'dot' },
                        yaxis: 'y2',
                      },
                    ]}
                    useResizeHandler
                    layout={{
                      height: 210,
                      margin: { l: 48, r: 52, t: 16, b: 36 },
                      paper_bgcolor: '#060913',
                      plot_bgcolor: '#060913',
                      font: { color: '#94a3b8', size: 11 },
                      xaxis: { title: 'Simulated Orbits', gridcolor: '#1e293b', autorange: true },
                      yaxis: { title: 'MEGNO ⟨Y⟩', gridcolor: '#1e293b', autorange: true },
                      yaxis2: {
                        title: 'Eccentricity (e)',
                        overlaying: 'y',
                        side: 'right',
                        showgrid: false,
                        autorange: true,
                      },
                      legend: { orientation: 'h', y: 1.18, font: { size: 10 } },
                    }}
                    config={{ displayModeBar: false, responsive: true }}
                    style={{ width: '100%', height: '210px' }}
                  />
                ) : (
                  <div style={{ color: '#94a3b8', fontSize: '11px', padding: '10px 0' }}>
                    No orbital evolution timelapse was generated (Stage 4 was skipped because Stage 3 Physics Guardrails rejected this target).
                  </div>
                )}
              </div>
            )}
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
                onClick={() => setChartMode('detrended')}
                style={{
                  padding: '4px 8px',
                  fontSize: '11px',
                  borderRadius: '6px',
                  border: '1px solid #334155',
                  background: chartMode === 'detrended' ? '#0284c7' : '#11192e',
                  color: '#fff',
                  cursor: 'pointer',
                }}
              >
                Raw / Detrended
              </button>
              <button
                type="button"
                onClick={() => setChartMode('phase')}
                style={{
                  padding: '4px 8px',
                  fontSize: '11px',
                  borderRadius: '6px',
                  border: '1px solid #334155',
                  background: chartMode === 'phase' ? '#0284c7' : '#11192e',
                  color: '#fff',
                  cursor: 'pointer',
                }}
              >
                Phase-Folded
              </button>
            </div>
          </div>

          {!isPipelineComplete ? (
            <div
              style={{
                flex: 1,
                minHeight: '420px',
                display: 'flex',
                flexDirection: 'column',
                alignItems: 'center',
                justifyContent: 'center',
                gap: '10px',
                background: '#060913',
                borderRadius: '8px',
                border: '1px dashed #1e293b',
                padding: '24px',
                textAlign: 'center',
              }}
            >
              <Activity size={28} color="#38bdf8" style={{ opacity: 0.8 }} />
              <div style={{ fontSize: '13px', fontWeight: 700, color: '#e2e8f0' }}>
                {isRunning
                  ? `Evaluating Stage ${animatedStage || 1} of 6...`
                  : 'Awaiting pipeline execution...'}
              </div>
              <div style={{ fontSize: '12px', color: '#94a3b8', maxWidth: '300px', lineHeight: 1.5 }}>
                {isRunning
                  ? 'Ingesting light curve telemetry, running Mixture-of-Experts triage, and verifying Astropy physics guardrails.'
                  : 'Click "Run Full 6-Stage Pipeline" to reveal the detrended light curve, MoE triage scores, and Stage 3 physics guardrails.'}
              </div>
              <StatusBadge status={isRunning ? 'RUNNING' : 'STANDBY'} />
            </div>
          ) : (
            <>
              {/* Plotly Light Curve */}
          <div style={{ background: '#060913', borderRadius: '8px', border: '1px solid #1e293b', overflow: 'hidden', minHeight: '220px' }}>
            <Plot
              key={chartMode}
              data={plotlyTraces}
              useResizeHandler
              layout={{
                height: 220,
                margin: { l: 46, r: 14, t: 16, b: 36 },
                paper_bgcolor: '#060913',
                plot_bgcolor: '#060913',
                font: { color: '#94a3b8', size: 11 },
                xaxis: {
                  title: chartMode === 'phase' ? 'Orbital Phase [-0.5 to +0.5]' : 'Observation Time [Days]',
                  gridcolor: '#1e293b',
                  autorange: true,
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
                dx={stage1?.metrics?.max_centroid_dx_px ?? stage1?.metrics?.centroid_dx_px ?? '0.012'} px, dy=
                {stage1?.metrics?.max_centroid_dy_px ?? stage1?.metrics?.centroid_dy_px ?? '0.009'} px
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
                <InfoTooltip
                  term="Mixture-of-Experts Triage"
                  explanation="Runs three parallel detectors: BoxLeastSquares for periodic transits, Amplified Stream for upward microlensing spikes, and IsolationForest for novel anomalies."
                />
              </span>
              <StatusBadge status={stage2?.status || 'READY'} />
            </div>
            <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr 1fr', gap: '8px', fontSize: '11px' }}>
              <div style={{ background: '#0c1222', padding: '6px 8px', borderRadius: '6px', border: '1px solid #1e293b' }}>
                <div style={{ color: '#94a3b8', display: 'flex', alignItems: 'center' }}>
                  BLS Transit
                  <InfoTooltip
                    term="BoxLeastSquares (BLS)"
                    explanation="Searches for repeating box-shaped brightness dips caused by an orbiting planet crossing in front of its star."
                  />
                </div>
                <div style={{ fontWeight: 700, color: '#38bdf8' }}>
                  {stage2?.metrics?.bls_period_days ? `${stage2.metrics.bls_period_days} d` : '--'}
                </div>
              </div>
              <div style={{ background: '#0c1222', padding: '6px 8px', borderRadius: '6px', border: '1px solid #1e293b' }}>
                <div style={{ color: '#94a3b8', display: 'flex', alignItems: 'center' }}>
                  Microlensing
                  <InfoTooltip
                    term="Gravitational Microlensing"
                    explanation="Measures symmetric upward brightness magnification (Paczyński curve) caused by a massive dark object bending background starlight."
                  />
                </div>
                <div style={{ fontWeight: 700, color: '#fbbf24' }}>
                  {stage2?.metrics?.microlensing_amplification_max
                    ? `${stage2.metrics.microlensing_amplification_max}x`
                    : stage2?.metrics?.microlensing_score ?? '0.04'}
                </div>
              </div>
              <div style={{ background: '#0c1222', padding: '6px 8px', borderRadius: '6px', border: '1px solid #1e293b' }}>
                <div style={{ color: '#94a3b8', display: 'flex', alignItems: 'center' }}>
                  IsolationForest
                  <InfoTooltip
                    term="IsolationForest Anomaly Score"
                    explanation="Unsupervised ML outlier detector that flags unusual residuals not explained by standard transit models."
                  />
                </div>
                <div style={{ fontWeight: 700, color: '#a78bfa' }}>
                  {stage2?.metrics?.anomaly_fraction ?? stage2?.metrics?.anomaly_score ?? '0.18'}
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
                <InfoTooltip
                  term="Deterministic Physics Guardrails"
                  explanation="Astropy rules engine that rejects impossible candidates before orbital simulation or AI synthesis."
                />
              </span>
              <StatusBadge status={stage3?.status || 'PASS'} />
            </div>
            <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr 1fr', gap: '8px', fontSize: '11px' }}>
              <div style={{ background: '#0c1222', padding: '8px', borderRadius: '6px', border: '1px solid #1e293b' }}>
                <div style={{ color: '#94a3b8', marginBottom: '4px', display: 'flex', alignItems: 'center' }}>
                  Roche Limit
                  <InfoTooltip
                    term="Roche Limit"
                    explanation="Minimum orbital distance a planet can survive before the host star's tidal gravity rips it apart."
                  />
                </div>
                <StatusBadge status={stage3?.metrics?.roche_pass === false ? 'REJECT' : 'PASS'} />
              </div>
              <div style={{ background: '#0c1222', padding: '8px', borderRadius: '6px', border: '1px solid #1e293b' }}>
                <div style={{ color: '#94a3b8', marginBottom: '4px', display: 'flex', alignItems: 'center' }}>
                  Hill Sphere
                  <InfoTooltip
                    term="Hill Sphere Spacing"
                    explanation="Checks that adjacent planets are separated by enough mutual Hill radii (Δa > 3.5 r_H) to avoid immediate collisions."
                  />
                </div>
                <StatusBadge status={stage3?.metrics?.hill_pass === false ? 'REJECT' : 'PASS'} />
              </div>
              <div style={{ background: '#0c1222', padding: '8px', borderRadius: '6px', border: '1px solid #1e293b' }}>
                <div style={{ color: '#94a3b8', marginBottom: '4px', display: 'flex', alignItems: 'center' }}>
                  Bulk Density
                  <InfoTooltip
                    term="Keplerian Bulk Density"
                    explanation="Compares implied planet density against physical limits. Densities far above iron/degenerate matter (~48 g/cm³) indicate a grazing binary star."
                  />
                </div>
                <StatusBadge status={stage3?.metrics?.density_pass === false ? 'REJECT' : 'PASS'} />
              </div>
            </div>
          </div>
            </>
          )}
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
              <InfoTooltip
                term="3D Digital Twin"
                explanation="Interactive WebGL Keplerian & REBOUND IAS15 orbital model. Drag to rotate, scroll to zoom, or click Telescope Line-of-Sight."
              />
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

              {/* Host Star & Orbiting Planets (revealed once Stage 6 completes) */}
              {isPipelineComplete && (
                <>
                  <mesh>
                    <sphereGeometry args={[0.55, 32, 32]} />
                    <meshStandardMaterial color="#fde047" emissive="#f59e0b" emissiveIntensity={1.6} />
                  </mesh>

                  {bodies.map((body, idx) => {
                    const isRogueBody = Boolean(body.is_rogue) || (injectRogue && idx === bodies.length - 1 && injectedBodies.length === 0);
                    if (isRogueBody) {
                      rogueCounter += 1;
                    }
                    return (
                      <PlanetMesh
                        key={body.id || `${body.name}-${idx}`}
                        body={body}
                        index={idx}
                        rogueIndex={isRogueBody ? rogueCounter : -1}
                      />
                    );
                  })}
                </>
              )}

              <CameraController presetTrigger={losTrigger} />
            </Canvas>

            {!isPipelineComplete && (
              <div
                style={{
                  position: 'absolute',
                  inset: 0,
                  display: 'flex',
                  flexDirection: 'column',
                  alignItems: 'center',
                  justifyContent: 'center',
                  gap: '10px',
                  background: 'rgba(2, 4, 10, 0.72)',
                  backdropFilter: 'blur(2px)',
                  padding: '20px',
                  textAlign: 'center',
                  zIndex: 10,
                }}
              >
                <Orbit size={32} color="#38bdf8" style={{ opacity: 0.85 }} />
                <div style={{ fontSize: '14px', fontWeight: 700, color: '#e2e8f0' }}>
                  Awaiting Stage 6 Digital Twin synthesis...
                </div>
                <div style={{ fontSize: '12px', color: '#94a3b8', maxWidth: '300px', lineHeight: 1.5 }}>
                  {isRunning
                    ? `Evaluating Stage ${animatedStage || 1} of 6. 3D orbital geometry will reveal once Stage 6 finishes.`
                    : 'Run the 6-stage pipeline to synthesize the host star, orbital ellipses, and 3D planetary system.'}
                </div>
                <StatusBadge status={isRunning ? 'RUNNING' : 'STANDBY'} />
              </div>
            )}

            <div
              style={{
                position: 'absolute',
                bottom: '10px',
                left: '10px',
                background: 'rgba(6, 9, 19, 0.85)',
                border: '1px solid #1e293b',
                borderRadius: '8px',
                padding: '6px 10px',
                fontSize: '11px',
                color: '#cbd5e1',
                display: 'flex',
                alignItems: 'center',
                gap: '10px',
                zIndex: 11,
              }}
            >
              <span>
                Bodies Rendered: <strong>{isPipelineComplete ? bodies.length : 0}</strong>
              </span>
              <span>|</span>
              <span>
                WS:{' '}
                <span style={{ color: wsConnected ? '#34d399' : '#fb7185', fontWeight: 700 }}>
                  {wsConnected ? 'LIVE' : 'OFFLINE'}
                </span>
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
            <div style={{ display: 'flex', flexDirection: 'column', gap: '10px' }}>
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
                  <div style={{ fontSize: '11px', color: '#94a3b8', textTransform: 'uppercase', display: 'flex', alignItems: 'center' }}>
                    REBOUND IAS15 MEGNO (500 Orbits)
                    <InfoTooltip
                      term="MEGNO Chaos Indicator (⟨Y⟩)"
                      explanation="Mean Exponential Growth of Nearby Orbits. A value near 2.0 indicates regular, stable orbits; values > 4.0 indicate gravitational chaos."
                    />
                  </div>
                  <div style={{ fontSize: '26px', fontWeight: 800, color: megnoValue < 3.0 ? '#34d399' : '#fb7185' }}>
                    {Number(megnoValue).toFixed(2)}
                  </div>
                </div>
                <StatusBadge status={stabilityLabel} />
              </div>

              {/* Planet Mass Slider */}
              <div style={{ background: '#11192e', border: '1px solid #1e293b', borderRadius: '10px', padding: '10px 12px' }}>
                <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '12px', marginBottom: '6px' }}>
                  <span style={{ display: 'flex', alignItems: 'center' }}>
                    Planet Mass Multiplier
                    <InfoTooltip
                      term="Planet Mass Multiplier"
                      explanation="Scales all existing planets' masses in the live REBOUND IAS15 simulation to test gravitational perturbation thresholds."
                    />
                  </span>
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
              <div style={{ background: '#11192e', border: '1px solid #1e293b', borderRadius: '10px', padding: '10px 12px' }}>
                <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '12px', marginBottom: '6px' }}>
                  <span style={{ display: 'flex', alignItems: 'center' }}>
                    Orbital Eccentricity (e)
                    <InfoTooltip
                      term="Orbital Eccentricity (e)"
                      explanation="Measures how stretched the inner planet's orbit is (0 = circular, 0.6 = highly elliptical, increasing orbit-crossing risk)."
                    />
                  </span>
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

              {/* Inject Hidden Body (2:1 MMR) Quick Toggle */}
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
                  padding: '10px 12px',
                  borderRadius: '10px',
                  border: injectRogue ? '1px solid #f43f5e' : '1px solid #334155',
                  background: injectRogue ? 'rgba(244, 63, 94, 0.14)' : '#11192e',
                  color: '#e2e8f0',
                  fontSize: '12px',
                  fontWeight: 600,
                  cursor: 'pointer',
                }}
              >
                <span style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                  <Radio size={15} color={injectRogue ? '#fb7185' : '#94a3b8'} />
                  Inject Hidden Perturber (2:1 MMR)
                  <InfoTooltip
                    term="2:1 Mean Motion Resonance"
                    explanation="Places the benchmark hidden companion at a 2:1 orbital period resonance to test if it stabilizes TTVs."
                  />
                </span>
                <StatusBadge status={injectRogue ? 'ACTIVE' : 'OFF'} />
              </button>

              {/* Multi-Rogue Planet Injector (Up to 3) */}
              <div style={{ background: '#11192e', border: '1px solid #1e293b', borderRadius: '10px', padding: '12px', display: 'flex', flexDirection: 'column', gap: '8px' }}>
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', fontSize: '12px', fontWeight: 700 }}>
                  <span style={{ display: 'flex', alignItems: 'center' }}>
                    Custom Rogue Planet Injector ({injectedBodies.length}/3)
                    <InfoTooltip
                      term="Multi-Rogue Planet Injection"
                      explanation="Inject up to 3 custom rogue planets with chosen orbital distance, insertion angle, and mass into the live 3D REBOUND simulation."
                    />
                  </span>
                  <button
                    type="button"
                    onClick={handleResetSandbox}
                    style={{
                      display: 'inline-flex',
                      alignItems: 'center',
                      gap: '4px',
                      background: '#0c1222',
                      border: '1px solid #334155',
                      borderRadius: '6px',
                      padding: '3px 8px',
                      color: '#cbd5e1',
                      fontSize: '11px',
                      cursor: 'pointer',
                    }}
                  >
                    <RotateCcw size={11} />
                    Reset System
                  </button>
                </div>

                <div>
                  <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '11px', color: '#94a3b8' }}>
                    <span>Orbital Distance (0.1–2.5 AU)</span>
                    <strong style={{ color: '#e2e8f0' }}>{rogueDistanceAu.toFixed(2)} AU</strong>
                  </div>
                  <input
                    type="range"
                    min="0.1"
                    max="2.5"
                    step="0.05"
                    value={rogueDistanceAu}
                    onChange={(e) => setRogueDistanceAu(parseFloat(e.target.value))}
                    style={{ width: '100%', accentColor: '#fb923c' }}
                  />
                </div>

                <div>
                  <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '11px', color: '#94a3b8' }}>
                    <span>Insertion Angle (0°–360°)</span>
                    <strong style={{ color: '#e2e8f0' }}>{rogueAngleDeg}°</strong>
                  </div>
                  <input
                    type="range"
                    min="0"
                    max="360"
                    step="5"
                    value={rogueAngleDeg}
                    onChange={(e) => setRogueAngleDeg(parseInt(e.target.value, 10))}
                    style={{ width: '100%', accentColor: '#fb923c' }}
                  />
                </div>

                <div>
                  <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '11px', color: '#94a3b8' }}>
                    <span>Mass (0.5–500 M⊕)</span>
                    <strong style={{ color: '#e2e8f0' }}>{rogueMassEarth.toFixed(1)} M⊕</strong>
                  </div>
                  <input
                    type="range"
                    min="0.5"
                    max="500"
                    step="0.5"
                    value={rogueMassEarth}
                    onChange={(e) => setRogueMassEarth(parseFloat(e.target.value))}
                    style={{ width: '100%', accentColor: '#fb923c' }}
                  />
                </div>

                <button
                  type="button"
                  onClick={handleInjectCustomRogue}
                  disabled={injectedBodies.length >= 3}
                  style={{
                    display: 'inline-flex',
                    alignItems: 'center',
                    justifyContent: 'center',
                    gap: '6px',
                    padding: '8px 10px',
                    borderRadius: '8px',
                    border: 'none',
                    background: injectedBodies.length >= 3 ? '#1e293b' : 'linear-gradient(135deg, #f43f5e, #fb923c)',
                    color: injectedBodies.length >= 3 ? '#64748b' : '#fff',
                    fontSize: '12px',
                    fontWeight: 700,
                    cursor: injectedBodies.length >= 3 ? 'not-allowed' : 'pointer',
                  }}
                >
                  <Plus size={14} />
                  {injectedBodies.length >= 3 ? 'Max 3 Rogue Bodies Active' : '+ Inject Rogue Body'}
                </button>

                {injectedBodies.length > 0 && (
                  <div style={{ display: 'flex', flexDirection: 'column', gap: '4px', marginTop: '2px' }}>
                    {injectedBodies.map((rb, idx) => (
                      <div
                        key={`${rb.name}-${idx}`}
                        style={{
                          display: 'flex',
                          justifyContent: 'space-between',
                          alignItems: 'center',
                          background: '#0c1222',
                          border: `1px solid ${ROGUE_COLORS[idx % ROGUE_COLORS.length]}`,
                          borderRadius: '6px',
                          padding: '5px 8px',
                          fontSize: '11px',
                        }}
                      >
                        <span style={{ display: 'flex', alignItems: 'center', gap: '6px' }}>
                          <span
                            style={{
                              width: '8px',
                              height: '8px',
                              borderRadius: '50%',
                              background: ROGUE_COLORS[idx % ROGUE_COLORS.length],
                            }}
                          />
                          <strong>{rb.name}</strong>: {rb.mass_earth} M⊕ @ {rb.semi_major_axis_au} AU ({rb.angle_deg}°)
                        </span>
                        <button
                          type="button"
                          onClick={() => handleRemoveCustomRogue(idx)}
                          aria-label={`Remove ${rb.name}`}
                          style={{ background: 'transparent', border: 'none', color: '#94a3b8', cursor: 'pointer', padding: 0 }}
                        >
                          <Trash2 size={12} />
                        </button>
                      </div>
                    ))}
                  </div>
                )}
              </div>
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

      {/* AI Mission Copilot Drawer */}
      {chatOpen && (
        <aside
          style={{
            position: 'fixed',
            top: '70px',
            right: '20px',
            bottom: '20px',
            width: '380px',
            maxWidth: 'calc(100vw - 40px)',
            background: '#0f172a',
            border: '1px solid #38bdf8',
            borderRadius: '14px',
            boxShadow: '0 25px 50px rgba(0, 0, 0, 0.75)',
            display: 'flex',
            flexDirection: 'column',
            zIndex: 80,
            overflow: 'hidden',
          }}
        >
          <div
            style={{
              padding: '12px 14px',
              background: '#11192e',
              borderBottom: '1px solid #1e293b',
              display: 'flex',
              justifyContent: 'space-between',
              alignItems: 'center',
            }}
          >
            <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
              <Sparkles size={16} color="#38bdf8" />
              <div>
                <div style={{ fontSize: '13px', fontWeight: 700, color: '#e2e8f0' }}>CosmoHunt AI Mission Copilot</div>
                <div style={{ fontSize: '10px', color: '#94a3b8' }}>Context: {analysis?.target_name || selectedCase}</div>
              </div>
            </div>
            <button
              type="button"
              onClick={() => setChatOpen(false)}
              style={{ background: 'transparent', border: 'none', color: '#94a3b8', cursor: 'pointer' }}
            >
              <X size={16} />
            </button>
          </div>

          {/* Starter Questions */}
          <div style={{ padding: '10px 12px', borderBottom: '1px solid #1e293b', display: 'flex', flexWrap: 'wrap', gap: '6px' }}>
            {STARTER_QUESTIONS.map((q) => (
              <button
                key={q}
                type="button"
                onClick={() => askCopilot(q)}
                disabled={chatLoading}
                style={{
                  background: '#11192e',
                  border: '1px solid #334155',
                  borderRadius: '999px',
                  padding: '4px 9px',
                  color: '#38bdf8',
                  fontSize: '11px',
                  cursor: 'pointer',
                }}
              >
                {q}
              </button>
            ))}
          </div>

          {/* Chat Transcript */}
          <div style={{ flex: 1, overflowY: 'auto', padding: '12px', display: 'flex', flexDirection: 'column', gap: '10px' }}>
            {chatMessages.map((msg, idx) => (
              <div
                key={idx}
                style={{
                  alignSelf: msg.role === 'user' ? 'flex-end' : 'flex-start',
                  maxWidth: '88%',
                  background: msg.role === 'user' ? '#0284c7' : '#11192e',
                  border: msg.role === 'user' ? 'none' : '1px solid #1e293b',
                  borderRadius: '10px',
                  padding: '8px 11px',
                  fontSize: '12px',
                  lineHeight: 1.5,
                  color: '#e2e8f0',
                }}
              >
                <div style={{ whiteSpace: 'pre-wrap' }}>
                  {msg.role === 'assistant' ? renderFormattedChatText(msg.text) : msg.text}
                </div>
              </div>
            ))}
            {chatLoading && (
              <div style={{ alignSelf: 'flex-start', fontSize: '11px', color: '#38bdf8', padding: '4px 8px' }}>
                CosmoHunt AI is analyzing telemetry...
              </div>
            )}
            <div ref={chatEndRef} />
          </div>

          {/* Input Bar */}
          <form
            onSubmit={(e) => {
              e.preventDefault();
              askCopilot(chatInput);
            }}
            style={{
              padding: '10px 12px',
              borderTop: '1px solid #1e293b',
              background: '#0c1222',
              display: 'flex',
              gap: '8px',
            }}
          >
            <input
              type="text"
              value={chatInput}
              onChange={(e) => setChatInput(e.target.value)}
              placeholder="Ask about this system or physics..."
              style={{
                flex: 1,
                background: '#11192e',
                border: '1px solid #334155',
                borderRadius: '8px',
                padding: '8px 10px',
                color: '#e2e8f0',
                fontSize: '12px',
                outline: 'none',
              }}
            />
            <button
              type="submit"
              disabled={chatLoading || !chatInput.trim()}
              style={{
                display: 'inline-flex',
                alignItems: 'center',
                justifyContent: 'center',
                background: '#0284c7',
                border: 'none',
                borderRadius: '8px',
                padding: '0 12px',
                color: '#fff',
                cursor: chatLoading ? 'wait' : 'pointer',
              }}
            >
              <Send size={14} />
            </button>
          </form>
        </aside>
      )}

      {/* Comprehensive Final Executive Discovery Report Modal */}
      {showReportModal && (
        <div
          style={{
            position: 'fixed',
            inset: 0,
            background: 'rgba(2, 6, 23, 0.84)',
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
              maxWidth: '880px',
              maxHeight: '90vh',
              overflowY: 'auto',
              background: '#0f172a',
              border: '1px solid #38bdf8',
              borderRadius: '14px',
              padding: '24px',
              color: '#e2e8f0',
              boxShadow: '0 25px 50px rgba(0,0,0,0.75)',
            }}
          >
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '16px', borderBottom: '1px solid #1e293b', paddingBottom: '12px' }}>
              <div>
                <div style={{ fontSize: '11px', fontWeight: 700, color: '#38bdf8', textTransform: 'uppercase' }}>
                  CosmoHunt Executive Discovery Dossier
                </div>
                <h2 style={{ margin: '2px 0 0', fontSize: '20px' }}>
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
                    padding: '7px 12px',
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
                    padding: '7px 10px',
                    cursor: 'pointer',
                  }}
                >
                  <X size={16} />
                </button>
              </div>
            </div>

            <div style={{ display: 'flex', flexDirection: 'column', gap: '14px', fontSize: '13px', lineHeight: 1.55 }}>
              {/* 1. Mission Overview */}
              <div style={{ background: '#11192e', padding: '14px', borderRadius: '10px', border: '1px solid #1e293b' }}>
                <div style={{ fontWeight: 700, color: '#38bdf8', marginBottom: '8px', fontSize: '13px' }}>
                  1. Mission Overview
                </div>
                <div style={{ display: 'grid', gridTemplateColumns: 'repeat(4, minmax(0, 1fr))', gap: '10px', fontSize: '12px', marginBottom: '8px' }}>
                  <div style={{ background: '#090e1a', padding: '8px', borderRadius: '6px' }}>
                    <div style={{ color: '#94a3b8', fontSize: '10px' }}>CASE ID</div>
                    <div style={{ fontWeight: 700 }}>{selectedCase}</div>
                  </div>
                  <div style={{ background: '#090e1a', padding: '8px', borderRadius: '6px' }}>
                    <div style={{ color: '#94a3b8', fontSize: '10px' }}>SECTOR</div>
                    <div style={{ fontWeight: 700 }}>{analysis?.sector || 'TESS / Galactic'}</div>
                  </div>
                  <div style={{ background: '#090e1a', padding: '8px', borderRadius: '6px' }}>
                    <div style={{ color: '#94a3b8', fontSize: '10px' }}>HOST STAR MASS</div>
                    <div style={{ fontWeight: 700 }}>{analysis?.stellar_params?.mass_solar ?? '--'} M☉</div>
                  </div>
                  <div style={{ background: '#090e1a', padding: '8px', borderRadius: '6px' }}>
                    <div style={{ color: '#94a3b8', fontSize: '10px' }}>TOTAL LATENCY</div>
                    <div style={{ fontWeight: 700 }}>{analysis?.total_elapsed_ms !== undefined ? `${analysis.total_elapsed_ms} ms` : '--'}</div>
                  </div>
                </div>
                <div style={{ color: '#cbd5e1', fontSize: '12px' }}>{activeBriefing.whatIsIt}</div>
              </div>

              {/* 2. 6-Stage Audit Table */}
              <div style={{ background: '#11192e', padding: '14px', borderRadius: '10px', border: '1px solid #1e293b' }}>
                <div style={{ fontWeight: 700, color: '#38bdf8', marginBottom: '8px', fontSize: '13px' }}>
                  2. 6-Stage Pipeline Audit Table
                </div>
                <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: '12px' }}>
                  <thead>
                    <tr style={{ borderBottom: '1px solid #334155', color: '#94a3b8', textAlign: 'left' }}>
                      <th style={{ padding: '6px 8px' }}>Stage</th>
                      <th style={{ padding: '6px 8px' }}>Module</th>
                      <th style={{ padding: '6px 8px' }}>Status</th>
                      <th style={{ padding: '6px 8px' }}>Time</th>
                      <th style={{ padding: '6px 8px' }}>Summary</th>
                    </tr>
                  </thead>
                  <tbody>
                    {STAGE_TITLES.map((item) => {
                      const st = stages.find((s) => s.stage === item.stage);
                      return (
                        <tr key={item.stage} style={{ borderBottom: '1px solid #1e293b' }}>
                          <td style={{ padding: '7px 8px', fontWeight: 700, color: '#38bdf8' }}>Stage {item.stage}</td>
                          <td style={{ padding: '7px 8px', fontWeight: 600 }}>{item.label}</td>
                          <td style={{ padding: '7px 8px' }}><StatusBadge status={st?.status || 'READY'} /></td>
                          <td style={{ padding: '7px 8px', color: '#94a3b8' }}>
                            {st?.elapsed_ms !== undefined ? `${st.elapsed_ms.toFixed(1)} ms` : '--'}
                          </td>
                          <td style={{ padding: '7px 8px', color: '#cbd5e1', fontSize: '11px' }}>
                            {st?.detailed_report?.plain_english_summary?.slice(0, 110) || 'Executed cleanly.'}
                            {(st?.detailed_report?.plain_english_summary?.length || 0) > 110 ? '…' : ''}
                          </td>
                        </tr>
                      );
                    })}
                  </tbody>
                </table>
              </div>

              {/* 3. Key Physics Equations & Discarded False Positives */}
              <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '12px' }}>
                <div style={{ background: '#11192e', padding: '14px', borderRadius: '10px', border: '1px solid #1e293b' }}>
                  <div style={{ fontWeight: 700, color: '#38bdf8', marginBottom: '6px', fontSize: '13px' }}>
                    3. Key Physics Equations
                  </div>
                  <ul style={{ margin: 0, paddingLeft: '16px', fontSize: '11px', color: '#cbd5e1' }}>
                    {aggregatedCalcs.slice(0, 8).map((c, idx) => (
                      <li key={idx} style={{ marginBottom: '4px' }}>
                        <strong style={{ color: '#38bdf8' }}>[S{c.stage}]</strong> {c.text}
                      </li>
                    ))}
                  </ul>
                </div>

                <div style={{ background: '#11192e', padding: '14px', borderRadius: '10px', border: '1px solid #1e293b' }}>
                  <div style={{ fontWeight: 700, color: '#fbbf24', marginBottom: '6px', fontSize: '13px' }}>
                    4. Discarded False Positives &amp; Artifacts
                  </div>
                  <ul style={{ margin: 0, paddingLeft: '16px', fontSize: '11px', color: '#cbd5e1' }}>
                    {aggregatedDiscarded.slice(0, 8).map((d, idx) => (
                      <li key={idx} style={{ marginBottom: '4px' }}>
                        <strong style={{ color: '#fbbf24' }}>[S{d.stage}]</strong> {d.text}
                      </li>
                    ))}
                  </ul>
                </div>
              </div>

              {/* 4. REBOUND Stability Verdict */}
              <div style={{ background: '#11192e', padding: '14px', borderRadius: '10px', border: '1px solid #1e293b' }}>
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '6px' }}>
                  <span style={{ fontWeight: 700, color: '#fbbf24', fontSize: '13px' }}>5. REBOUND IAS15 Stability Verdict</span>
                  <StatusBadge status={stage4?.metrics?.stability_verdict || stage4?.status || stabilityLabel} />
                </div>
                <div style={{ display: 'flex', gap: '16px', fontSize: '12px', marginBottom: '6px', color: '#e2e8f0' }}>
                  <span>Baseline MEGNO: <strong>{stage4?.metrics?.megno_baseline ?? '--'}</strong></span>
                  <span>Post-Injection MEGNO: <strong>{stage4?.metrics?.megno_post_injection ?? '--'}</strong></span>
                  <span>100-kyr Monte Carlo Survival: <strong>{stage4?.metrics?.monte_carlo_100kyr_survival ?? '--'}</strong></span>
                </div>
                <div style={{ color: '#cbd5e1', fontSize: '12px' }}>
                  {stage5?.metrics?.simulation_autopsy || stage5?.metrics?.report?.simulation_autopsy || stage4?.detailed_report?.plain_english_summary}
                </div>
              </div>

              {/* 5. AI Abductive Hypothesis & JWST Proposal */}
              <div style={{ background: '#11192e', padding: '14px', borderRadius: '10px', border: '1px solid #1e293b' }}>
                <div style={{ fontWeight: 700, color: '#a78bfa', marginBottom: '6px', fontSize: '13px' }}>
                  6. AI Abductive Hypothesis &amp; JWST Proposal
                </div>
                <div style={{ fontWeight: 700, color: '#e2e8f0', marginBottom: '4px' }}>
                  {stage5?.metrics?.hypothesis || stage5?.metrics?.report?.hypothesis_title || 'Awaiting Stage 5 synthesis'}
                </div>
                <div style={{ color: '#cbd5e1', marginBottom: '8px', fontSize: '12px' }}>
                  {stage5?.metrics?.synthesis || stage5?.metrics?.report?.abductive_reasoning}
                </div>
                <div style={{ background: '#090e1a', padding: '10px', borderRadius: '6px', border: '1px solid #1e293b' }}>
                  <div style={{ fontWeight: 700, color: '#34d399', fontSize: '11px', marginBottom: '3px' }}>
                    JWST OBSERVATION PROPOSAL
                  </div>
                  <div style={{ color: '#cbd5e1', fontSize: '12px' }}>
                    {stage5?.metrics?.jwst_proposal || stage5?.metrics?.report?.jwst_proposal}
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
