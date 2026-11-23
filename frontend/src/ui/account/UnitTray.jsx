// The deployment pack tray: the kit of the unit deployed from the profile, to drag onto the map. Counts come from the map itself,
// so selling a system puts it back in the tray. They are the limit too: while a pack is deployed, only its kit can be placed.

import { useState } from 'react';
import { PATROL_VEHICLES, PEOPLE, STRUCTURES, TOOLBAR, carries } from '../../sim/config/index.js';
import { useGame } from '../hooks.js';
import { PanelHead, SystemCard, dragProps, onKeys } from '../SystemCard.jsx';
import { remaining, useAccount } from './pack.js';
import { Movable } from '../Movable.jsx';
import { VehicleLoadout, firstLoadout, loadoutProblem } from '../VehicleLoadout.jsx';

const LIME = 0xc6ff00;
const toPlace = (l) => (l.left ? `${l.left} of ${l.count} to place` : `All ${l.count} placed`);

// A vehicle consumes one carrier and every selected device, including duplicates.
function VehicleCard({ game, line, systems, locked }) {
  const fits = systems.filter((l) => carries(line.id, l.id));
  const stock = Object.fromEntries(systems.map(item => [item.id, item.left]));
  const [mounts, setMounts] = useState(() => firstLoadout(line.id, stock, fits.find(item => item.left)?.id));
  const system = mounts[0]?.system;
  const problem = loadoutProblem(line.id, mounts, stock);
  const v = PATROL_VEHICLES[line.id], usable = !!system && line.left > 0 && !problem && !locked;
  const isPicked = () => !!system && game.getTool() === system && game.toolVehicle() === line.id && JSON.stringify(game.toolMounts()) === JSON.stringify(mounts);
  const pick = () => { if (usable) game.pickFromTray(system, line.id, mounts); };
  const changeMounts = next => {
    const picked = isPicked();
    setMounts(next);
    if (!picked || JSON.stringify(next) === JSON.stringify(mounts)) return;
    if (loadoutProblem(line.id, next, stock)) game.setTool(system);
    else game.pickFromTray(next[0].system, line.id, next);
  };
  const products = mounts.map(mount => STRUCTURES[mount.system].product).join(', ');
  return (
    <div className="tray-vehicle">
      {fits.length > 0 ? (
        <VehicleLoadout vehicle={line.id} mounts={mounts} onChange={changeMounts} stock={stock} disabled={locked}
          labelPrefix={v.name} primaryLabel={`What the ${v.name} carries`} />
      ) : <span className="muted">Nothing in this pack fits on a {v.name}.</span>}
      <div role="button" tabIndex={0} data-tray-vehicle={line.id} aria-pressed={isPicked()}
        aria-disabled={!usable || undefined} className={`pick-card tray-line vehicle-pick${line.left ? '' : ' used'}`}
        title={system ? `Drag the ${v.name} with ${products} onto the map, or click it and then click the map` : v.desc}
        onClick={pick} onKeyDown={onKeys(pick)} {...dragProps(game, { system, vehicle: line.id, mounts }, usable)}>
        <b>{v.name}</b>{system && <span className="vehicle-products">{mounts.map(mount => <span key={mount.slot}>{STRUCTURES[mount.system].product}</span>)}</span>}
        <span className="tray-left">{line.count == null ? 'Click it, then click the map' : toPlace(line)}</span>
      </div>
    </div>
  );
}

export function UnitTray({ withWizard }) {
  const game = useGame(), account = useAccount();
  const unit = account?.activeUnit;
  if (!unit) return null;
  const left = remaining(unit.assets, game.sim), tool = game.getTool();
  const systems = left.systems.filter((l) => STRUCTURES[l.id]), people = left.people; // a system a later version drops is skipped
  const locked = game.sim.designLocked();
  return (
    <Movable id="tool-picker" title="Deployment pack" className={`panel${withWizard ? ' with-wizard' : ''}`} role="region" aria-label={`Deployment pack: ${unit.name}`}>
      <PanelHead title={`${unit.callsign ? `${unit.callsign}: ` : ''}${unit.name}`} color={LIME} onHide={() => game.openCatalogue('unit', false)} />
      <p className="pick-hint">Drag each item onto the map to deploy it. The count shows what is still to place. A system or vehicle can also be clicked, then placed by clicking the map.</p>
      <button type="button" id="btn-edit-pack" onClick={account.editPack}>Edit this pack</button>
      {systems.length > 0 && <p className="opt-h">Sensors and effectors</p>}
      <div className="pick-list">
        {systems.map((l) => (
          <SystemCard key={l.id} id={l.id} pressed={l.id === tool && !game.toolVehicle()} onPick={() => game.pickFromTray(l.id)} className={`tray-line${l.left ? '' : ' used'}`}>
            <span className="tray-left">{toPlace(l)}</span>
          </SystemCard>
        ))}
      </div>
      {people.length > 0 && <p className="opt-h">People</p>}
      <div className="pick-list">
        {people.map((g, i) => (
          <div key={i} className={`pick-card tray-line${g.left ? '' : ' used'}`} data-tray-people={i} title={PEOPLE[g.protection].desc} {...dragProps(game, { people: { count: g.count, protection: g.protection } }, !locked)}>
            <b>{g.count} people</b><span className="pick-price">{PEOPLE[g.protection].name}</span>
            <span className="tray-left">{g.left ? 'Drag onto the map' : 'Placed'}</span>
          </div>
        ))}
      </div>
      {left.vehicles.length > 0 && (
        <>
          <p className="opt-h">Vehicles</p>
          <p className="muted">Fit each named position from the available kit. One fitted vehicle counts once, including vehicles in the patrol&apos;s column.</p>
          <div className="pick-list">
            {left.vehicles.map((l) => <VehicleCard key={l.id} game={game} line={l} systems={systems} locked={locked} />)}
          </div>
        </>
      )}
      {!systems.length && !people.length && !left.vehicles.length && <p className="muted">This pack is empty. Add kit to it from your profile.</p>}
    </Movable>
  );
}

// Vehicles from Place systems: each with the system it carries, chosen here, dragged or clicked onto the map like a system. With a
// pack, its vehicles and systems still to place; without one, every vehicle and any system it can carry.
export function VehiclePicker({ withWizard }) {
  const game = useGame(), unit = useAccount()?.activeUnit, locked = game.sim.designLocked();
  const left = unit ? remaining(unit.assets, game.sim) : null;
  const systems = left ? left.systems.filter((l) => STRUCTURES[l.id]) : TOOLBAR.flatMap((g) => g.classes).map((id) => ({ id, left: 4 }));
  const vehicles = left ? left.vehicles : Object.keys(PATROL_VEHICLES).map((id) => ({ id, left: 1 }));
  return (
    <Movable id="tool-picker" title="Vehicles" className={`panel${withWizard ? ' with-wizard' : ''}`} role="region" aria-label="Park a vehicle with a system on board">
      <PanelHead title="Vehicles" color={0xd99a00} onHide={() => game.openCatalogue('vehicles', false)} />
      <p className="pick-hint">Fit each named equipment position, then drag the vehicle onto the map, or click it and then click the map. Larger installations reserve nearby positions. Each device keeps its mounting height.</p>
      {vehicles.length ? <div className="pick-list">{vehicles.map((l) => <VehicleCard key={l.id} game={game} line={l} systems={systems} locked={locked} />)}</div>
        : <p className="muted">Your pack has no vehicles. Add them from your profile.</p>}
    </Movable>
  );
}
