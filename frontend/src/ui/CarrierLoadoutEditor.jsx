import { useState } from 'react';
import { PATROL_VEHICLES, STRUCTURES, slotFor, slotsFor } from '../sim/config/index.js';
import { useAccount } from './account/pack.js';
import { VehicleLoadout, loadoutProblem } from './VehicleLoadout.jsx';

function LoadoutDraft({ s, game, members, mounts, locked, pack }) {
  const [draft, setDraft] = useState(mounts);
  const stock = pack ? Object.fromEntries(pack.assets.systems.map(line => [line.id, line.count]))
    : game.sim.state.kit ? { ...game.sim.state.kit } : null;
  if (stock) for (const other of game.sim.structures) {
    if (!members.includes(other)) stock[other.def.id] = Math.max(0, (stock[other.def.id] ?? 0) - 1);
  }
  const problem = loadoutProblem(s.def.vehicle, draft, stock);
  const changed = JSON.stringify(draft) !== JSON.stringify(mounts);
  const apply = () => {
    const next = draft.map(mount => ({ ...mount, settings: mount.settings
      ?? pack?.assets.systems.find(line => line.id === mount.system)?.settings ?? {} }));
    const refused = game.commands.configureVehicle(s.def.carrierId, next);
    if (refused) { game.toast(refused); return; }
    const membersNow = game.sim.structures.filter(other => other.def.carrierId === s.def.carrierId);
    game.select(membersNow.find(other => other.nodeId === s.nodeId) ?? membersNow[0] ?? null);
    game.toast('Vehicle equipment updated');
  };
  return <details>
    <summary>Edit vehicle loadout</summary>
    <VehicleLoadout vehicle={s.def.vehicle} mounts={draft} onChange={setDraft} stock={stock} disabled={locked}
      labelPrefix="Selected vehicle" />
    {!locked && <button type="button" disabled={!changed || !!problem} onClick={apply}>Apply vehicle loadout</button>}
  </details>;
}

export function CarrierLoadoutEditor({ s, game, locked }) {
  const pack = useAccount()?.activeUnit;
  if (!s.def.vehicle) return null;
  const members = s.def.carrierId ? game.sim.structures.filter(other => other.def.carrierId === s.def.carrierId) : [s];
  const mounts = slotsFor(s.def.vehicle).flatMap(slot => members.filter(other => other.def.mountSlot === slot.id).map(other => ({
    slot: slot.id, system: other.def.id, settings: { ...other.def.settings },
  })));
  return <section aria-label="Mounted vehicle equipment">
    <p><b>{PATROL_VEHICLES[s.def.vehicle].name}</b> · {members.length}/{slotsFor(s.def.vehicle).length} positions fitted</p>
    <div className="carrier-members">{members.map(other => <button type="button" key={other.nodeId} aria-pressed={other === s}
      onClick={() => game.select(other)}>
      {slotFor(other.def.vehicle, other.def.mountSlot)?.label ?? 'Main equipment mount'}: {STRUCTURES[other.def.id].product}
    </button>)}</div>
    {s.def.carrierId && <LoadoutDraft key={JSON.stringify(mounts)} s={s} game={game} members={members} mounts={mounts} locked={locked} pack={pack} />}
  </section>;
}
