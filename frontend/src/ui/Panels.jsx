// The smaller panels: the tuning fields, legend, toasts and the operator's approval cards.

import { useEffect, useRef, useState } from 'react';
import { ADAPT, DRONES, WORLD } from '../sim/config/index.js';
import { hex, useGame, useTick } from './hooks.js';
import { NumberInput } from './NumberInput.jsx';
import { Movable } from './Movable.jsx';

// The game's own settings, in The Lab view of the SAPIENT panel.
export function TuningFields() {
  const { commands } = useGame();
  const adaptField = (label, key, step) => (
    <label>{label}<NumberInput value={ADAPT[key]} step={step} onCommit={(v) => commands.setAdapt(key, v)} /></label>
  );
  return (
    <div id="tuning" className="tuning">
      <div className="label">GAME</div>
      {/* 20 at most: a slip such as 1000 had the frame loop run its cap of steps on every frame, and the page crawled */}
      <label>Time scale (x)<NumberInput value={WORLD.timeScale} step={0.5} min={0.5} max={20} onCommit={(v) => { WORLD.timeScale = v; }} /></label>
      <div className="muted" style={{ margin: '6px 0' }}>Ranges, prices and drone figures are below, under Sources.</div>
      <div className="label">ENEMY LEARNING (per wave)</div>
      {adaptField('Evade gain', 'evadePerWave', 0.01)}
      {adaptField('Jam resist gain', 'jamResistPerWave', 0.01)}
    </div>
  );
}

const LEGEND = [
  [hex(DRONES.spotter.color), 'Fixed-wing spotter drone: high, orbits, hard to jam, boosts strikes'],
  [hex(DRONES.fo.color), 'Fibre-optic strike drone: slower, flown down a fibre line, so no radio and no jamming'],
  [hex(DRONES.fpv.color), 'First-person-view strike drone: a pilot flies it by live video over radio. Fast, agile, can be jammed'],
  [hex(DRONES.fw.color), 'Fixed-wing strike drone: fast, high, flies itself with no radio link, partly jammable'],
  ['#5f7596', 'Real drones (sandbox) take the colour of their type'],
  ['#8a94a3', 'Grey: real drone no sensor has (map symbols and the small maps)'],
  ['#ff8080', 'Air track symbol: a fused track (yellow clover frame = unclassified, red peaked frame = named by a camera, with a rotor over a multirotor; dashed = tentative, dimmer = coasting). Shown with Map symbols ticked or the truth overlay off; faint unless Highlight tracks is ticked'],
];
export function Legend({ onClose }) {
  return (
    <Movable id="hud-bottom-left" title="Legend">
      {onClose && <button id="legend-close" aria-label="Close the legend" onClick={onClose}>×</button>}
      <div className="label">THREATS</div>
      {LEGEND.map(([c, text]) => <div key={c}><i style={{ background: c }} />{text}</div>)}
      <div className="hint">Click a system or drone for details · drag to move · right-drag or Shift-drag to turn · scroll or pinch to zoom</div>
    </Movable>
  );
}

// How long a message stays, in ms. With the Area to defend panel open, a refused route or column says why at length, and the player is
// reading the panel too, so it stays longer.
const TOAST_MS = 2600, TOAST_PANEL_MS = 8000;

export function Toast() {
  const game = useGame();
  const [{ text, show }, setToast] = useState({ text: '', show: false });
  const timer = useRef(0);
  useEffect(() => game.onToast((msg) => {
    setToast({ text: msg, show: true });
    clearTimeout(timer.current);
    timer.current = setTimeout(() => setToast((t) => ({ ...t, show: false })), document.getElementById('zone-panel') ? TOAST_PANEL_MS : TOAST_MS);
  }), [game]);
  return <div id="toast" role="status" aria-live="polite" className={show ? 'show' : ''}>{text}</div>;
}

export function Approvals() {
  useTick();
  const { sim, commands } = useGame();
  const list = sim.net.pendingRequests;
  return (
    <Movable id="approval" title="Authorise engagement" className={`panel${list.length ? '' : ' hidden'}`}>
      {list.map((r) => (
        <div className="req" key={r.id}>
          <div className="req-h">AUTHORISE ENGAGEMENT?</div>
          <div>{r.text}</div>
          <div className="req-b">
            <button className="primary" onClick={() => commands.decide(r.id, true)}>Approve</button>
            <button onClick={() => commands.decide(r.id, false)}>Deny</button>
          </div>
        </div>
      ))}
    </Movable>
  );
}
