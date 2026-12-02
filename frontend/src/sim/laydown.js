// Placing, selling and restoring systems, and the network wiring between them. Like the laydown, the wiring is locked
// once the first wave starts, so runs are comparable.

import { Vector3 } from 'three';
import { WORLD, BUILD, COMMS, ECONOMY, PATROL, PATROL_VEHICLES, STRUCTURES, carries, defaultSlot, mountLoadoutProblem, slotsFor, slotFor, vehicleId } from './config/index.js';
import { MAST_SIDE, hostFor, platformOf, regroupVehicles } from './sharing.js';
import { SITE_POS, u, hdist, hereU, roofM } from './units.js';
import { groundProblem, spotProblem } from './spot.js';
import { cleanZone, zoneCentre } from './attack-area.js';
import { outwardFrom } from './sensor-model.js';
import { cleanCounts, cleanMix, cleanSkill, isDefaultMix } from './attack-mix.js';
import { ENV, cleanConditions } from './conditions.js';
import { cleanTraffic, trafficIsOff } from './config/traffic.js';
import { cleanRules } from './engage-rules.js';
import { buyTerminal, money } from './economy.js';
import { capturePeople, clearPeople, removePeople, restorePeople } from './people.js';
import { fillMagazine } from './magazine.js';
import { LAYDOWN_LOCKED, designLocked } from './lock.js';
import { DEFAULT_PLAN, patrolCost, planOf, setPatrol } from './patrol.js';
import { cleanCallsign, cleanName, cleanSettings, fieldsFor, setSetting, unitCost, unitDef } from './unit-config.js';
import { mountedSettings, mountedSettingProblem, nextCarrierId } from './vehicle-loadouts.js';
import { configureVehicle, placeVehicle, sellCarrier, singleMount } from './vehicle-placement.js';
import { captureOne, restoreOne } from './laydown-unit.js';
export { move } from './laydown-unit.js';

// saved holds a unit's settings and custom names, and reserved the callsigns other saved units will need.
export function addStructure(w, id, x, z, saved = {}, reserved) {
  const vehicle = vehicleId(saved.vehicle), mounted = carries(vehicle, id), slot = saved.mountSlot ?? defaultSlot(vehicle, id);
  const def = unitDef(id, mounted ? mountedSettings(vehicle, slot, id, saved.settings) : cleanSettings(id, saved.settings));
  if (mounted) {
    def.vehicle = vehicle; def.mountSlot = slot;
    def.carrierId = saved.carrierId ?? nextCarrierId(w);
    if (saved.rider) def.rider = true;
  }
  const y = hereU(x, z) + u(roofM(def, x * WORLD.metresPerUnit, z * WORLD.metresPerUnit));
  const s = { def, health: def.health || 30, pos: new Vector3(x, y, z), cd: 0, aim: 0, beamTarget: null };
  if (mounted && !saved.carrierId) s.legacyVehicle = true;
  // unless it is told otherwise, it faces away from what is defended, so it follows a drawn area or a walking patrol
  // a jammer on a pan-and-tilt head faces where the fusion node last turned it (s.slewTo, tasking.js)
  Object.defineProperty(def, 'facing', { get: () => s.slewTo ?? def.settings.facing ?? outwardFrom(w.state.zoneCentre, s.pos) });
  const name = cleanName(saved.name), callsign = cleanCallsign(saved.callsign);
  if (name || callsign) s.custom = { name, callsign };
  fillMagazine(s);
  w.structures.push(s);
  w.net.registerNode(s, reserved);
  return s;
}

export function removeStructure(w, s) {
  const index = w.structures.indexOf(s);
  if (index < 0) return;
  w.net.deregisterNode(s);
  w.structures.splice(index, 1);
}

export function placementProblem(w, x, z, def, cost = def.cost) {
  if (!Number.isFinite(x) || !Number.isFinite(z)) return 'Choose a spot on the map';
  if (designLocked(w)) return LAYDOWN_LOCKED;
  if (w.structures.length >= BUILD.maxSystems) return `No more than ${BUILD.maxSystems} systems, so the laydown can still be saved`;
  const here = spotProblem(w, x, z, def); // what the ground and what stands round it allow (spot.js)
  if (here) return here;
  const kit = w.state.kit;
  if (kit) {
    const held = kit[def.id] ?? 0, placed = w.structures.filter((s) => s.def.id === def.id).length;
    if (placed >= held) return held ? `All ${held} ${def.product} in your deployment pack are placed` : `The ${def.product} is not in your deployment pack`;
  }
  if (!w.state.packed && w.state.budget < cost) return `Not enough budget (${money(cost)} needed, ${money(w.state.budget)} left)`;
  return null;
}

