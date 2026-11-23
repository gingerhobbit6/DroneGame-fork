// Top right: starting waves, game speed, view toggles, engagement authority, and opening the other panels.

import { useEffect, useMemo } from 'react';
import { FUSION } from '../sim/config/index.js';
import { view } from '../render/view.js';
import { useArmed, useGame, useTick } from './hooks.js';
import { ResupplyButton } from './ResupplyButton.jsx';
import { SpeedControl } from './SpeedControl.jsx';
import { Movable } from './Movable.jsx';
import { ModelCatalogueLink } from './ModelLink.jsx';
import { strandedNote } from './wiring.js';
import { VIEWS } from './dock/Dock.jsx';
import { ICONS, Icon } from './icons.jsx';

export function ControlPanel({ onView, shownView, menuOpen }) {
  useTick();
  const game = useGame();
  const { sim, commands } = game;
  const { state } = sim;

  useEffect(() => { document.body.classList.toggle('track-hi', view.trackHi); });

  const end = useArmed(); // it ends the run
  // Before the first wave: what the first press of Start wave refused over, kept on screen until it is put right or overruled.
  const building = state.started && state.wave === 0 && !state.sandbox;
  const loose = building && state.warnedWire ? sim.unwired().length : 0;
  const deaf = building && state.warnedWire && !sim.net.fusion.uplinks.size;
  // those no link can reach, which Auto-wire cannot help: worked out when the unwired systems change, as each is a sight-line check
  const stuck = useMemo(() => (loose ? sim.stranded().length : 0), [sim, loose, sim.structures.length]);

  const toggle = (id, key, label, title) => (
    <label title={title}><input type="checkbox" id={id} checked={view[key]} onChange={(e) => game.setViewOption(key, e.target.checked)} /> {label}</label>
  );

  return (
    <>
    <Movable id="hud-top-right" title="Controls" className={`panel${menuOpen ? ' menu-open' : ''}`}>
      {/* the note is drawn under the button's own text (style.css), so the warning is on the thing that locks */}
      <button id="btn-wave" className="primary" disabled={state.waveActive || state.over || state.sandbox} onClick={() => commands.startWave()}
        data-note={building ? 'locks systems and wiring' : undefined} title={building ? 'Starting locks your systems and wiring for the whole run. Jam bands stay live, and Reset run starts again.' : undefined}>
        {state.sandbox ? 'Exit sandbox to start' : state.waveActive ? `Wave ${state.wave} in progress` : `Start wave ${state.wave + 1}`}
      </button>
      {(loose > 0 || deaf) && (
        <div id="wire-warning" role="alert">
          {loose ? `${loose} system${loose > 1 ? 's have' : ' has'} no network link and will be offline. ${strandedNote(stuck)}` : 'The fusion node has no network terminal, so it will hear nothing.'}
          {/* it starts only if every system then has a link: it used to start with those Auto-wire could not connect still offline */}
          {(deaf || stuck < loose) && <button id="btn-wire-start" className="primary" onClick={() => { commands.autoWire(); if (!sim.unwired().length) commands.startWave(); }}>{stuck ? 'Auto-wire the rest' : 'Auto-wire and start'}</button>}
          <button id="btn-start-anyway" onClick={() => commands.startWave()}>Start anyway</button>
        </div>
      )}
      <ResupplyButton />
      {state.wave > 0 && !state.over && (
        <button id="btn-end" title="Stand the deployment down now and see its report" onClick={end.confirm('end', () => commands.endDeployment())}>{end.armed ? 'Sure? Click again' : 'End deployment'}</button>
      )}
      <SpeedControl />
      <label><input type="checkbox" id="auto" checked={state.autoStart} onChange={(e) => commands.setAutoStart(e.target.checked)} /> Auto-start next wave</label>
      {toggle('rings', 'rings', 'Show ranges (R)')}
      {toggle('placing-toggle', 'placing', 'Where it can stand', 'While you place a system, the ground round the cursor in squares: green where it can stand, red where it cannot. Zoom in for finer squares. A roof a sensor can stand on shows green up on the roof.')}
      {toggle('truth', 'truth', 'Truth overlay (T)', "On: every drone is drawn where it really is, its name tag fainter while no sensor has it. Off: you only see what the fusion node believes.")}
      {toggle('labels-toggle', 'labels', 'Labels (L)', 'Name tags on every system and drone')}
      {toggle('symbols-toggle', 'symbols', 'Map symbols', 'NATO symbols on every track, and in place of the drone and system models when zoomed out')}
      {toggle('model-detail', 'modelDetail', 'Detailed models', 'Show detailed artwork for objects large enough to see on the map.')}
      <ModelCatalogueLink />
      {toggle('track-hi', 'trackHi', 'Highlight tracks', "Tracks are drawn faint grey so they don't crowd the view. Tick to colour them by classification.")}
      {toggle('trails', 'trails', 'Drone trails', 'A line behind every drone of where it has flown. With the truth overlay, where it really flew; without it, the path of its track.')}
      <label title="Who decides to engage. SAPIENT has no weapon-release message, so this is a C2 policy."> Engagement authority
        <select id="authority" value={FUSION.authority} onChange={(e) => commands.setAuthority(e.target.value)}>
          <option value="auto">Automatic</option><option value="costly">Ask for costly shots</option><option value="all">Ask for every engagement</option>
        </select>
      </label>
      <div className="view-buttons" role="group" aria-label="SAPIENT views">
        {VIEWS.filter((v) => !v.run).map((v) => (
          <button key={v.id} id={`btn-view-${v.id}`} className={`with-icon wide${shownView === v.id ? ' on' : ''}`} aria-pressed={shownView === v.id} title={v.hint} onClick={() => onView(v.id)}><Icon path={ICONS[v.icon]} size={16} />{v.label}</button>
        ))}
      </div>
    </Movable>
    </>
  );
}
