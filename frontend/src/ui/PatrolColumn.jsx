// Legacy mixed patrol rows, retaining named vehicle positions and soldier-carried equipment.
import { ESCORT_CARRIERS, MAX_ESCORTS, MAX_ESCORT_GAP, MAX_ESCORT_SIDE, MOUNTS, ON_FOOT, PATROL, PATROL_VEHICLES, STRUCTURES, carrierCounts, escortCarries, mountsOf, vehicleId } from '../sim/config/index.js';
import { useGame } from './hooks.js';
import { useAccount } from './account/pack.js';
import { NumberInput } from './NumberInput.jsx';
import { VehicleLoadout, firstLoadout, loadoutProblem, transferLoadout } from './VehicleLoadout.jsx';

const foot = entry => Object.hasOwn(ON_FOOT, entry.vehicle);
const carried = entry => mountsOf(entry).map(mount => mount.system);

export function PatrolColumn({ patrol, locked }) {
  const game = useGame(), pack = useAccount()?.activeUnit;
  const column = patrol.column, packed = pack ? pack.assets.vehicles : null;
  const parked = carrierCounts(game.sim.structures, system => !system.escort);
  const spare = (id, row) => !packed || Object.hasOwn(ON_FOOT, id) ? Infinity
    : packed.filter(line => vehicleId(line.id) === vehicleId(id)).reduce((sum, line) => sum + line.count, 0)
      - (parked[vehicleId(id)] ?? 0) - column.filter((entry, index) => index !== row && vehicleId(entry.vehicle) === vehicleId(id)).length;
  const stockFor = row => {
    if (!pack) return null;
    const stock = Object.fromEntries(pack.assets.systems.map(line => [line.id, line.count]));
    const used = [...game.sim.structures.filter(system => !system.escort).map(system => system.def.id),
      ...column.flatMap((entry, index) => index === row ? [] : carried(entry))];
    for (const id of used) stock[id] = Math.max(0, (stock[id] ?? 0) - 1);
    return stock;
  };
  const choices = row => Object.keys(ESCORT_CARRIERS).filter(id => id === vehicleId(column[row]?.vehicle) || spare(id, row) > 0);
  const added = (packed ? Object.keys(PATROL_VEHICLES) : ['themis']).find(id => spare(id, -1) > 0 && firstLoadout(id, stockFor(-1)).length);
  const apply = next => {
    const refused = game.commands.setPatrol(patrol.route, next);
    if (refused) game.toast(refused);
    game.bump();
  };
  const live = () => game.sim.getPatrol().column;
  const change = (index, edit) => apply(live().map((entry, row) => row === index ? { ...entry, ...edit } : entry));
  const changeMounts = (index, mounts) => {
    const entry = live()[index], problem = loadoutProblem(entry.vehicle, mounts, stockFor(index));
    if (problem) { game.toast(problem); return; }
    const next = mounts.map(mount => {
      const settings = mount.settings ?? pack?.assets.systems.find(line => line.id === mount.system)?.settings;
      return { ...mount, ...(settings ? { settings: { ...settings } } : {}) };
    });
    apply(live().map((row, i) => i === index ? { vehicle: entry.vehicle, gap: entry.gap, side: entry.side ?? 0, mounts: next } : row));
  };
  const changeVehicle = (index, vehicle) => {
    const old = live()[index];
    if (Object.hasOwn(ON_FOOT, vehicle)) {
      const stock = stockFor(index), ids = carried(old).filter(id => escortCarries(vehicle, id) && (!stock || stock[id] > 0));
      const system = ids[0] ?? Object.keys(MOUNTS).find(id => escortCarries(vehicle, id) && (!stock || stock[id] > 0));
      if (!system) { game.toast('No available equipment can be carried on foot'); return; }
      return apply(live().map((entry, row) => row === index ? { vehicle, system, gap: old.gap, side: old.side ?? 0 } : entry));
    }
    const { mounts, removed } = transferLoadout(vehicle, foot(old) ? [] : mountsOf(old), stockFor(index));
    if (!mounts.length) { game.toast('No available equipment fits that vehicle'); return; }
    apply(live().map((entry, row) => row === index ? { vehicle, mounts, gap: old.gap, side: old.side ?? 0 } : entry));
    if (removed.length) game.toast(`Removed incompatible equipment: ${removed.map(mount => STRUCTURES[mount.system].product).join(', ')}. The compatible positions were retained.`);
  };
  if (locked) return <ul className="people-list">{column.map((entry, index) => <li key={index}><span>
    {ESCORT_CARRIERS[entry.vehicle].name}: {carried(entry).map(id => STRUCTURES[id].name).join(', ')}, {Math.abs(entry.gap)} m {entry.gap < 0 ? 'behind' : 'ahead'}{entry.side ? `, ${Math.abs(entry.side)} m ${entry.side < 0 ? 'left' : 'right'}` : ''}
  </span></li>)}</ul>;
  return <div className="patrol-column">
    <ul className="people-list">{column.map((entry, index) => <li key={index} data-escort={index}>
      <select aria-label={`Vehicle ${index + 1}`} value={vehicleId(entry.vehicle)} onChange={event => changeVehicle(index, event.target.value)}>
        {choices(index).map(id => <option key={id} value={id}>{ESCORT_CARRIERS[id].name}{packed && !Object.hasOwn(ON_FOOT, id) && spare(id, index) < 1 ? ' (beyond your pack)' : ''}</option>)}
      </select>
      {foot(entry) ? <select aria-label={`What vehicle ${index + 1} carries`} value={entry.system} onChange={event => change(index, { system: event.target.value })}>
        {Object.keys(MOUNTS).filter(id => escortCarries(entry.vehicle, id)).map(id => <option key={id} value={id}>{STRUCTURES[id].name}</option>)}
      </select> : <VehicleLoadout vehicle={entry.vehicle} mounts={mountsOf(entry)} onChange={mounts => changeMounts(index, mounts)} stock={stockFor(index)}
        labelPrefix={`Vehicle ${index + 1}`} primaryLabel={`What vehicle ${index + 1} carries`} />}
      <NumberInput id={`escort-gap-${index}`} aria-label={`Metres ahead of the soldiers (behind if negative), vehicle ${index + 1}`} value={entry.gap} min={-MAX_ESCORT_GAP} max={MAX_ESCORT_GAP} step={5} onCommit={value => change(index, { gap: Math.round(value) })} />
      <NumberInput id={`escort-side-${index}`} aria-label={`Metres to the right of the soldiers (left if negative), vehicle ${index + 1}`} value={entry.side ?? 0} min={-MAX_ESCORT_SIDE} max={MAX_ESCORT_SIDE} step={5} onCommit={value => change(index, { side: Math.round(value) })} />
      {column.length > 1 && <button aria-label={`Remove vehicle ${index + 1}`} title="Remove this vehicle" onClick={() => apply(live().filter((_, row) => row !== index))}>×</button>}
    </li>)}</ul>
    <p className="muted">The first figure is metres ahead of the lead soldier, or behind if negative; the second is metres to the right, or left if negative. Vehicles keep these places round turns. Weapons halt the patrol to fire; jammers work on the move. Vans and box lorries carry surveillance equipment and interceptor drones. A soldier on foot carries hand-held equipment.</p>
    {packed && <p className="muted">The column takes your pack&apos;s vehicles: {packed.map(line => `${line.count} ${PATROL_VEHICLES[line.id].name}`).join(', ')}, less any parked on the map.</p>}
    {column.length < MAX_ESCORTS && (added ? <button id="escort-add" onClick={() => apply([...live(), {
      vehicle: added, mounts: firstLoadout(added, stockFor(-1), 'gun_hmg'), gap: -PATROL.foot.escortGap * live().length, side: 0,
    }])}>Add a vehicle</button> : <p className="muted">{choices(-1).some(id => !Object.hasOwn(ON_FOOT, id)) ? 'No available equipment fits the spare vehicles in your pack.' : 'Every vehicle in your pack is in use.'}</p>)}
  </div>;
}