// A deployment pack in use: the budget only counts the cost, and a kit ({ system id: how many }) limits what can be placed.
// true is a pack with no kit limit, as older run logs have; anything falsy is no pack.
export function setPacked(w, kit, vehicles) {
  w.state.packed = !!kit;
  w.state.kit = kit && typeof kit === 'object'
    ? Object.fromEntries(Object.entries(kit).filter(([id, n]) => STRUCTURES[id] && Number.isInteger(n) && n > 0))
    : null;
  w.state.vehicleKit = kit && vehicles && typeof vehicles === 'object' && !Array.isArray(vehicles)
    ? Object.entries(vehicles).reduce((stock, [old, n]) => {
      const id = vehicleId(old);
      if (Object.hasOwn(PATROL_VEHICLES, id) && Number.isInteger(n) && n > 0) stock[id] = (stock[id] ?? 0) + n;
      return stock;
    }, {})
    : null;
}

// A system on a vehicle stands at the vehicle's mast height, as in a patrol.
export const onVehicle = (id, settings, vehicle) => vehicle ? mountedSettings(vehicle, defaultSlot(vehicle, id), id, settings) : settings;

// Returns the reason it can't be placed, or null if it was. With a vehicle, the system is parked on it.
// Placed beside a vehicle parked from a pack, a system goes onto it if it has room; beside a radar, a camera goes on its mast.
export function place(w, id, x, z, settings, vehicle) {
  vehicle = vehicleId(vehicle);
  if (!Object.hasOwn(STRUCTURES, id ?? '')) return 'Choose a known system';
  if (vehicle != null && !carries(vehicle, id)) return `A ${PATROL_VEHICLES[vehicle]?.name ?? 'vehicle'} cannot carry the ${STRUCTURES[id].name}`;
  if (vehicle) return placeVehicle(w, vehicle, x, z, singleMount(vehicle, id, settings));
  const host = hostFor(w, x, z, STRUCTURES[id]);
  if (host?.vehicle) {
    const head = host.vehicle, crew = platformOf(w, head);
    const mounts = crew.map(s => ({ slot: s.def.mountSlot, system: s.def.id, settings: { ...s.def.settings } }));
    const slot = slotsFor(head.def.vehicle).find(s => !mountLoadoutProblem(head.def.vehicle, [...mounts, { slot: s.id, system: id, settings }]));
    return slot ? configureVehicle(w, head.def.carrierId, [...mounts, { slot: slot.id, system: id, settings }]) : 'That equipment does not fit the vehicle’s free positions';
  }
  if (host?.mast) {
    ({ x, z } = { x: host.mast.pos.x + u(MAST_SIDE), z: host.mast.pos.z });
    if (STRUCTURES[id].mount != null) settings = { ...settings, mount: host.mast.def.mount };
  }
  const cost = unitCost(id, cleanSettings(id, settings));
  const problem = placementProblem(w, x, z, STRUCTURES[id], cost);
  if (problem) return problem;
  w.state.budget -= cost; w.ledger.capex += cost;
  addStructure(w, id, x, z, { settings });
  return null;
}

// Sell the nearest system to this point, if one is close enough, or remove the nearest group of people if they are nearer. Selling a
// vehicle's first system sells the vehicle with everything on it.
const PEOPLE_PICK = 60; // metres: a group is drawn small, so a click this close means it
export function sell(w, x, z) {
  if (designLocked(w)) { w.emit('toast', LAYDOWN_LOCKED); return; }
  let best = null, bd = u(150);
  for (const s of w.structures) { const d = hdist(s.pos, { x, z }); if (d < bd && !s.escort) { bd = d; best = s; } } // the escort goes with its patrol
  let group = null, gd = Math.min(bd, u(PEOPLE_PICK));
  for (const g of w.people) { const d = Math.hypot(g.x - x, g.z - z); if (d < gd && !g.patrol) { gd = d; group = g; } }
  if (group) { removePeople(w, group.id); return; }
  if (!best) return;
  sellCarrier(w, best);
}

