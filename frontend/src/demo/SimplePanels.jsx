// The simple screen's other parts: the header with the one switch, the scoreboard, the controls and the map credit line.

import { Mark } from '../ui/account/parts.jsx';
import { PRODUCT } from '../sim/config/index.js';
import { money } from '../sim/economy.js';
import { terrainState } from '../sim/terrain.js';
import { Credits } from '../ui/MapControls.jsx';
import { useArmed, useGame, useTick } from '../ui/hooks.js';
import { DRONES } from '../sim/config/index.js';
import { view } from '../render/view.js';
import { demoSettings, useDemo } from './demo-context.js';
import { TYPE_TAGS, isStrike, launchPlan, representativePlan, tagColour, typeTag } from './representative-attack.js';

// "Show advanced" and "Back to simple": the one way into everything, and the one way out.
export function ModeChip() {
  const { advanced, setAdvanced } = useDemo();
  return <button id="btn-mode" className={advanced ? 'on' : ''} onClick={() => setAdvanced(!advanced)}>{advanced ? 'Back to simple' : 'Show advanced'}</button>;
}

export function SimpleBrand() {
  return <div id="simple-brand" aria-label={PRODUCT.name}><Mark size={36} /><span className="brand-name">{PRODUCT.name.toUpperCase()}</span></div>;
}

// kg of enemy warhead that has gone off inside the protected site: the demo's score, where less is better. The colours are a
// rough guide (two first-person-view drones' worth is 4 kg; one long-range strike drone's is 30 to 90 kg), not a damage model.
export const kgText = (kg) => (kg < 10 ? kg.toFixed(1).replace(/\.0$/, '') : Math.round(kg).toLocaleString('en-GB'));
export const kgColour = (kg) => (kg === 0 ? '#4caf50' : kg < 10 ? '#ffb300' : '#e53935');

const sayWhat = (state) => {
  if (state.over) return state.ended ? 'You stood the defence down.' : 'The site has been overrun.';
  if (state.waveActive) return `Attack ${state.wave}: drones are coming in.`;
  if (state.wave === 0) return 'Build your defence from the cards on the right, anywhere on the map, then launch some drones.';
  return `Attack ${state.wave} is over. Launch more when you are ready.`;
};

export function SimpleHud() {
  useTick();
  const { sim } = useGame();
  const { state } = sim, kg = state.siteKg ?? 0, people = sim.people.reduce((sum, g) => sum + g.count, 0);
  return (
    <div id="simple-hud" className="panel">
      <div className="label">WARHEAD EXPLODED ON SITE</div>
      <div id="site-kg" className="site-kg" style={{ color: kgColour(kg) }}><b>{kgText(kg)}</b> kg</div>
      <div className="label casualty-label">CASUALTIES</div>
      <div id="simple-casualties" className="site-kg" style={{ color: state.casualties ? '#e53935' : '#4caf50' }} title="Simulated, from assumed blast figures. Not real casualty data.">
        <b id="casualties">{state.casualties}</b> <span className="casualty-split">{state.killed} killed, {state.injured} injured{people ? ` of ${people}` : ''}</span>
      </div>
      <div className="stats">
        <span>Attacks <b id="wave">{state.wave}</b></span>
        <span>Stopped <b id="kills">{state.kills}</b></span>
        <span>Got through <b id="leaks">{state.leaks}</b></span>
      </div>
      <div className="stats"><span>Money left <b id="budget">{money(state.budget)}</b></span></div>
      <p id="simple-say" className="hint">{sayWhat(state)}</p>
    </div>
  );
}

// Every networked system in the demo talks to the fusion node over Starlink, and so does the fusion node itself (no cellular), so
// there is no network to think about. Run when a system is placed and before each attack; a system already on Starlink is left alone.
const onNetwork = (s) => (s.def.role === 'sensor' || s.def.role === 'effector') && s.def.id !== 'perimeter' && s.def.networked !== false;
export function wireStarlink(game) {
  const { commands, sim } = game;
  if (sim.designLocked() || !sim.net) return;
  for (const s of sim.net.nodes.values()) if (onNetwork(s) && s.uplink !== 'starlink') commands.wireNode(s, 'starlink');
  if (!sim.net.fusion.uplinks.has('starlink')) commands.wireFusion('starlink', true);
  if (sim.net.fusion.uplinks.has('cellular')) commands.wireFusion('cellular', false);
}

