// The Configure side of the Unit panel: rename a system, change its fields within their limits, and sell it.

import { useState } from 'react';
import { BUILD, SPECTRUM, STRUCTURES, slotFor } from '../sim/config/index.js';
import { money } from '../sim/economy.js';
import { fieldsFor, settingValue, stepOf } from '../sim/unit-config.js';
import { useArmed } from './hooks.js';
import { NumberInput } from './NumberInput.jsx';
import { CarrierLoadoutEditor } from './CarrierLoadoutEditor.jsx';

// One setting. onChange makes the change and returns the value that resulted, which may differ if it was clamped or refused.
export function UnitField({ field, id, value, changed, onChange, locked, prefix = 'unit' }) {
  const [attempt, setAttempt] = useState(0); // redraws the input when the result differs from what was typed
  const change = (v) => { if (onChange(v) !== v) setAttempt((a) => a + 1); };
  const price = field.price && changed ? Math.round(field.price(value, STRUCTURES[id])) : 0;
  const limits = field.limits[id];
  const displayedLimits = field.displayLimits ?? limits;
  const inputId = `${prefix}-${field.key}`;
  if (field.bands) { // a list of bands, ticked
    return (
      <fieldset className="up-bands" id={inputId}>
        <legend>{field.label}</legend>
        {field.options(id).map((b) => (
          <label key={b}><input type="checkbox" checked={value.includes(b)} disabled={locked} onChange={(e) => change(e.target.checked ? [...value, b] : value.filter((x) => x !== b))} /> {SPECTRUM.bands[b].label}</label>
        ))}
        <span className="muted">{field.help}{price !== 0 && <b> {price > 0 ? '+' : '-'}{money(Math.abs(price))}</b>}</span>
      </fieldset>
    );
  }
  return (
    <div className="up-field">
      <label htmlFor={inputId}>{field.label}{field.unit ? ` (${field.unit})` : ''}</label>
      {field.choices
        ? (
          <select id={inputId} value={value} disabled={locked} onChange={(e) => change(e.target.value)}>
            {Object.entries(field.choices).map(([k, label]) => <option key={k} value={k}>{label}</option>)}
          </select>
        )
        : field.arcs
          ? (
            <input
              key={`${attempt}-${field.show(value)}`} id={inputId} type="text" maxLength={40} defaultValue={field.show(value)} placeholder="None" disabled={locked}
              onBlur={(e) => { if (e.target.value !== field.show(value)) change(e.target.value); }} onKeyDown={(e) => { if (e.key === 'Enter') e.currentTarget.blur(); }}
            />
          )
          : <NumberInput key={attempt} id={inputId} value={value} step={stepOf(field, id)} min={limits[0]} max={limits[1]} disabled={locked} onCommit={change} />}
      <button className="up-reset" aria-label={`Reset ${field.label}`} title="Back to this size's standard value" disabled={locked || !changed} onClick={() => change(null)}>↺</button>
      <span className="muted">
        {field.help}{field.choices || field.arcs ? '' : ` ${displayedLimits[0]} to ${displayedLimits[1]} ${field.unit}.`}{field.note ? ` ${field.note(id)}` : ''}
        {price !== 0 && <b> {price > 0 ? '+' : '-'}{money(Math.abs(price))}</b>}
      </span>
    </div>
  );
}