export function captureLaydown(w) {
  return {
    // sorted, so the order systems were placed in cannot change the run
    structures: w.structures.filter((s) => !s.escort).map(captureOne)
      .sort((a, b) => a.id.localeCompare(b.id) || a.x - b.x || a.z - b.z),
    fusionUplinks: [...w.net.fusion.uplinks], fusionCell: w.net.fusion.cellBand,
    ...(Object.keys(cleanRules(w.engageRules)).length ? { engageRules: cleanRules(w.engageRules) } : {}), // left out with none, so older laydowns stay as they were
    ...capturePeople(w),
    ...(w.state.zone ? { zone: w.state.zone } : {}),
    ...(isDefaultMix(w.state.attack) ? {} : { attack: w.state.attack }),
    ...(w.state.attackCounts ? { attackCounts: w.state.attackCounts } : {}),
    ...(Object.keys(w.state.attackSkill).length ? { attackSkill: { ...w.state.attackSkill } } : {}),
    ...(w.state.conditions === 'day' ? {} : { conditions: w.state.conditions }),
    ...(trafficIsOff(w.state.traffic) ? {} : { traffic: cleanTraffic(w.state.traffic) }),
    ...(w.patrol ? { patrol: w.patrol.route, patrolColumn: w.patrol.column, patrolPlan: planOf(w.patrol) } : {}),
  };
}

// Why a saved laydown can't be afforded at today's prices, or null if it can.
export function costProblem(spec) {
  const terminals = [...spec.structures.map((l) => l.uplink), ...spec.fusionUplinks].filter(Boolean);
  const total = spec.structures.reduce((sum, l) => sum + unitCost(l.id, l.vehicle
    ? mountedSettings(l.vehicle, l.mountSlot ?? defaultSlot(l.vehicle, l.id), l.id, l.settings)
    : cleanSettings(l.id, l.settings)), 0) + terminals.reduce((sum, k) => sum + COMMS[k].cost, 0)
    + (spec.patrol ? patrolCost(spec.patrolColumn ?? PATROL.foot.column, spec.fusionUplinks.includes('starlink')) : 0);
  return total > ECONOMY.budget ? `That laydown costs ${money(total)}, more than the ${money(ECONOMY.budget)} budget at today's prices` : null;
}

// Rebuild the systems and their wiring, charging the budget as if they had just been bought.
// here: the laydown was made for other ground, so it is laid out round this site and any system that cannot stand on this ground is
// left out. Returns how many were.
export function restoreLaydown(w, spec, here = false) {
  const charge = (v) => { w.state.budget -= v; w.ledger.capex += v; };
  const reserved = new Set(spec.structures.map((l) => cleanCallsign(l.callsign)).filter(Boolean));
  w.reservedCarrierIds = new Set(spec.structures.map(l => l.carrierId).filter(Boolean));
  let left = 0;
  for (const l of spec.structures) {
    if (here && groundProblem(w, l.x, l.z)) { left++; continue; }
    const s = restoreOne(w, l, reserved);
    charge(s.def.cost);
    if (l.uplink) charge(COMMS[l.uplink].cost);
  }
  delete w.reservedCarrierIds;
  charge(regroupVehicles(w)); // legacy riders may move onto a smaller, cheaper mounting position
  for (const k of spec.fusionUplinks) { w.net.fusion.uplinks.add(k); w.ledger.terminals[k]++; charge(COMMS[k].cost); }
  w.net.fusion.cellBand = spec.fusionCell;
  clearPeople(w);
  restorePeople(w, spec.people);
  applyZone(w, cleanZone(spec.zone));
  w.state.attack = cleanMix(spec.attack);
  w.state.attackCounts = cleanCounts(spec.attackCounts);
  w.state.attackSkill = cleanSkill(spec.attackSkill);
  applyConditions(w, spec.conditions);
  w.state.traffic = cleanTraffic(spec.traffic);
  w.engageRules = cleanRules(spec.engageRules);
  w.emit('engageRules');
  const refused = spec.patrol && setPatrol(w, spec.patrol, spec.patrolColumn ?? PATROL.foot.column, spec.patrolPlan ?? DEFAULT_PLAN); // a saved route comes from outside the game, so it is checked again
  if (refused) w.emit('toast', `The saved patrol was left out: ${refused}`);
  return left;
}

