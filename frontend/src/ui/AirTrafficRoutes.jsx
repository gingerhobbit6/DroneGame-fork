import { TRAFFIC_TYPES } from '../sim/config/crewed.js';

function NumberInput({ label, value, onChange, min, max, disabled }) {
  return <label>{label}<input key={value} type="number" defaultValue={value} min={min} max={max} disabled={disabled}
    onBlur={e => {
      if (e.target.value !== '' && Number(e.target.value) !== value) onChange(Number(e.target.value));
      e.target.value = String(value); // refused input returns to the stored value; an accepted edit mounts its new value
    }} /></label>;
}

export function AirTrafficRoutes({ routes, update, disabled }) {
  const change = (index, fields) => update(routes.map((r, i) => i === index ? { ...r, ...fields } : r));
  const add = () => {
    let n = 1; while (routes.some(r => r.id === `custom-${n}`)) n++;
    update([...routes, { id: `custom-${n}`, types: ['dauphin'], ratePerHour: 2, maxActive: 2,
      altitudeM: 400, altitudeReference: 'agl', waypoints: [[-3000, 500], [3000, 500]], closed: [],
      allegiance: 'neutral', mission: 'civilian', clearance: true }]);
  };
  return <>
    <p className="note">Route coordinates are metres east and north of the map centre. Heights, rates and closures are scenario settings.</p>
    {routes.map((r, i) => <details key={r.id} open={routes.length === 1}>
      <summary>Route {i + 1}: {r.types.map(id => TRAFFIC_TYPES[id].label).join(', ')}</summary>
      <label>Aircraft<select value={r.types[0]} disabled={disabled} onChange={e => {
        const type = e.target.value;
        change(i, { types: [type], ...(type === 'boeing747' ? { altitudeM: 10500, altitudeReference: 'msl' } : {}) });
      }}>{Object.entries(TRAFFIC_TYPES).map(([id, d]) => <option key={id} value={id}>{d.label}</option>)}</select></label>
      <div className="airspace-fields">
        <NumberInput label="Flights/hour" value={r.ratePerHour} min={0} max={60} disabled={disabled} onChange={v => change(i, { ratePerHour: v })} />
        <NumberInput label="Maximum present" value={r.maxActive} min={1} max={8} disabled={disabled} onChange={v => change(i, { maxActive: v })} />
        <NumberInput label="Altitude, metres" value={r.altitudeM} min={20} max={14000} disabled={disabled} onChange={v => change(i, { altitudeM: v })} />
        <label>Height reference<select value={r.altitudeReference} disabled={disabled} onChange={e => change(i, { altitudeReference: e.target.value })}><option value="agl">Above ground</option><option value="msl">Above sea level</option></select></label>
        <label>Mission<select value={r.mission} disabled={disabled} onChange={e => change(i, { mission: e.target.value })}>{['civilian', 'military', 'emergency', 'bird'].map(v => <option key={v}>{v}</option>)}</select></label>
        <label>Allegiance<select value={r.allegiance} disabled={disabled} onChange={e => change(i, { allegiance: e.target.value })}><option value="neutral">Neutral</option><option value="friendly">Friendly</option></select></label>
      </div>
      <label><input type="checkbox" checked={r.clearance} disabled={disabled} onChange={e => change(i, { clearance: e.target.checked })} /> Authorised route clearance</label>
      <p className="note">Clearance records the flight plan. Sensors still have to classify the aircraft.</p>
      {r.waypoints.map((p, point) => <div className="airspace-fields" key={point}>
        <NumberInput label={`Point ${point + 1} east`} value={p[0]} min={-100000} max={100000} disabled={disabled} onChange={v => change(i, { waypoints: r.waypoints.map((q, k) => k === point ? [v, q[1]] : q) })} />
        <NumberInput label={`Point ${point + 1} north`} value={p[1]} min={-100000} max={100000} disabled={disabled} onChange={v => change(i, { waypoints: r.waypoints.map((q, k) => k === point ? [q[0], v] : q) })} />
        {r.waypoints.length > 2 && <button disabled={disabled} onClick={() => change(i, { waypoints: r.waypoints.filter((_, k) => k !== point) })}>Remove point {point + 1}</button>}
      </div>)}
      <button disabled={disabled || r.waypoints.length >= 16} onClick={() => {
        const p = r.waypoints.at(-2), q = r.waypoints.at(-1);
        change(i, { waypoints: [...r.waypoints.slice(0, -1), [(p[0] + q[0]) / 2, (p[1] + q[1]) / 2], q] });
      }}>Add waypoint</button>
      <details><summary>Temporary closures</summary>
        {r.closed.map((interval, closure) => <div className="airspace-fields" key={closure}>
          <NumberInput label="Close at, seconds" value={interval[0]} min={0} max={86400} disabled={disabled} onChange={v => change(i, { closed: r.closed.map((q, k) => k === closure ? [v, q[1]] : q) })} />
          <NumberInput label="Reopen at, seconds" value={interval[1]} min={0} max={86400} disabled={disabled} onChange={v => change(i, { closed: r.closed.map((q, k) => k === closure ? [q[0], v] : q) })} />
          <button disabled={disabled} onClick={() => change(i, { closed: r.closed.filter((_, k) => k !== closure) })}>Remove closure</button>
        </div>)}
        <button disabled={disabled || r.closed.length >= 16} onClick={() => change(i, { closed: [...r.closed, [900, 1800]] })}>Add closure</button>
      </details>
      <button disabled={disabled} onClick={() => update(routes.filter((_, k) => k !== i))}>Remove route</button>
    </details>)}
    <button disabled={disabled || routes.length >= 8} onClick={add}>Add air route</button>
  </>;
}
