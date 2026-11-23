// Each vehicle has one shared identity and independent equipment nodes. Keeping
// the complete mutation here makes stock, cost and slot rejection atomic.
import { BUILD, COMMS, STRUCTURES, defaultSlot, mountLoadoutProblem } from './config/index.js';
import { buyTerminal, money } from './economy.js';
import { designLocked, LAYDOWN_LOCKED } from './lock.js';
import { addStructure, placementProblem, removeStructure, wireNode } from './laydown.js';
import { clearPatrol } from './patrol.js';
import { unitCost } from './unit-config.js';
import { cleanMounts, inventoryProblem, nextCarrierId } from './vehicle-loadouts.js';
import { groundProblem } from './spot.js';

const membersOf = (w, id) => id == null ? [] : w.structures.filter(s => s.def.carrierId === id);
const moduleCost = mounts => mounts.reduce((sum, m) => sum + unitCost(m.system, m.settings), 0);
const charge = (w, value) => { w.state.budget -= value; w.ledger.capex += value; };

export function vehiclePlacementProblem(w, vehicle, x, z, mounts) {
  if (designLocked(w)) return LAYDOWN_LOCKED;
  const invalid = mountLoadoutProblem(vehicle, mounts);
  if (invalid) return invalid;
  if (!Number.isFinite(x) || !Number.isFinite(z)) return 'Choose a spot on the map';
  const ground = groundProblem(w, x, z);
  if (ground) return ground;
  const clean = cleanMounts(vehicle, mounts);
  return inventoryProblem(w, clean.map(m => m.system), [vehicle])
    || placementProblem(w, x, z, STRUCTURES[clean[0].system], moduleCost(clean));
}

export function placeVehicle(w, vehicle, x, z, mounts) {
  const problem = vehiclePlacementProblem(w, vehicle, x, z, mounts);
  if (problem) return problem;
  const clean = cleanMounts(vehicle, mounts), carrierId = nextCarrierId(w);
  for (const m of clean) {
    const s = addStructure(w, m.system, x, z, { vehicle, carrierId, mountSlot: m.slot, settings: m.settings });
    charge(w, s.def.cost);
  }
  return null;
}

function refund(w, s, fraction = BUILD.sellRefund) {
  charge(w, -Math.round(s.def.cost * fraction));
  if (s.uplink) buyTerminal(w, s.uplink, null);
  removeStructure(w, s);
}

export function sellUnit(w, nodeId) {
  if (designLocked(w)) return LAYDOWN_LOCKED;
  const s = w.structures.find(value => value.nodeId === nodeId);
  if (!s) return 'That equipment is no longer deployed';
  if (s.escort) {
    if (s.def.vehicle === 'foot') {
      const entry = w.patrol.escorts.find(value => value.s === s);
      const row = entry && w.patrol.column[entry.columnIndex];
      if (!row) return 'That equipment is no longer in the patrol';
      const siblings = w.patrol.escorts.filter(value => value.columnIndex === entry.columnIndex && value.s !== s);
      if (siblings.length) {
        refund(w, s, 1);
        w.patrol.escorts = w.patrol.escorts.filter(value => value.s !== s);
        w.patrol.column[entry.columnIndex] = { ...row, system: siblings[0].s.def.id, also: undefined,
          ...(row.settings ? { settings: [{ ...siblings[0].s.def.settings }] } : {}) };
        delete siblings[0].s.def.rider;
        return null;
      }
    }
    const members = membersOf(w, s.def.carrierId).filter(value => value !== s);
    if (members.length) return configureVehicle(w, s.def.carrierId,
      members.map(value => ({ slot: value.def.mountSlot, system: value.def.id, settings: { ...value.def.settings } })));
    const entry = w.patrol.escorts.find(value => value.s === s), row = entry.columnIndex;
    if (w.patrol.column.length === 1) { clearPatrol(w); return null; }
    refund(w, s, 1);
    w.patrol.escorts = w.patrol.escorts.filter(value => value.s !== s);
    w.patrol.column.splice(row, 1);
    for (const escort of w.patrol.escorts) if (escort.columnIndex > row) escort.columnIndex--;
  } else refund(w, s);
  return null;
}

