// The simple screen's other parts: the header with the one switch, the scoreboard, the controls and the map credit line.

import { Mark } from '../ui/account/parts.jsx';
import { PRODUCT, SITE } from '../sim/config/index.js';
import { money } from '../sim/economy.js';
import { terrainState } from '../sim/terrain.js';
import { Credits } from '../ui/MapControls.jsx';
import { useArmed, useGame, useTick } from '../ui/hooks.js';
import { useDemo } from './demo-context.js';

// "Show advanced" and "Back to simple": the one way into everything, and the one way out.
export function ModeChip() {
  const { advanced, setAdvanced } = useDemo();
  return <button id="btn-mode" className={advanced ? 'on' : ''} onClick={() => setAdvanced(!advanced)}>{advanced ? 'Back to simple' : 'Show advanced'}</button>;
}

export function SimpleBrand() {
  return <div id="simple-brand" aria-label={PRODUCT.name}><Mark size={36} /><span className="brand-name">{PRODUCT.name.toUpperCase()}</span></div>;
}

const sayWhat = (state) => {
  if (state.over) return state.ended ? 'You stood the defence down.' : 'The site has been overrun.';
  if (state.waveActive) return `Wave ${state.wave}: drones are coming in.`;
  if (state.wave === 0) return 'Your defence is ready. Add something if you like, then press Start.';
  return `Wave ${state.wave} is over. The next one starts by itself.`;
};

export function SimpleHud() {
  useTick();
  const { sim } = useGame();
  const { state } = sim, k = state.health / SITE.maxHealth;
  return (
    <div id="simple-hud" className="panel">
      <div className="label">SITE HEALTH <b id="health-num" className="budget-num">{Math.round(k * 100)}%</b></div>
      <div className="bar"><div id="health-fill" style={{ width: `${(k * 100).toFixed(0)}%`, background: k > 0.6 ? '#4caf50' : k > 0.3 ? '#ffb300' : '#e53935' }} /></div>
      <div className="stats">
        <span>Wave <b id="wave">{state.wave}</b></span>
        <span>Stopped <b id="kills">{state.kills}</b></span>
        <span>Got through <b id="leaks">{state.leaks}</b></span>
      </div>
      <div className="stats"><span>Money left <b id="budget">{money(state.budget)}</b></span></div>
      <p id="simple-say" className="hint">{sayWhat(state)}</p>
    </div>
  );
}

// 'Start' wires up anything unconnected first, so there is no network to think about.
export function startAttack(game) {
  const { commands, sim } = game;
  if (sim.unwired().length) commands.autoWire();
  commands.startWave();
  if (!sim.state.waveActive && !sim.state.over && !sim.state.sandbox) commands.startWave(); // the first press only warns about a system no link can reach
}

const SPEEDS = [[1, 'Normal'], [2, 'Fast'], [4, 'Faster']];

export function SimpleControls() {
  useTick();
  const game = useGame();
  const { state } = game.sim, { speed, lastSpeed } = game.clock;
  const restart = useArmed();
  const running = speed > 0;
  const label = state.wave === 0 ? 'Start the attack' : state.waveActive ? `Wave ${state.wave} under way` : `Start wave ${state.wave + 1}`;
  return (
    <div id="simple-controls" className="panel">
      <button id="btn-wave" className="primary" disabled={state.waveActive || state.over} onClick={() => startAttack(game)}>{label}</button>
      <div id="simple-speed" role="group" aria-label="Speed">
        <button id="simple-pause" aria-pressed={!running} onClick={() => game.setSpeed(running ? 0 : lastSpeed || 1)}>{running ? 'Pause' : 'Play'}</button>
        {SPEEDS.map(([s, name]) => <button key={s} className={speed === s ? 'on' : ''} aria-pressed={speed === s} onClick={() => game.setSpeed(s)}>{name}</button>)}
      </div>
      <button id="simple-fit" onClick={() => game.getView()?.fitLaydown()}>Zoom to my defence</button>
      <button id="simple-restart" className="quiet" onClick={restart.confirm('restart', () => { game.commands.reset('keep'); game.setSpeed(2); })}>{restart.armed ? 'Sure? Click again' : 'Start this map over'}</button>
    </div>
  );
}

// The data licences ask for the credit line on screen with the map, so the simple screen keeps it.
export function DemoCredits() {
  useTick();
  const game = useGame();
  const geo = terrainState.data?.geo, source = game.mapSource(game.sim.state.terrainSeed);
  return geo && source ? <Credits geo={geo} source={source} here="" /> : null;
}
