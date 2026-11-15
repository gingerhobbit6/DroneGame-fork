// Building a deployment pack: a unit's name, size and callsign, and the real systems, vehicles and people assigned to it.

import { useState } from 'react';
import { ECHELONS, PEOPLE, PEOPLE_LIMITS, STRUCTURES, TOOLBAR, UNIT_LIMITS, PATROL_VEHICLES } from '../../sim/config/index.js';
import { money } from '../../sim/economy.js';
import { km as kmOf } from '../hooks.js';
import { NumberInput } from '../NumberInput.jsx';
import { UnitField } from '../UnitEditor.jsx';
import { fieldsFor, setSetting, settingValue, unitCost, unitDef } from '../../sim/unit-config.js';
import { TextField, useRequest } from './parts.jsx';
import { bump, describeTotals, packTotals, withSettings } from './pack.js';
import { CARRIERS, NO_FILTER, PRICE_BANDS, SIZES, TYPES, chosen, isFiltered, matches, toggle } from './pack-filter.js';

const CALLSIGN = /^[A-Za-z0-9][A-Za-z0-9 -]{0,11}$/; // Callsign in backend/app/schemas.py
const km = (m) => kmOf(m, true);

function Stepper({ label, count, onChange }) {
  return (
    <span className="acct-step">
      <button type="button" aria-label={`One fewer ${label}`} disabled={!count} onClick={() => onChange(-1)}>−</button>
      <output aria-label={`${label}: how many`}>{count}</output>
      <button type="button" aria-label={`One more ${label}`} disabled={count >= UNIT_LIMITS.count} onClick={() => onChange(1)}>+</button>
    </span>
  );
}

function Line({ title, detail, price, count, onChange }) {
  return (
    <div className={`acct-line${count ? ' on' : ''}`}>
      <div><b>{title}</b><span>{detail}</span></div>
      {price ? <span className="acct-price">{price}</span> : <span />}
      <Stepper label={title} count={count} onChange={onChange} />
    </div>
  );
}

// The settings every one of a line's systems is placed with: the same fields as a placed system's own panel.
function LineSettings({ id, settings = {}, onChange }) {
  const fields = fieldsFor(id), changed = Object.keys(settings).length;
  if (!fields.length) return null;
  const def = unitDef(id, settings);
  return (
    <details className="acct-settings">
      <summary>Settings for each {STRUCTURES[id].product}{changed ? `: ${changed} changed` : ''}</summary>
      {fields.map((f) => (
        <UnitField key={f.key} field={f} id={id} prefix={`pack-${id}`} value={settingValue(def, f)} changed={settings[f.key] != null}
          onChange={(v) => { const next = { ...settings }; setSetting(next, f, id, v); onChange(next); return settingValue(unitDef(id, next), f); }} />
      ))}
    </details>
  );
}

const ALL_SYSTEMS = TOOLBAR.flatMap((g) => g.classes);

function Chips({ label, options, isOn, onToggle }) {
  return (
    <div className="acct-filter" role="group" aria-label={label}>
      <span>{label}</span>
      <div>
        {options.map((o) => (
          <button type="button" key={o.id} className={`acct-chip${isOn(o.id) ? ' on' : ''}`} aria-pressed={isOn(o.id)} title={o.desc} onClick={() => onToggle(o.id)}>{o.name}</button>
        ))}
      </div>
    </div>
  );
}

// Narrow the catalogue by a system's type, the patrol that can carry it, its size and its price. On a phone the choices fold away
// behind a button (account.css), so the list is not pushed a screen down; the count and Clear stay in sight.
function Filters({ filter, onChange, shown }) {
  const [open, setOpen] = useState(false);
  const set = (key) => (value) => onChange(toggle(filter, key, value));
  const on = chosen(filter);
  return (
    <div className={`acct-filters${open ? ' open' : ''}`}>
      <button type="button" className="acct-filter-fold" aria-expanded={open} aria-controls="acct-filter-rows" onClick={() => setOpen(!open)}>
        Filters{on ? ` · ${on} on` : ''}<i aria-hidden="true">{open ? '▴' : '▾'}</i>
      </button>
      <div className="acct-filter-rows" id="acct-filter-rows">
        <Chips label="Type" options={TYPES} isOn={(id) => filter.types.includes(id)} onToggle={set('types')} />
        <Chips label="Carried by" options={CARRIERS} isOn={(id) => filter.carrier === id} onToggle={set('carrier')} />
        <Chips label="System size" options={SIZES} isOn={(id) => filter.sizes.includes(id)} onToggle={set('sizes')} />
        <Chips label="Price" options={PRICE_BANDS} isOn={(id) => filter.bands.includes(id)} onToggle={set('bands')} />
      </div>
      <p className="acct-filter-foot">
        <output aria-live="polite">{shown === ALL_SYSTEMS.length ? `All ${shown} systems` : `${shown} of ${ALL_SYSTEMS.length} systems match`}</output>
        <button type="button" className="acct-link" disabled={!isFiltered(filter)} onClick={() => onChange(NO_FILTER)}>Clear filters</button>
      </p>
    </div>
  );
}

