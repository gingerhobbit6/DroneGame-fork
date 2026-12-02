// Group only explicit shared identities. Old co-located vehicles stay separate.
import { Vector3 } from 'three';
import { slotFor, SYSTEM_UNIT_M } from '../sim/config/index.js';
import { drawnUnit } from './system-parts.js';

const axis = new Vector3(0, 1, 0);
export function carrierViews(structures, eye) {
  const groups = new Map(), result = new Map();
  for (const s of structures) {
    const key = s.def.vehicle ? s.def.carrierId ?? s : s;
    if (!groups.has(key)) groups.set(key, []);
    groups.get(key).push(s);
  }
  for (const members of groups.values()) {
    const owner = members.find(s => s.def.mountSlot === 'primary') ?? members[0];
    const hidden = members.some(s => s === eye || eye && s.nodeId === eye.nodeId
      || s.def.carrierId && s.def.carrierId === eye?.def?.carrierId);
    for (const s of members) result.set(s, { renderHull: s === owner && !s.def.rider, hidden });
  }
  return result;
}

export function structureAnchor(s, target = new Vector3(), unit = drawnUnit()) {
  const slot = slotFor(s.def.vehicle, s.def.mountSlot);
  if (!slot) return target.copy(s.pos);
  target.set(slot.position[0], 0, slot.position[2]).multiplyScalar(unit / SYSTEM_UNIT_M)
    .applyAxisAngle(axis, s.heading ?? 0).add(s.pos);
  return target;
}
