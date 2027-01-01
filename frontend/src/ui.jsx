import React, { Suspense, useEffect, useRef, useState } from 'react';
import { Canvas, useFrame } from '@react-three/fiber';
import { ContactShadows, OrbitControls } from '@react-three/drei';
import * as THREE from 'three';

const API = import.meta.env.VITE_API_URL || '';
async function api(path, options = {}) {
  const response = await fetch(`${API}${path}`, { headers: { 'Content-Type': 'application/json' }, ...options });
  if (!response.ok) throw new Error(`API ${response.status}`);
  return response.json();
}

function Baby({ x = 0, z = 0, action = 'wait' }) {
  const root = useRef(), head = useRef();
  useFrame(({ clock }) => {
    const t = clock.getElapsedTime();
    if (root.current) { root.current.position.y = 0.025 + Math.sin(t * 2.1) * 0.018; root.current.rotation.y = Math.sin(t * 0.55) * 0.035; }
    if (head.current) head.current.rotation.z = Math.sin(t * 1.15) * 0.025;
  });
  const moving = action.startsWith('move');
  return <group ref={root} position={[x, 0, z]} rotation={[0, moving ? 0.08 : 0, 0]}>
    <mesh position={[0, 0.48, 0]} castShadow><capsuleGeometry args={[0.245, 0.32, 8, 18]} /><meshStandardMaterial color="#d9ad91" roughness={0.9} /></mesh>
    <mesh position={[0, 0.49, 0.045]} castShadow><sphereGeometry args={[0.265, 28, 22]} /><meshStandardMaterial color="#e7e2d7" roughness={0.98} /></mesh>
    <group ref={head} position={[0, 1.055, 0.025]}>
      <mesh castShadow><sphereGeometry args={[0.345, 36, 28]} /><meshStandardMaterial color="#efc9ad" roughness={0.88} /></mesh>
      {[-1, 1].map(side => <mesh key={side} position={[side * 0.325, -0.015, -0.015]} castShadow><sphereGeometry args={[0.105, 18, 14]} /><meshStandardMaterial color="#e8b99d" roughness={0.9} /></mesh>)}
      {[-1, 1].map(side => <mesh key={side} position={[side * 0.125, 0.025, 0.305]}><sphereGeometry args={[0.039, 16, 12]} /><meshStandardMaterial color="#362b27" roughness={0.4} /></mesh>)}
      <mesh position={[0, -0.075, 0.34]}><sphereGeometry args={[0.052, 16, 12]} /><meshStandardMaterial color="#d89e82" roughness={0.9} /></mesh>
      <mesh position={[0, -0.17, 0.315]} rotation={[0, 0, Math.PI]}><torusGeometry args={[0.045, 0.009, 8, 18, Math.PI]} /><meshStandardMaterial color="#a55c57" roughness={0.8} /></mesh>
    </group>
    {[-1, 1].map(side => <group key={side} position={[side * 0.205, 0.57, 0.08]} rotation={[0.1, 0, side * (moving ? 0.55 : 0.28)]}>
      <mesh position={[0, -0.17, 0]} castShadow><capsuleGeometry args={[0.085, 0.27, 6, 12]} /><meshStandardMaterial color="#edc4a8" roughness={0.9} /></mesh>
      <mesh position={[0, -0.34, 0.015]} castShadow><sphereGeometry args={[0.09, 16, 12]} /><meshStandardMaterial color="#edc4a8" roughness={0.9} /></mesh>
    </group>)}
    {[-1, 1].map(side => <group key={side} position={[side * 0.13, 0.22, 0.12]} rotation={[0.15, 0, side * 0.2]}>
      <mesh position={[0, -0.055, 0]} castShadow><capsuleGeometry args={[0.095, 0.22, 6, 12]} /><meshStandardMaterial color="#edc4a8" roughness={0.9} /></mesh>
      <mesh position={[0, -0.17, 0.055]} castShadow><sphereGeometry args={[0.105, 16, 12]} /><meshStandardMaterial color="#edc4a8" roughness={0.9} /></mesh>
    </group>)}
  </group>;
}