// The light and weather the run is fought in. Like the laydown, it is locked once the first wave starts. Returns why not, or null.
export function setConditions(w, name) {
  if (designLocked(w)) return 'The conditions are locked once the first wave starts';
  applyConditions(w, name);
  return null;
}
export function applyConditions(w, name) { w.state.conditions = ENV.now = cleanConditions(name); }

function applyZone(w, points) {
  w.state.zone = points;
  w.state.zoneCentre = points ? zoneCentre(points) : SITE_POS;
}

// The area the enemy attacks, in place of the station. Like the laydown, it is locked once the first wave starts. Returns why not, or null.
export function setZone(w, points) {
  if (designLocked(w)) return 'The area to defend is locked once the first wave starts';
  if (points && w.patrol) return 'Clear the patrol first: with a patrol, the patrol is what the enemy attacks';
  applyZone(w, cleanZone(points));
  return null;
}

// Change one field on one unit, paying or being refunded the difference. A null value goes back to the standard one. Returns why not, or null.
export function configureUnit(w, s, key, value) {
  if (designLocked(w)) return LAYDOWN_LOCKED;
  if (!w.structures.includes(s)) return 'That equipment is no longer deployed';
  const field = fieldsFor(s.def.id).find((f) => f.key === key);
  if (!field) return 'That cannot be changed on this system';
  const invalidMount = mountedSettingProblem(s.def, key, value);
  if (invalidMount) return invalidMount;
  const before = s.def.cost, was = s.def.settings[key];
  const slot = slotFor(s.def.vehicle, s.def.mountSlot);
  if (slot && key === 'mount') s.def.settings.mount = value ?? slot.height;
  else if (!setSetting(s.def.settings, field, s.def.id, value)) return field.invalid ?? `Not a valid ${field.label.toLowerCase()}`;
  const delta = s.def.cost - before;
  if (!w.state.packed && delta > w.state.budget) {
    if (was == null) delete s.def.settings[key]; else s.def.settings[key] = was;
    return `Not enough budget (${money(delta)} more needed, ${money(w.state.budget)} left)`;
  }
  w.state.budget -= delta; w.ledger.capex += delta;
  if (key === 'fitted') s.jamBands = new Set([...s.jamBands].filter((b) => s.def.fitted.includes(b))); // a band taken out stops being jammed
  if (s.escort) {
    const entry = w.patrol?.escorts.find(e => e.s === s), row = entry && w.patrol.column[entry.columnIndex];
    if (row?.vehicle === 'foot') {
      row.settings = w.patrol.escorts.filter(e => e.columnIndex === entry.columnIndex).map(({ s: member }) => ({ ...member.def.settings }));
    } else if (row) {
      const siblings = w.patrol.escorts.filter(e => e.columnIndex === entry.columnIndex);
      const { system, also, ...location } = row;
      w.patrol.column[entry.columnIndex] = { ...location,
        mounts: siblings.map(({ s: member }) => ({ slot: member.def.mountSlot, system: member.def.id, settings: { ...member.def.settings } })) };
    }
  }
  return null;
}

// Give a unit its own name and callsign. An empty one goes back to the automatic one. Returns why not, or null.
export function renameUnit(w, s, name, callsign) {
  if (designLocked(w)) return LAYDOWN_LOCKED;
  const cleanN = cleanName(name), cleanC = cleanCallsign(callsign);
  if (callsign && !cleanC) return 'A callsign is up to 12 letters, numbers, spaces or dashes';
  const short = cleanC || s.autoShort;
  const taken = [...w.net.nodes.values(), w.net.gui].some((o) => o !== s && o.short?.toLowerCase() === short.toLowerCase());
  if (taken) return `${short} is already in use`;
  s.custom = cleanN || cleanC ? { name: cleanN, callsign: cleanC } : undefined;
  w.net.renameNode(s);
  return null;
}

