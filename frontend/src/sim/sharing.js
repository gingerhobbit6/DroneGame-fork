// Systems sharing one place: up to three on a vehicle parked from a pack, and a camera with a radar on one mast. Kept apart from
// laydown.js, which places, moves and sells them by these rules.

import { BUILD, MAX_ON_VEHICLE, MOUNTS, carries, mountsOf, mountLoadoutProblem } from './config/index.js';
import { u, hdist } from './units.js';
import { mountedSettings } from './vehicle-loadouts.js';

export const nextPlatform = (w) => (w.platforms = (w.platforms ?? 0) + 1);

// The systems on one vehicle (s.platform): they share a strike and go down together (targeting.js), move together and are sold together.
export const platformOf = (w, s) => s.def.carrierId != null
  ? w.structures.filter(o => o.def.carrierId === s.def.carrierId)
  : s.platform == null ? [s] : w.structures.filter(o => o.platform === s.platform);
// May one vehicle carry these together? Up to MAX_ON_VEHICLE, each one it can carry, and one heavy (class 3) at most: an ASSUMPTION.
export const vehicleTakes = (vehicle, ids) => ids.length <= MAX_ON_VEHICLE && ids.every((id) => carries(vehicle, id)) && ids.filter((id) => MOUNTS[id] === 3).length <= 1;
export const RIDER_STEP = 1.2; // metres along the vehicle from its first system to a second (ahead) or third (behind)

// Where a system placed here goes when others stand within the spacing, or null if it can't, so it is too close:
// - onto a vehicle parked from a pack that has room for it ({ vehicle, crew }), drawn on that vehicle;
// - onto a radar's mast if it is a camera, or a camera's if it is a radar ({ mast }), as on Roke's CORTEXA GUARDIAN, an Overview
//   PodView over Echodyne EchoGuards. One camera and one radar to a mast.
export function hostFor(w, x, z, def) {
  const near = w.structures.filter((s) => hdist(s.pos, { x, z }) < u(BUILD.spacing));
  if (!near.length || near.some((s) => s.escort)) return null;
  const head = near.find((s) => s.def.vehicle && !s.def.rider);
  if (head) {
    const crew = platformOf(w, head);
    return near.every((s) => crew.includes(s)) && vehicleTakes(head.def.vehicle, [...crew.map((s) => s.def.id), def.id]) ? { vehicle: head, crew } : null;
  }
  if (near.length !== 1 || near[0].def.vehicle) return null;
  const kinds = new Set([def.kind, near[0].def.kind]);
  return kinds.size === 2 && kinds.has('camera') && kinds.has('radar') ? { mast: near[0] } : null;
}
export const MAST_SIDE = 1.5; // metres from the mast's middle, so the two models stand side by side at its top

// Systems on one vehicle are saved one by one, a few metres apart, while separate systems stand at least the spacing apart. So systems
// on the same kind of vehicle within a few metres of each other are one vehicle again, the first of them carrying it.
export function regroupVehicles(w) {
  let costDelta = 0;
  const near = (a, b) => hdist(a.pos, b.pos) < u(RIDER_STEP * 2.5);
  for (const s of w.structures) {
    if (!s.legacyVehicle || s.escort || s.def.rider) continue;
    // Proximity never merges separate named carriers. Older explicit riders
    // are attached only where the current physical mounting layout permits it.
    const crew = w.structures.filter(o => o !== s && o.legacyVehicle && o.def.rider && !o.escort && o.def.vehicle === s.def.vehicle && near(o, s));
    if (!crew.length) continue;
    const members = [s, ...crew.slice(0, MAX_ON_VEHICLE - 1)];
    const mounts = mountsOf({ vehicle: s.def.vehicle, system: s.def.id, also: members.slice(1).map(o => o.def.id) });
    if (mountLoadoutProblem(s.def.vehicle, mounts)) continue;
    for (let i = 0; i < members.length; i++) {
      const o = members[i];
      o.def.carrierId = s.def.carrierId; o.def.mountSlot = mounts[i].slot;
      const before = o.def.cost, settings = mountedSettings(o.def.vehicle, mounts[i].slot, o.def.id, o.def.settings);
      for (const key of Object.keys(o.def.settings)) delete o.def.settings[key];
      Object.assign(o.def.settings, settings); // unitDef's getters retain this settings object
      costDelta += o.def.cost - before;
      o.pos.copy(s.pos); o.legacyVehicle = false;
    }
  }
  for (const s of w.structures) {
    if (s.legacyVehicle && s.def.rider && !s.escort) delete s.def.rider;
    delete s.legacyVehicle;
  }
  return costDelta;
}