function Names({ s, game, locked }) {
  const [name, setName] = useState(s.custom?.name ?? '');
  const [callsign, setCallsign] = useState(s.custom?.callsign ?? '');
  const save = () => {
    if (name === (s.custom?.name ?? '') && callsign === (s.custom?.callsign ?? '')) return;
    const problem = game.commands.renameUnit(s, name, callsign);
    if (problem) { game.toast(problem); setCallsign(s.custom?.callsign ?? ''); setName(s.custom?.name ?? ''); }
  };
  const onKey = (e) => { if (e.key === 'Enter') e.currentTarget.blur(); };
  return (
    <>
      <div className="up-field">
        <label htmlFor="unit-name">Name</label>
        <input id="unit-name" type="text" maxLength={40} value={name} placeholder={s.autoName} disabled={locked} onChange={(e) => setName(e.target.value)} onBlur={save} onKeyDown={onKey} />
      </div>
      <div className="up-field">
        <label htmlFor="unit-callsign">Callsign</label>
        <input id="unit-callsign" type="text" maxLength={12} value={callsign} placeholder={s.autoShort} disabled={locked} onChange={(e) => setCallsign(e.target.value)} onBlur={save} onKeyDown={onKey} />
      </div>
    </>
  );
}

export function UnitEditor({ s, game }) {
  const { sim, commands } = game;
  const locked = sim.designLocked();
  const sell = useArmed();
  const def = s.def, refund = Math.round(def.cost * BUILD.sellRefund);
  const slot = slotFor(def.vehicle, def.mountSlot);
  const mountedField = field => {
    if (!slot || !['mount', 'panels'].includes(field.key)) return field;
    const limits = field.key === 'mount' ? [slot.position[1] + .1, slot.maxHeight] : [1, slot.maxPanels];
    return { ...field, step: field.key === 'mount' ? 'any' : field.step, limits: { ...field.limits, [def.id]: limits },
      // Printed endpoints must themselves be accepted by the exact physical bounds.
      displayLimits: [Math.ceil(limits[0] * 100) / 100, Math.floor(limits[1] * 100) / 100],
      help: `${slot.label}: the equipment keeps its physical size.` };
  };
  return (
    <div id="unit-editor">
      <div className="up-summary">
        <b>{(def.range / 1000).toFixed(1)} km</b> range · <b>{money(def.cost)}</b> this unit
        {def.cost !== STRUCTURES[def.id].cost && <span className="muted"> (standard {money(STRUCTURES[def.id].cost)})</span>}
      </div>
      {locked && <p className="muted">Locked once the first wave starts, so runs stay comparable.{s.jamBands ? ' Jamming bands can still change.' : ''}</p>}
      <CarrierLoadoutEditor s={s} game={game} locked={locked} />
      <Names s={s} game={game} locked={locked} />
      {fieldsFor(def.id).map((f) => (
        <UnitField
          key={f.key}
          field={mountedField(f)} id={def.id} value={settingValue(def, f)} changed={def.settings[f.key] != null} locked={locked}
          onChange={(v) => {
            const problem = commands.configureUnit(s, f.key, v);
            if (problem) game.toast(problem);
            return settingValue(s.def, f);
          }}
        />
      ))}
      {s.jamBands && (
        <fieldset className="up-bands" id="unit-jamming">
          <legend>Jamming bands</legend>
          {def.fitted.map((id) => (
            <label key={id}><input type="checkbox" checked={s.jamBands.has(id)} onChange={(e) => commands.toggleJamBand(s, id, e.target.checked)} /> {SPECTRUM.bands[id].label}</label>
          ))}
          {def.trigger === 'manual' && <label><input id="unit-jam-on" type="checkbox" checked={!!s.jamOn} onChange={(e) => commands.setJamming(s, e.target.checked)} /> <b>Jamming on</b></label>}
        </fieldset>
      )}
      {!locked && !s.escort && !def.rider && <button id="unit-move" title="Pick it up and click the map where it should go. A vehicle moves with everything on it." onClick={() => game.startMove(s)}>Move</button>}
      {!locked && (!s.escort || def.carrierId) && <button id="unit-sell" onClick={sell.confirm('sell', () => {
        const problem = commands.sellUnit(s.nodeId);
        if (problem) game.toast(problem);
      })}>{sell.armed ? 'Sure? Click again' : def.carrierId ? 'Remove this equipment' : sim.state.packed ? 'Remove from the map' : `Remove, ${money(refund)} back`}</button>}
    </div>
  );
}