function People({ groups, onChange }) {
  const set = (i, change) => onChange(groups.map((g, j) => (j === i ? { ...g, ...change } : g)));
  return (
    <fieldset>
      <legend>People: each line is one group, placed together</legend>
      {groups.map((g, i) => (
        <div className="acct-people" key={i}>
          <NumberInput aria-label="People in the group" min={1} max={PEOPLE_LIMITS.perGroup} step={1} value={g.count}
            onCommit={(v) => set(i, { count: Math.min(Math.round(v), PEOPLE_LIMITS.perGroup) })} />
          <select aria-label="Protection" value={g.protection} onChange={(e) => set(i, { protection: e.target.value })}>
            {Object.entries(PEOPLE).map(([id, p]) => <option key={id} value={id}>{p.name}</option>)}
          </select>
          <button type="button" className="acct-ghost danger" aria-label="Remove this group" onClick={() => onChange(groups.filter((_, j) => j !== i))}>×</button>
        </div>
      ))}
      <button type="button" className="acct-ghost" disabled={groups.length >= UNIT_LIMITS.peopleGroups} onClick={() => onChange([...groups, { count: 8, protection: 'open' }])}>Add a group of people</button>
    </fieldset>
  );
}

export function PackEditor({ api, pack, onSaved, onCancel }) {
  const [draft, setDraft] = useState(() => structuredClone(pack));
  const [filter, setFilter] = useState(NO_FILTER);
  const { busy, error, setError, run } = useRequest();
  const assets = draft.assets, totals = packTotals(assets);
  const count = (lines, id) => lines.find((l) => l.id === id)?.count ?? 0;
  const shown = (id) => matches(id, filter, unitCost(id, assets.systems.find((l) => l.id === id)?.settings)); // at the price it shows
  const groups = TOOLBAR.map((g) => ({ ...g, classes: g.classes.filter(shown) })).filter((g) => g.classes.length);
  const matching = groups.reduce((n, g) => n + g.classes.length, 0);
  const setAssets = (change) => setDraft((d) => ({ ...d, assets: { ...d.assets, ...change } }));
  const save = (e) => {
    e.preventDefault();
    const callsign = draft.callsign?.trim() || null;
    if (callsign && !CALLSIGN.test(callsign)) { setError('A callsign is up to 12 letters, digits, spaces or dashes.'); return; }
    if (assets.systems.length > UNIT_LIMITS.lines) { setError(`A pack holds at most ${UNIT_LIMITS.lines} different systems.`); return; }
    const body = { name: draft.name.trim(), echelon: draft.echelon, callsign, assets };
    run(async () => onSaved(await (draft.id ? api.units.replace(draft.id, body) : api.units.create(body))));
  };
  return (
    <form className="acct-box" onSubmit={save} aria-label="Deployment pack">
      <h3>{draft.id ? 'Edit deployment pack' : 'New deployment pack'}<button type="button" className="acct-ghost" onClick={onCancel}>Cancel</button></h3>
      <div className="acct-three">
        <TextField label="Pack name" value={draft.name} onChange={(name) => setDraft({ ...draft, name })} required maxLength={100} autoFocus />
        <label className="acct-field">Size
          <select value={draft.echelon} onChange={(e) => setDraft({ ...draft, echelon: e.target.value })}>
            {Object.entries(ECHELONS).map(([id, e]) => <option key={id} value={id}>{e.name}</option>)}
          </select>
        </label>
        <TextField label="Callsign" hint="Optional" value={draft.callsign ?? ''} onChange={(callsign) => setDraft({ ...draft, callsign })} maxLength={12} />
      </div>
      <div className="acct-editor">
        <div>
          <fieldset>
            <legend>Sensors and effectors: real systems, from the game&apos;s catalogue</legend>
            <Filters filter={filter} onChange={setFilter} shown={matching} />
            {!matching && <p className="acct-empty">No system matches these filters.</p>}
            {groups.map((group) => (
              <div key={group.kind}>
                <p className="acct-kind">{group.name}</p>
                <div className="acct-lines">
                  {group.classes.map((id) => {
                    const def = STRUCTURES[id], line = assets.systems.find((l) => l.id === id);
                    return (
                      <div key={id}>
                        <Line title={def.product} detail={`${def.role === 'sensor' ? 'Sensor' : 'Effector'} · ${km(unitDef(id, line?.settings).range)}${def.shotCost ? ` · ${money(def.shotCost)} a shot` : ''}`}
                          price={money(unitCost(id, line?.settings))} count={line?.count ?? 0} onChange={(by) => setAssets({ systems: bump(assets.systems, id, by) })} />
                        {line && <LineSettings id={id} settings={line.settings} onChange={(s) => setAssets({ systems: withSettings(assets.systems, id, s) })} />}
                      </div>
                    );
                  })}
                </div>
              </div>
            ))}
          </fieldset>
          <fieldset>
            <legend>Vehicles</legend>
            <div className="acct-lines">
              {Object.entries(PATROL_VEHICLES).map(([id, v]) => (
                <Line key={id} title={v.name} detail={v.desc} count={count(assets.vehicles, id)} onChange={(by) => setAssets({ vehicles: bump(assets.vehicles, id, by) })} />
              ))}
            </div>
          </fieldset>
          <People groups={assets.people} onChange={(people) => setAssets({ people })} />
        </div>
        <aside className="acct-sum">
          <dl>
            <dt>Sensors</dt><dd>{totals.sensors}</dd>
            <dt>Effectors</dt><dd>{totals.effectors}</dd>
            <dt>Vehicles</dt><dd>{totals.vehicles}</dd>
            <dt>People</dt><dd>{totals.people}</dd>
            <dt>Systems cost</dt><dd>{money(totals.cost)}</dd>
          </dl>
          <p className="acct-muted">{describeTotals(totals)}. With a pack deployed the budget is no limit: the pack and the magazines are, and the cost shows in the end-of-deployment report.</p>
          {error && <p className="acct-error" role="alert">{error}</p>}
          <button className={`acct-go${busy ? ' busy' : ''}`} disabled={busy || !draft.name.trim()}>{busy ? 'Saving' : 'Save pack'}</button>
        </aside>
      </div>
    </form>
  );
}