export function sellCarrier(w, s) {
  for (const member of s.def.carrierId ? membersOf(w, s.def.carrierId) : [s]) refund(w, member);
}

export function configureVehicle(w, carrierId, requested) {
  if (designLocked(w)) return LAYDOWN_LOCKED;
  const old = membersOf(w, carrierId), first = old[0];
  if (!first) return 'That vehicle is no longer deployed';
  const vehicle = first.def.vehicle, problem = mountLoadoutProblem(vehicle, requested);
  if (problem) return problem;
  const mounts = cleanMounts(vehicle, requested.map(m => {
    const previous = old.find(s => s.def.mountSlot === m.slot && s.def.id === m.system);
    return { ...m, settings: m.settings ?? previous?.def.settings };
  }));
  const stock = inventoryProblem(w, mounts.map(m => m.system), [vehicle], old);
  if (stock) return stock;
  const retained = new Set(old.filter(s => mounts.some(m => m.slot === s.def.mountSlot && m.system === s.def.id)));
  const removed = old.filter(s => !retained.has(s));
  const additions = mounts.filter(m => !old.some(s => s.def.mountSlot === m.slot && s.def.id === m.system));
  const terminalCredit = removed.reduce((sum, s) => sum + (s.uplink ? COMMS[s.uplink].cost : 0), 0);
  const terminalCost = first.escort ? additions.filter(m => STRUCTURES[m.system].networked !== false).length * COMMS.starlink.cost : 0;
  const delta = moduleCost(mounts) - old.reduce((sum, s) => sum + s.def.cost, 0) + terminalCost - terminalCredit;
  if (!w.state.packed && delta > w.state.budget) return `Not enough budget (${money(delta)} more needed, ${money(w.state.budget)} left)`;

  const escort = first.escort && w.patrol.escorts.find(e => e.s === first);
  // Once validation succeeds no operation below can refuse. Terminal cost has
  // already been included, so the same total remains available for wiring.
  for (const s of removed) refund(w, s, 1);
  const fitted = [];
  for (const m of mounts) {
    let s = old.find(value => retained.has(value) && value.def.mountSlot === m.slot);
    if (s) {
      const before = s.def.cost;
      for (const key of Object.keys(s.def.settings)) delete s.def.settings[key];
      Object.assign(s.def.settings, m.settings); charge(w, s.def.cost - before);
      if (s.jamBands) s.jamBands = new Set([...s.jamBands].filter(band => s.def.fitted.includes(band)));
    } else {
      s = addStructure(w, m.system, first.pos.x, first.pos.z, { vehicle, carrierId, mountSlot: m.slot, settings: m.settings });
      s.heading = first.heading ?? 0; s.wheelTravelMetres = first.wheelTravelMetres ?? 0;
      charge(w, s.def.cost);
      if (escort) s.escort = true;
    }
    fitted.push(s);
  }
  if (escort) {
    for (const s of fitted) if (!retained.has(s) && s.def.networked !== false) wireNode(w, s, 'starlink');
    w.patrol.escorts = w.patrol.escorts.filter(e => !old.includes(e.s));
    w.patrol.escorts.push(...fitted.map(s => ({ ...escort, s })));
    const row = w.patrol.column[escort.columnIndex];
    w.patrol.column[escort.columnIndex] = { vehicle, mounts: mounts.map(m => ({ ...m, settings: { ...m.settings } })), gap: row.gap, side: row.side ?? 0 };
  }
  return null;
}

export const singleMount = (vehicle, system, settings) => [{ slot: defaultSlot(vehicle, system), system, ...(settings ? { settings } : {}) }];
