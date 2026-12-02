import { useState } from 'react';
import { createPortal } from 'react-dom';
import { TRAFFIC_TYPES, MILITARY_AIRCRAFT } from '../sim/config/crewed.js';
import { cleanTraffic, TRAFFIC_PROFILES, TRAFFIC_INTENSITIES } from '../sim/config/traffic.js';
import { trafficEstimate } from '../sim/traffic-routes.js';
import { useGame, useTick } from './hooks.js';
import { useAccount } from './account/pack.js';
import { Movable } from './Movable.jsx';
import { AirTrafficRoutes } from './AirTrafficRoutes.jsx';
import './air-traffic.css';

export function AirTrafficPicker({ compact = false, id = 'airspace' }) {
  useTick();
  const game = useGame(), { sim, commands } = game;
  const covered = !!useAccount()?.covered;
  const [open, setOpen] = useState(false), [preview, setPreview] = useState('dauphin');
  const config = cleanTraffic(sim.state.traffic), locked = sim.designLocked();
  const set = fields => { const problem = commands.setTraffic({ ...config, ...fields }); if (problem) game.toast(problem); };
  const chooseProfile = value => set({ profile: value, routes: value === 'custom' ? config.routes : [] });
  const estimate = trafficEstimate(config);
  const selection = <label htmlFor={`${id}-profile`}>Airspace<select id={`${id}-profile`} value={config.profile} disabled={locked} onChange={e => chooseProfile(e.target.value)}>
    {Object.entries(TRAFFIC_PROFILES).map(([key, p]) => <option key={key} value={key}>{p.label}</option>)}
  </select></label>;
  if (compact) return <>{selection}<p className="muted">{TRAFFIC_PROFILES[config.profile].description} More airspace settings are available after deployment.</p></>;
  const replay = game.getReplay?.(), snapshot = replay?.active?.() ? sim.rec.frames[replay.frameIndex()] : null;
  const losses = snapshot ?? sim.state;
  return <>
    <button id="btn-airspace" aria-expanded={open && !covered} onClick={() => setOpen(v => !v)}>Airspace: {TRAFFIC_PROFILES[config.profile].label}</button>
    {open && !covered && createPortal(<Movable id="air-traffic-panel" title="Airspace" role="region" aria-label="Air traffic settings">
      <div className="up-head"><b>Air traffic</b><button aria-label="Close air traffic settings" onClick={() => setOpen(false)}>×</button></div>
      {selection}
      <p className="note">{TRAFFIC_PROFILES[config.profile].description}</p>
      {locked && <p className="warn">Locked for this run. Reset to change the airspace.</p>}
      <label>Intensity<select id="airspace-intensity" value={config.intensity} disabled={locked || !['civilian', 'grey-zone'].includes(config.profile)} onChange={e => set({ intensity: e.target.value })}>
        {Object.entries(TRAFFIC_INTENSITIES).map(([key, label]) => <option key={key} value={key}>{label}</option>)}
      </select></label>
      <label><input id="airspace-birds" type="checkbox" checked={config.birds} disabled={locked} onChange={e => set({ birds: e.target.checked })} /> Birds, independently of aircraft</label>
      {config.profile === 'wartime' && <label><input id="airspace-exceptions" type="checkbox" checked={config.exceptions} disabled={locked} onChange={e => set({ exceptions: e.target.checked })} /> Authorised emergency corridor</label>}
      <p id="airspace-estimate" className="note">Expected in 30 simulated minutes: {estimate.civilian.toFixed(1)} civilian/emergency flights, {estimate.military.toFixed(1)} military flights, {estimate.birds.toFixed(1)} birds. Rates are scenario assumptions; caps can reduce arrivals.</p>
      <details><summary>Friendly military transits</summary>
        {MILITARY_AIRCRAFT.map(type => <label key={type}><input type="checkbox" data-traffic-military={type} checked={config.military.includes(type)} disabled={locked}
          onChange={e => set({ military: e.target.checked ? [...config.military, type] : config.military.filter(id => id !== type) })} /> {TRAFFIC_TYPES[type].label}</label>)}
        <p className="note">One scheduled flight per hour for each selected type. Appearance does not give sensors automatic identification.</p>
      </details>
      {config.profile === 'custom' && <AirTrafficRoutes routes={config.routes} disabled={locked} update={routes => set({ routes })} />}
      <details><summary>Inspect an aircraft in the game</summary>
        <label>Preview aircraft<select id="airspace-preview-type" value={preview} disabled={locked} onChange={e => setPreview(e.target.value)}>
          {Object.entries(TRAFFIC_TYPES).map(([id, d]) => <option key={id} value={id}>{d.label}</option>)}
        </select></label>
        <button id="airspace-preview" disabled={locked || !sim.state.started} onClick={() => { const problem = commands.previewTraffic(preview); if (problem) game.toast(problem); }}>Add transit flight</button>
        <p className="note">A real, sensor-detectable preview before the first wave. Airliners stay at cruise altitude. It does not change the scheduled rate.</p>
        <p className="note">{TRAFFIC_TYPES[preview].speedRef.basis}</p>
      </details>
      <p id="airspace-losses" className="note">Aircraft losses: {losses.neutralsDown ?? 0} civilian, {losses.friendlyDown ?? 0} friendly. Birds brought down: {losses.birdsDown ?? 0}. No hostile kills credited.</p>
    </Movable>, document.body)}
  </>;
}
