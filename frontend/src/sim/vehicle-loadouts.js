// Validation and accounting shared by parked vehicles, patrols and saved layouts.
import { BUILD, MAX_ESCORTS, MAX_FOOT_BEARERS, MAX_ON_FOOT, PATROL, PATROL_VEHICLES, STRUCTURES, carrierCounts, defaultSlot,
  escortCarries, mountLoadoutProblem, mountSettings, mountsOf, slotFor, vehicleId } from './config/index.js';
import { cleanSettings } from './unit-config.js';

export const CARRIER_ID = /^[A-Za-z0-9][A-Za-z0-9_-]{0,63}$/;
const reservedIds = new Set(['__proto__', 'constructor', 'prototype']);
export const validCarrierId = value => typeof value === 'string' && CARRIER_ID.test(value) && !reservedIds.has(value.toLowerCase());

export function mountedSettings(vehicle, slot, system, values = {}) {
  const clean = cleanSettings(system, values);
  // Ordinary ground-mast minima must not raise a short roof bracket on reload.
  if (Number.isFinite(values?.mount)) clean.mount = values.mount;
  return mountSettings(vehicle, slot, system, clean);
}

export const cleanMounts = (vehicle, mounts) => mounts.map(({ slot, system, settings }) => ({
  slot, system, settings: mountedSettings(vehicle, slot, system, settings),
}));

export function nextCarrierId(w) {
  const occupied = new Set(w.structures.map(s => s.def.carrierId).filter(Boolean));
  let id;
  do { id = `carrier-${w.carrierUid = (w.carrierUid ?? 0) + 1}`; }
  while (occupied.has(id) || w.reservedCarrierIds?.has(id));
  return id;
}

// excluded nodes are replaced atomically. Vehicle rows count once regardless of
// how many independent networked devices occupy them.
export function inventoryProblem(w, systems, vehicles = [], excluded = []) {
  const ignored = new Set(excluded), existing = w.structures.filter(s => !ignored.has(s));
  if (existing.length + systems.length > BUILD.maxSystems) return `No more than ${BUILD.maxSystems} systems, so the laydown can still be saved`;
  if (w.state.kit) {
    const used = {};
    for (const s of existing) used[s.def.id] = (used[s.def.id] ?? 0) + 1;
    for (const id of systems) used[id] = (used[id] ?? 0) + 1;
    for (const [id, count] of Object.entries(used)) {
      if (count > (w.state.kit[id] ?? 0)) return `Not enough ${STRUCTURES[id]?.product ?? id} in your deployment pack`;
    }
  }
  if (w.state.vehicleKit) {
    const used = carrierCounts(existing);
    for (const value of vehicles) {
      const id = vehicleId(value);
      if (id !== 'foot') used[id] = (used[id] ?? 0) + 1;
    }
    for (const [id, count] of Object.entries(used)) {
      if (count > (w.state.vehicleKit[id] ?? 0)) return `Not enough ${PATROL_VEHICLES[id]?.name ?? id} vehicles in your deployment pack`;
    }
  }
  return null;
}

export function savedMountProblem(w, spec) {
  if (!spec || !Array.isArray(spec.structures)) return 'Invalid saved deployment';
  if (spec.structures.length > BUILD.maxSystems) return `No more than ${BUILD.maxSystems} systems, so the laydown can still be saved`;
  const groups = new Map(), systems = [], vehicles = [];
  for (const record of spec.structures) {
    if (!record || !Object.hasOwn(STRUCTURES, record.id ?? '')
      || !Number.isFinite(record.x) || !Number.isFinite(record.z)) return 'Invalid saved system';
    systems.push(record.id);
    const grouped = record.carrierId != null || record.mountSlot != null;
    if (grouped && (!record.vehicle || !validCarrierId(record.carrierId) || typeof record.mountSlot !== 'string')) return 'Mounted systems need a vehicle, carrier identity and slot';
    if (!record.vehicle) continue;
    const slot = grouped ? record.mountSlot : defaultSlot(record.vehicle, record.id);
    const mount = { slot, system: record.id, ...(record.settings ? { settings: record.settings } : {}) };
    const problem = mountLoadoutProblem(record.vehicle, [mount]);
    if (problem) return problem;
    if (!grouped) {
      if (!record.rider) vehicles.push(vehicleId(record.vehicle));
      continue;
    }
    let group = groups.get(record.carrierId);
    if (!group) {
      group = { vehicle: vehicleId(record.vehicle), x: record.x, z: record.z, mounts: [] };
      groups.set(record.carrierId, group); vehicles.push(vehicleId(record.vehicle));
    }
    if (group.vehicle !== vehicleId(record.vehicle) || group.x !== record.x || group.z !== record.z) return 'Mounted devices on one carrier must share its vehicle and position';
    group.mounts.push(mount);
  }
  for (const group of groups.values()) {
    const problem = mountLoadoutProblem(group.vehicle, group.mounts);
    if (problem) return problem;
  }
  if (spec.patrol && spec.patrolColumn != null && (!Array.isArray(spec.patrolColumn)
    || spec.patrolColumn.length > MAX_ESCORTS + MAX_FOOT_BEARERS)) return 'Invalid saved patrol column';
  if (spec.patrol) for (const row of spec.patrolColumn ?? PATROL.foot.column) {
    if (row?.mounts != null && (row.system != null || row.also != null)) return 'Choose either legacy systems or a mounting loadout';
    const mounts = mountsOf(row);
    if (row?.vehicle === 'foot') {
      if (row.mounts != null || !mounts.length || mounts.length > MAX_ON_FOOT || mounts.some(m => !escortCarries('foot', m.system))) return 'Invalid hand-held patrol equipment';
      systems.push(...mounts.map(m => m.system));
      continue;
    }
    const problem = mountLoadoutProblem(row?.vehicle, mounts);
    if (problem) return problem;
    systems.push(...mounts.map(m => m.system)); vehicles.push(vehicleId(row.vehicle));
  }
  return inventoryProblem(w, systems, vehicles, w.structures);
}

export function mountedSettingProblem(def, key, value) {
  if (def.vehicle === 'foot' && key === 'mount' && value != null && value !== 1.5) return 'A soldier carries equipment at 1.5 m';
  const slot = slotFor(def.vehicle, def.mountSlot);
  if (!slot) return null;
  if (key === 'mount' && value != null && (!Number.isFinite(value) || value < slot.position[1] + .1 || value > slot.maxHeight)) return `This mount supports heights from ${(slot.position[1] + .1).toFixed(1)} to ${slot.maxHeight} m`;
  if (key === 'panels' && value != null && (!Number.isInteger(value) || value < 1 || value > slot.maxPanels)) return `This position supports at most ${slot.maxPanels} radar panel${slot.maxPanels === 1 ? '' : 's'}`;
  return null;
}
