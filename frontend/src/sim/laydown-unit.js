// Saved placed-system identity and atomic movement, independent of pricing.
import { BUILD, COMMS, vehicleId } from './config/index.js';
import { u, hdist } from './units.js';
import { platformOf } from './sharing.js';
import { LAYDOWN_LOCKED, designLocked } from './lock.js';
import { addStructure, placementProblem, removeStructure } from './laydown.js';

// What a save keeps of one system, and putting it back. Charging is left to the caller.
export function captureOne(s) {
  return {
    id: s.def.id, x: s.pos.x, z: s.pos.z, uplink: s.uplink || null, cellBand: s.cellBand, jam: s.jamBands ? [...s.jamBands] : null,
    ...(s.jamOn && s.def.trigger === 'manual' ? { on: true } : {}), // switched on by hand
    ...(Object.keys(s.def.settings).length ? { settings: { ...s.def.settings } } : {}),
    ...(s.def.vehicle ? { vehicle: s.def.vehicle, carrierId: s.def.carrierId, mountSlot: s.def.mountSlot } : {}),
    ...(s.def.rider ? { rider: true } : {}), // it rides on the vehicle the system beside it carries
    ...(s.custom?.name ? { name: s.custom.name } : {}),
    ...(s.custom?.callsign ? { callsign: s.custom.callsign } : {}),
  };
}
export function restoreOne(w, l, reserved) {
  const s = addStructure(w, l.id, l.x, l.z, l.vehicle ? { ...l, vehicle: vehicleId(l.vehicle) } : l, reserved);
  if (l.uplink) { s.uplink = l.uplink; w.ledger.terminals[l.uplink]++; }
  s.cellBand = l.cellBand;
  if (l.jam && s.jamBands) s.jamBands = new Set(l.jam.filter((b) => s.def.fitted.includes(b)));
  if (l.on === true && s.jamBands) s.jamOn = true;
  return s;
}

// Move a placed system, with its settings, wiring and name, before the first wave. A vehicle moves with every system on it. Returns why
// it can't, or null; if it can't, the system stays where it was. Nothing is bought or refunded.
export function move(w, s, x, z) {
  if (designLocked(w)) return LAYDOWN_LOCKED;
  if (!w.structures.includes(s)) return 'That system is no longer on the map';
  if (s.escort) return 'A patrol\u2019s systems move with the patrol: change its column instead';
  if (s.def.rider) return 'It rides on a vehicle: move the vehicle';
  const crew = platformOf(w, s), platform = s.platform;
  const kept = crew.map((o) => ({
    l: { ...captureOne(o), name: o.custom?.name || o.autoName, callsign: o.custom?.callsign || o.autoShort }, // it keeps its name
    dx: o.pos.x - s.pos.x, dz: o.pos.z - s.pos.z,
  }));
  const from = { x: s.pos.x, z: s.pos.z };
  for (const o of crew) { if (o.uplink) w.ledger.terminals[o.uplink]--; removeStructure(w, o); } // judged as if it were not there
  // nothing is bought, so the budget is not asked. A new system may go onto a vehicle or a mast here; one that is moved keeps its own ground
  const problem = placementProblem(w, x, z, s.def, 0) || (w.structures.some((o) => hdist(o.pos, { x, z }) < u(BUILD.spacing)) ? 'Too close to another structure' : null);
  const at = problem ? from : { x, z };
  const moved = kept.map(({ l, dx, dz }) => restoreOne(w, { ...l, x: at.x + dx, z: at.z + dz }));
  if (platform != null) for (const o of moved) o.platform = platform;
  w.emit('moved', moved[0]);
  return problem;
}
