import { STRUCTURES, VEHICLE_MOUNTS, mountFits, mountLoadoutProblem, slotsFor } from '../sim/config/index.js';
import './vehicle-loadout.css';

export function loadoutProblem(vehicle, mounts, stock = null) {
  const problem = mountLoadoutProblem(vehicle, mounts);
  if (problem || !stock) return problem;
  const needed = {};
  for (const mount of mounts) needed[mount.system] = (needed[mount.system] ?? 0) + 1;
  for (const [id, count] of Object.entries(needed)) {
    if (count > (stock[id] ?? 0)) return `Only ${stock[id] ?? 0} ${STRUCTURES[id]?.product ?? id} available for this vehicle`;
  }
  return null;
}

export function firstLoadout(vehicle, stock = null, preferred = null) {
  for (const slot of slotsFor(vehicle)) {
    const allowed = slot.allowed.filter(id => !stock || (stock[id] ?? 0) > 0);
    const system = allowed.includes(preferred) ? preferred : allowed[0];
    if (system) return [{ slot: slot.id, system }];
  }
  return [];
}

// Preserve only positions that still physically fit. The caller tells the player
// about every removed assignment before applying the changed carrier.
export function transferLoadout(vehicle, mounts, stock = null) {
  const kept = [], removed = [];
  for (const mount of mounts) {
    if (mountFits(vehicle, mount.slot, mount.system) && !mountLoadoutProblem(vehicle, [...kept, mount])) kept.push(mount);
    else removed.push(mount);
  }
  return { mounts: kept.length ? kept : firstLoadout(vehicle, stock), removed };
}

export function VehicleLoadout({ vehicle, mounts, onChange, stock = null, disabled = false, labelPrefix = 'Vehicle', primaryLabel }) {
  const profile = VEHICLE_MOUNTS[vehicle], problem = loadoutProblem(vehicle, mounts, stock);
  if (!profile) return null;
  const update = (slot, system) => {
    const next = mounts.filter(mount => mount.slot !== slot);
    if (system) next.push({ slot, system });
    onChange(profile.slots.flatMap(position => next.filter(mount => mount.slot === position.id)));
  };
  return <fieldset className="vehicle-loadout" disabled={disabled}>
    <legend>{labelPrefix} equipment: {mounts.length}/{profile.slots.length} positions</legend>
    <p className="muted">{profile.summary} Capacity is a game assumption.</p>
    {profile.slots.map(slot => {
      const selected = mounts.find(mount => mount.slot === slot.id)?.system ?? '';
      const others = mounts.filter(mount => mount.slot !== slot.id);
      const reserved = others.some(mount => mount.slot === 'primary' && profile.reservations[mount.system]?.includes(slot.id));
      const ids = slot.allowed.filter(id => !stock || Object.hasOwn(stock, id) || id === selected);
      return <label className="vehicle-slot" key={slot.id}>
        <span>{slot.label}{reserved ? ' (reserved)' : ''}</span>
        <select aria-label={slot.id === 'primary' && primaryLabel ? primaryLabel : `${labelPrefix}: ${slot.label}`} value={selected}
          disabled={disabled || reserved && !selected} onChange={event => update(slot.id, event.target.value)}>
          <option value="">Empty</option>
          {ids.map(id => {
            const free = stock ? Math.max(0, (stock[id] ?? 0) - others.filter(mount => mount.system === id).length) : null;
            const reason = mountLoadoutProblem(vehicle, [...others, { slot: slot.id, system: id }]);
            return <option key={id} value={id} disabled={id !== selected && (!!reason || free === 0)}>
              {STRUCTURES[id].product} · {STRUCTURES[id].role}{free == null ? '' : ` · ${free} available`}{reason ? ' · needs free neighbouring positions' : ''}
            </option>;
          })}
        </select>
      </label>;
    })}
    {problem && <p className="vehicle-loadout-error" role="status">{problem}</p>}
  </fieldset>;
}