// ---------- the network design: terminals, wires and settings ----------
// Every sensor and effector reaches the fusion node through a terminal (Starlink or cellular) that costs money; the fusion
// node needs its own.
// a system the network can wire: not the perimeter, and not one its crew works by hand off the network
const isNode = (s) => (s.def.role === 'sensor' || s.def.role === 'effector') && s.def.id !== 'perimeter' && s.def.networked !== false;
const locked = (w) => { if (!designLocked(w)) return false; w.emit('toast', 'The network is locked once the first wave starts'); return true; };

export const unwired = (w) => [...w.net.nodes.values()].filter((s) => isNode(s) && !s.uplink);
// The unwired systems no link reaches where they stand: no cell tower in view on their band, and too little open sky for Starlink.
export const stranded = (w) => unwired(w).filter((s) => !w.net.comms.linkFor(s, 'cellular', s.cellBand).up && !w.net.comms.linkFor(s, 'starlink').up);

// kind: 'starlink' | 'cellular' | null (unplug)
export function wireNode(w, s, kind) {
  if (kind && s.def.networked === false) { w.emit('toast', `${s.name} is worked by its crew and cannot be networked`); return false; }
  if (locked(w)) return false;
  if ((s.uplink || null) === kind) return true;
  if (!buyTerminal(w, s.uplink, kind)) return false;
  s.uplink = kind;
  return true;
}
export function wireFusion(w, kind, on) {
  if (locked(w)) return false;
  const f = w.net.fusion.uplinks;
  if (on === f.has(kind)) return true;
  if (on ? !buyTerminal(w, null, kind) : !buyTerminal(w, kind, null)) return false;
  if (on) f.add(kind); else f.delete(kind);
  return true;
}
export function setCellBand(w, s, band) { if (!designLocked(w)) s.cellBand = band; }
export function setFusionCellBand(w, band) { if (!designLocked(w)) w.net.fusion.cellBand = band; }
export function toggleJamBand(w, s, band, on) { if (!on) s.jamBands.delete(band); else if (s.def.fitted.includes(band)) s.jamBands.add(band); } // an operating setting, allowed any time, on fitted bands only

// Wire everything unwired: cellular where a tower reaches well, otherwise Starlink if it has sky, and give the fusion node both.
export function autoWire(w) {
  if (locked(w)) return;
  let cell = 0, sat = 0, none = 0;
  for (const s of w.net.nodes.values()) {
    if (!isNode(s) || s.uplink) continue;
    const c = w.net.comms.linkFor(s, 'cellular', s.cellBand), k = w.net.comms.linkFor(s, 'starlink');
    const pick = c.up && c.quality > 0.4 ? 'cellular' : k.up ? 'starlink' : c.up ? 'cellular' : null;
    if (pick && wireNode(w, s, pick)) pick === 'cellular' ? cell++ : sat++; else none++;
  }
  wireFusion(w, 'starlink', true); wireFusion(w, 'cellular', true);
  w.emit('toast', `Wired ${cell + sat} systems (${cell} cellular, ${sat} Starlink)${none ? `; ${none} could not be connected` : ''}; fusion node on both`);
}
// Wire every networked system, and the fusion node, on one kind of link, replacing what each had. Says how many have no link there.
export function wireAll(w, kind) {
  if (locked(w)) return;
  let done = 0, failed = 0, dead = 0;
  for (const s of w.net.nodes.values()) {
    if (!isNode(s) || s.def.networked === false) continue;
    if (wireNode(w, s, kind)) { done++; if (!w.net.comms.linkFor(s, kind, s.cellBand).up) dead++; } else failed++;
  }
  wireFusion(w, kind, true);
  const name = kind === 'starlink' ? 'Starlink' : 'cellular';
  w.emit('toast', `Wired ${done} systems and the fusion node on ${name}${failed ? `; ${failed} could not be (the budget?)` : ''}${dead ? `; ${dead} have no ${name} link where they stand` : ''}`);
}
export function clearWires(w) {
  if (locked(w)) return;
  for (const s of w.net.nodes.values()) if (isNode(s) && s.uplink) wireNode(w, s, null);
  wireFusion(w, 'starlink', false); wireFusion(w, 'cellular', false);
}
export function setJamming(w, s, on) { if (s.jamBands) s.jamOn = !!on; } // a jammer switched by hand: also allowed any time