function Room({ children }) {
  return <group>
    <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, -0.04, 0]} receiveShadow><planeGeometry args={[11, 11]} /><meshStandardMaterial color="#b7a894" roughness={0.92} /></mesh>
    <mesh position={[0, 1.7, -5.5]} receiveShadow><boxGeometry args={[11, 3.4, 0.14]} /><meshStandardMaterial color="#e8dfd0" /></mesh>
    <mesh position={[-5.5, 1.7, 0]} receiveShadow><boxGeometry args={[0.14, 3.4, 11]} /><meshStandardMaterial color="#eee6d9" /></mesh>
    <mesh position={[5.5, 1.7, 0]} receiveShadow><boxGeometry args={[0.14, 3.4, 11]} /><meshStandardMaterial color="#eee6d9" /></mesh>
    <mesh position={[0, 0.04, 0]} receiveShadow><boxGeometry args={[3.2, 0.08, 2.4]} /><meshStandardMaterial color="#c7b5a0" roughness={1} /></mesh>
    <group position={[-2.7, 0, -3.8]}><mesh position={[0, 0.55, 0]} castShadow><boxGeometry args={[2.2, 0.8, 0.8]} /><meshStandardMaterial color="#768579" roughness={0.9} /></mesh><mesh position={[0, 0.98, -0.18]} castShadow><boxGeometry args={[2.2, 0.25, 0.34]} /><meshStandardMaterial color="#879789" /></mesh></group>
    <group position={[2.7, 0, -3.3]}><mesh position={[0, 0.42, 0]} castShadow><boxGeometry args={[1.5, 0.12, 0.9]} /><meshStandardMaterial color="#87684d" /></mesh>
      {[-0.62, 0.62].map(v => [-0.32, 0.32].map(d => <mesh key={`${v}-${d}`} position={[v, 0.2, d]} castShadow><boxGeometry args={[0.09, 0.42, 0.09]} /><meshStandardMaterial color="#795b43" /></mesh>))}
    </group>{children}
  </group>;
}

function World({ state }) {
  const agent = state?.world?.agent || { x: -1.6, z: 0.4 }, objects = state?.world?.objects || [];
  return <Canvas shadows camera={{ position: [7, 7, 9], fov: 42 }} dpr={[1, 1.7]}>
    <color attach="background" args={['#d9d7ce']} /><ambientLight intensity={1.15} />
    <directionalLight position={[-4, 8, 4]} intensity={2.1} castShadow shadow-mapSize={[1024, 1024]} />
    <Suspense fallback={null}><Room><Baby x={agent.x} z={agent.z} action={state?.world?.last_action || 'wait'} />
      {objects.map(obj => <mesh key={obj.object_id} position={[obj.x, obj.radius, obj.z]} castShadow>
        {obj.shape_code < 0.5 ? <sphereGeometry args={[obj.radius, 32, 24]} /> : <dodecahedronGeometry args={[obj.radius, 0]} />}
        <meshStandardMaterial color={new THREE.Color(...obj.color)} roughness={0.5} emissive={obj.touched ? new THREE.Color(...obj.color) : '#000000'} emissiveIntensity={obj.touched ? 0.16 : 0} />
      </mesh>)}
    </Room><ContactShadows position={[0, 0.01, 0]} opacity={0.25} scale={12} blur={2} far={5} /></Suspense>
    <OrbitControls target={[0, 0.6, 0]} maxPolarAngle={Math.PI / 2.05} minDistance={5} maxDistance={17} />
  </Canvas>;
}
function Meter({ label, value }) {
  const pct = Math.max(0, Math.min(100, Math.round((value || 0) * 100)));
  return <div className="meter"><div className="meter-top"><span>{label}</span><b>{pct}%</b></div><div className="meter-track"><div className="meter-fill" style={{ width: `${pct}%` }} /></div></div>;
}