// Starting an attack puts everything on Starlink first. opts.empty: the attack sends only the drones launched into it
// (launchDrones), not a wave of its own.
export function startAttack(game, opts) {
  const { commands, sim } = game;
  wireStarlink(game);
  commands.startWave(opts);
  if (!sim.state.waveActive && !sim.state.over && !sim.state.sandbox) commands.startWave(opts); // the first press only warns about a system no link can reach
}

// Launch drones ([{ type, t, bearing }], representative-attack.js): into the attack under way, or as a new attack of only these.
// Returns why not, or null.
export function launchDrones(game, plan) {
  const { sim, commands } = game, { state } = sim;
  if (state.over) return 'The run is over: start this map over first';
  if (!plan.length) return 'Choose at least one drone in the dev options';
  if (!state.waveActive) startAttack(game, { empty: true });
  if (!state.waveActive) return 'The attack could not start: see the message on screen';
  return commands.devLaunch(plan);
}

export const LAUNCH_COUNTS = [1, 2, 5, 10];
const SPEEDS = [[1, 'Normal'], [2, 'Fast'], [4, 'Faster']];

export function SimpleControls() {
  useTick();
  const game = useGame();
  const { state } = game.sim, { speed, lastSpeed } = game.clock;
  const restart = useArmed(), standDown = useArmed(), changeMap = useArmed();
  const running = speed > 0;
  const drones = demoSettings(game.storage).drones;
  const launch = (plan) => { const problem = launchDrones(game, plan); if (problem) game.toast(problem); };
  return (
    <div id="simple-controls" className="panel">
      <div id="simple-launch">
        <div className="label">{state.waveActive ? `ATTACK ${state.wave} UNDER WAY: ADD MORE` : 'LAUNCH DRONES'}</div>
        {!drones.length && <p className="muted">No drones chosen: tick some in the dev options.</p>}
        {drones.length > 0 && (
          <p id="launch-key" className="launch-key">
            {[...new Set(drones.map(typeTag))].map((tag) => <span key={tag} title={TYPE_TAGS[tag]}><b>{tag}</b> {TYPE_TAGS[tag].split(':')[0].toLowerCase()}</span>)}
          </p>
        )}
        {drones.map((type) => (
          <div key={type} className="launch-row" data-type={type}>
            <span className="launch-name" title={`${DRONES[type].name}. ${TYPE_TAGS[typeTag(type)]}`}>
              <b className="drone-tag" style={{ color: tagColour(type) }}>{typeTag(type)}</b>
              {DRONES[type].label ?? DRONES[type].name}
            </span>
            {LAUNCH_COUNTS.map((n) => (
              <button key={n} disabled={state.over} aria-label={`Launch ${n} ${DRONES[type].label ?? DRONES[type].name}`} onClick={() => launch(launchPlan([type], n, Math.random, true))}>{n}</button>
            ))}
          </div>
        ))}
        <button id="btn-combined" className="primary" disabled={state.over || !drones.some(isStrike)} onClick={() => launch(representativePlan(drones))}>Launch a combined attack</button>
      </div>
      <div id="simple-speed" role="group" aria-label="Speed">
        <button id="simple-pause" aria-pressed={!running} onClick={() => game.setSpeed(running ? 0 : lastSpeed || 1)}>{running ? 'Pause' : 'Play'}</button>
        {SPEEDS.map(([s, name]) => <button key={s} className={speed === s ? 'on' : ''} aria-pressed={speed === s} onClick={() => game.setSpeed(s)}>{name}</button>)}
      </div>
      <div className="simple-pair">
        <button id="simple-fit" onClick={() => game.getView()?.fitLaydown()}>Zoom to my defence</button>
        <button id="simple-plan" className={view.planView ? 'on' : ''} aria-pressed={view.planView} title="Look straight down at the map" onClick={() => game.setViewOption('planView', !view.planView)}>{view.planView ? '3D view' : 'Top-down view'}</button>
      </div>
      {state.wave > 0 && !state.over && <button id="simple-stand-down" onClick={standDown.confirm('standDown', () => game.commands.endDeployment())}>{standDown.armed ? 'Sure? Click again' : 'Stand down and see how it went'}</button>}
      <div className="simple-pair">
        <button id="simple-restart" className="quiet" onClick={restart.confirm('restart', () => { game.commands.reset('keep'); game.setSpeed(2); })}>{restart.armed ? 'Sure? Click again' : 'Start this map over'}</button>
        <button id="simple-change-map" className="quiet" title="Back to the list of maps" onClick={changeMap.confirm('map', () => game.leaveWorld())}>{changeMap.armed ? 'Sure? Click again' : 'Change map'}</button>
      </div>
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
