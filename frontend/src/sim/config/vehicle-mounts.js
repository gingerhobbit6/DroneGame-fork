// One trusted layout shared with API validation. Coordinates are artwork metres;
// capacities are labelled game assumptions, not certified vehicle installations.
import catalogue from '../../../../shared/vehicle-mounts.json' with { type: 'json' };
import { STRUCTURES } from './systems.js';

export const VEHICLE_MOUNTS = catalogue.vehicles;
Object.defineProperty(VEHICLE_MOUNTS, 'mule', { value: VEHICLE_MOUNTS.themis });
export const MOUNT_CLASSES = catalogue.classes;
export const MAX_VEHICLE_MOUNTS = 4;
const own = (object, key) => Object.hasOwn(object, key ?? '');

export const slotsFor = vehicle => own(VEHICLE_MOUNTS, vehicle) ? VEHICLE_MOUNTS[vehicle].slots : [];
export const slotFor = (vehicle, slot) => slotsFor(vehicle).find(value => value.id === slot) ?? null;
export const mountFits = (vehicle, slot, system) => !!slotFor(vehicle, slot)?.allowed.includes(system);
export const defaultSlot = (vehicle, system) => slotsFor(vehicle).find(slot => slot.allowed.includes(system))?.id ?? null;
export const carriesMount = (vehicle, system) => defaultSlot(vehicle, system) !== null;

// Old patrol rows and callers keep their one-device interpretation. They never
// merge with another carrier merely because its type or position is the same.
export function mountsOf(row) {
  if (Array.isArray(row?.mounts)) return row.mounts;
  if (!row?.system || row.also != null && !Array.isArray(row.also)) return [];
  const ids = [row.system, ...(row.also ?? [])];
  if (ids.length > MAX_VEHICLE_MOUNTS) return [];
  if (row.vehicle === 'foot') return ids.map((system, i) => ({ slot: null, system, ...(row.settings?.[i] ? { settings: row.settings[i] } : {}) }));
  // Old multi-system saves did not name positions. Find a legal allocation,
  // rather than silently overlapping devices in the first compatible slot.
  function fit(index, mounts) {
    if (index === ids.length) return mounts;
    for (const slot of slotsFor(row.vehicle)) {
      const next = [...mounts, { slot: slot.id, system: ids[index] }];
      if (!mountLoadoutProblem(row.vehicle, next)) {
        const found = fit(index + 1, next);
        if (found) return found;
      }
    }
    return null;
  }
  return fit(0, []) ?? ids.map(system => ({ slot: defaultSlot(row.vehicle, system), system }));
}

export function mountLoadoutProblem(vehicle, mounts) {
  const profile = own(VEHICLE_MOUNTS, vehicle) && VEHICLE_MOUNTS[vehicle];
  if (!profile) return 'Choose a vehicle';
  if (!Array.isArray(mounts) || mounts.length < 1 || mounts.length > profile.slots.length) return `Fit between 1 and ${profile.slots.length} devices`;
  const occupied = new Set();
  for (const mount of mounts) {
    if (!mount || typeof mount !== 'object' || Array.isArray(mount)
      || Object.keys(mount).some(key => !['slot', 'system', 'settings'].includes(key))) return 'Invalid mounting assignment';
    if (mount.settings != null && (typeof mount.settings !== 'object' || Array.isArray(mount.settings))) return 'Invalid mounted equipment settings';
    const slot = slotFor(vehicle, mount.slot);
    if (!slot) return 'Choose a known mounting position';
    if (occupied.has(slot.id)) return 'Each mounting position takes one device';
    if (!mountFits(vehicle, slot.id, mount.system)) return `That equipment does not fit the ${slot.label.toLowerCase()}`;
    if (mount.settings?.panels != null && (!Number.isInteger(mount.settings.panels) || mount.settings.panels < 1 || mount.settings.panels > slot.maxPanels)) return `${slot.label} permits at most ${slot.maxPanels} radar panel${slot.maxPanels === 1 ? '' : 's'}`;
    occupied.add(slot.id);
  }
  for (const mount of mounts) {
    // Reservations describe the primary installation's full swept footprint.
    // Auxiliary panels are independently limited to one compact panel.
    if (mount.slot !== 'primary') continue;
    const reserved = profile.reservations[mount.system] ?? [];
    if (reserved.some(slot => occupied.has(slot) && slot !== mount.slot)) return `${STRUCTURES[mount.system]?.product ?? mount.system} reserves nearby mounting positions`;
  }
  return null;
}

// A mounted sensor's simulated height follows its physical slot. User edits are
// bounded to the short support or mast supplied by that slot, without resizing it.
export function mountSettings(vehicle, slotId, system, settings = {}) {
  const slot = slotFor(vehicle, slotId), def = STRUCTURES[system];
  const result = { ...settings };
  if (!slot || !def) return result;
  if (def.mount != null) {
    const minimum = slot.position[1] + .1;
    result.mount = Math.max(minimum, Math.min(slot.maxHeight,
      Number.isFinite(settings.mount) ? settings.mount : slot.height));
  }
  if (def.panels != null || def.kind === 'radar' && slot.maxPanels === 1) {
    result.panels = Math.max(1, Math.min(slot.maxPanels, Number.isInteger(settings.panels) ? settings.panels : 1));
  }
  return result;
}

export const carrierKey = s => s.def?.vehicle && s.def.vehicle !== 'foot' ? s.def.carrierId ?? `legacy:${s.nodeId}` : null;
export function carrierCounts(structures, predicate = () => true) {
  const seen = new Set(), counts = {};
  for (const s of structures) {
    if (!s.def?.vehicle || s.def.vehicle === 'foot' || !predicate(s)) continue;
    const key = s.def.carrierId ?? s.platform ?? s;
    if (seen.has(key)) continue;
    const vehicle = s.def.vehicle === 'mule' ? 'themis' : s.def.vehicle;
    seen.add(key); counts[vehicle] = (counts[vehicle] ?? 0) + 1;
  }
  return counts;
}