export default function App() {
  const [state, setState] = useState(null), [error, setError] = useState(''), [busy, setBusy] = useState(false);
  const refresh = async () => { try { setState(await api('/api/state')); setError(''); } catch { setError('Cannot reach the simulation backend. Start the Python API on port 8000.'); } };
  useEffect(() => { refresh(); const id = setInterval(refresh, 1100); return () => clearInterval(id); }, []);
  const command = async path => {
    setBusy(true);
    try {
      if (path === 'encourage') await api('/api/feedback', { method: 'POST', body: JSON.stringify({ reward: 0.5, reason: 'player_encouraged_action' }) });
      else if (path === 'discourage') await api('/api/feedback', { method: 'POST', body: JSON.stringify({ reward: -0.5, reason: 'player_discouraged_action' }) });
      else await api(path, { method: 'POST' });
      await refresh();
    } catch { setError('Action failed. Check that the backend is running.'); } finally { setBusy(false); }
  };
  const world = state?.world, agent = world?.agent;
  return <main className="app-shell">
    <header className="topbar"><div className="brand"><div className="brand-mark">A</div><div><strong>AI LIFE</strong><span>ARTIFICIAL LIFE EXPERIMENT · 001</span></div></div><div className="live-status"><i /> {state?.brain?.training ? 'SIMULATION RUNNING' : 'SIMULATION PAUSED'}</div></header>
    <section className="intro"><div><p className="eyebrow">THE BEGINNING</p><h1>A life, from zero.</h1><p className="subhead">One small mind. A whole world to discover. No external AI, no API keys.</p></div><div className="birth-tag"><span>SUBJECT</span><b>ALB-001</b><span>DAY 01 · HOME</span></div></section>
    {error && <div className="error-banner">{error}</div>}
    <section className="main-grid">
      <div className="world-panel"><div className="panel-heading"><div><span className="eyebrow">LIVE ENVIRONMENT</span><h2>The first home</h2></div><span className="tick-label">TICK {world?.ticks ?? '—'}</span></div><div className="scene"><World state={state} /></div><div className="scene-footer"><span><i className="dot dot-agent" /> ALB-001</span><span><i className="dot dot-object" /> UNKNOWN OBJECTS</span><span>3D HOME · EXPERIMENT 01</span></div></div>
      <aside className="side-panel">
        <div className="card agent-card"><span className="eyebrow">SUBJECT PROFILE</span><div className="subject-name">Little One <span>●</span></div><p className="muted">Stylized human infant · newborn stage</p><div className="stat-row"><div><span>EXPERIENCE</span><b>{state?.memory?.episodes ?? 0}</b></div><div><span>DISCOVERIES</span><b>{state?.memory?.discoveries ?? 0}</b></div></div>
          <Meter label="ENERGY" value={agent?.energy} /><Meter label="CURIOSITY" value={agent?.curiosity} /><Meter label="HUNGER" value={agent?.hunger} /><Meter label="MOOD TONE" value={((state?.world?.affect?.mood_valence ?? 0) + 1) / 2} /><Meter label="AROUSAL" value={state?.world?.affect?.arousal} /><Meter label="FRUSTRATION" value={state?.world?.affect?.frustration} /></div>
        <div className="card brain-card"><span className="eyebrow">ALB-1 · LEARNING CORE</span><div className="brain-status"><span className="brain-pulse" /> Neural learner active</div><div className="brain-metrics">
          <div><span>EXPLORATION</span><b>{Math.round((state?.brain?.epsilon ?? 1) * 100)}%</b></div><div><span>REPLAY SAMPLES</span><b>{state?.brain?.replay_size ?? 0}</b></div><div><span>LEARNING LOSS</span><b>{Number(state?.brain?.last_loss ?? 0).toFixed(3)}</b></div><div><span>STORED EXPERIENCES</span><b>{state?.memory?.stored_transitions ?? 0}</b></div></div>
          <p className="small-note">The network starts with random weights and adjusts them from trial outcomes. There is no pretrained language or world model.</p></div>
        <div className="card controls-card"><span className="eyebrow">SIMULATION CONTROL</span><div className="controls">
          <button disabled={busy || state?.brain?.training} onClick={() => command('/api/resume')}>Resume life</button>
          <button className="secondary" disabled={busy || !state?.brain?.training} onClick={() => command('/api/pause')}>Pause</button>
          <button className="secondary full" disabled={busy} onClick={() => command('/api/step')}>Advance one experience</button>
          <button className="teach-good" disabled={busy || !state?.world?.ticks} onClick={() => command('encourage')}>Encourage last action</button>
          <button className="teach-bad" disabled={busy || !state?.world?.ticks} onClick={() => command('discourage')}>Discourage last action</button>
        </div></div>
      </aside>
    </section>
    <section className="bottom-grid"><div className="card memory-card"><div className="panel-heading"><div><span className="eyebrow">RECENT EXPERIENCES</span><h2>What happened</h2></div><span className="muted">Working memory + durable episodes</span></div>
      {(state?.recent_memories || []).length ? <div className="memory-list">{state.recent_memories.slice(0, 6).map((m, i) => <div className="memory-item" key={`${m.tick}-${i}`}><span className="memory-tick">T{m.tick}</span><span>{m.action.replaceAll('_', ' ')}</span><b className={m.reward >= 0 ? 'positive' : 'negative'}>{m.reward > 0 ? '+' : ''}{m.reward.toFixed(2)}</b></div>)}</div> : <p className="empty-state">The first experiences will appear here as the agent explores.</p>}</div>
      <div className="card note-card"><span className="eyebrow">DESIGN PRINCIPLE</span><h2>Learning, not pretending.</h2><p>This prototype simulates curiosity, energy and reward. These are computational states, not proof that the agent feels emotions like a person.</p><p className="tiny">V0.1 · Custom neural network · Local persistence · No external AI services</p></div>
    </section><footer>AI LIFE <span>·</span> A SMALL EXPERIMENT IN ARTIFICIAL LIFE</footer>
  </main>;
}
