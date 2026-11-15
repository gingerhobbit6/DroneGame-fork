// Narrowing the pack editor's catalogue: by a system's type, the kind of patrol that can carry it, its size and what it costs. The
// carry rules are the patrol's own (sim/config/patrol.js): a dismounted patrol's soldiers take hand-held kit and its THeMIS light
// systems, a mounted patrol's vehicles their classes of system, and the rest only stands on a fixed mount.

import { ESCORT_CARRIERS, MOUNTS, PATROL_TYPES, STRUCTURES, TOOLBAR, escortCarries } from '../../sim/config/index.js';
import { GBP_PER_USD } from '../../sim/economy.js';

// The types of system, as the catalogue groups them (RF detector, jammer, gun...). A system's type is its group there.
export const TYPES = TOOLBAR.map((g) => ({ id: g.kind, name: g.name }));
const TYPE_OF = Object.fromEntries(TOOLBAR.flatMap((g) => g.classes.map((id) => [id, g.kind])));

const OR = new Intl.ListFormat('en-GB', { type: 'disjunction' });
const carriers = (type) => PATROL_TYPES[type].takes.map((id) => ESCORT_CARRIERS[id].name.replace(/^Soldier on foot$/, 'a soldier on foot'));
// The patrols a pack can field (not the older mixed kind), or nothing that moves (a fixed mount).
export const CARRIERS = [
  ...['dismounted', 'mounted'].map((id) => ({ id, name: `${PATROL_TYPES[id].name} patrol`, desc: `Carried by ${OR.format(carriers(id))}` })),
  { id: 'fixed', name: 'Fixed mount', desc: 'No patrol can carry it: it is set up on its own mount' },
];
export const SIZES = [{ id: 'S', name: 'Small' }, { id: 'M', name: 'Medium' }, { id: 'L', name: 'Large' }];
// Price bands in pounds, as prices show; a band takes its min and stops short of its max.
export const PRICE_BANDS = [
  { id: 'u10k', name: 'Under £10k', min: 0, max: 1e4 },
  { id: '10k', name: '£10k–£50k', min: 1e4, max: 5e4 },
  { id: '50k', name: '£50k–£250k', min: 5e4, max: 2.5e5 },
  { id: '250k', name: '£250k–£1M', min: 2.5e5, max: 1e6 },
  { id: '1m', name: 'Over £1M', min: 1e6, max: Infinity },
];

// carrier: one CARRIERS id or null for any. types, sizes, bands: any of these, or all when empty.
export const NO_FILTER = { types: [], carrier: null, sizes: [], bands: [] };
// How many choices are on: each type, size and band, and the carrier.
export const chosen = (f) => f.types.length + (f.carrier != null) + f.sizes.length + f.bands.length;
export const isFiltered = (f) => chosen(f) > 0;

export function carriedBy(id, carrier) {
  if (carrier === 'fixed') return !Object.hasOwn(MOUNTS, id);
  return !!PATROL_TYPES[carrier]?.takes.some((c) => escortCarries(c, id)); // a soldier's own gun is fired on foot, so no vehicle takes it
}

// Whether a system passes the filter. usd: its price in dollars, as the config keeps it (its settings can change it).
export function matches(id, f, usd = STRUCTURES[id].cost) {
  if (f.types.length && !f.types.includes(TYPE_OF[id])) return false;
  if (f.carrier != null && !carriedBy(id, f.carrier)) return false;
  if (f.sizes.length && !f.sizes.includes(STRUCTURES[id].size)) return false;
  const gbp = usd * GBP_PER_USD;
  return !f.bands.length || PRICE_BANDS.some((b) => f.bands.includes(b.id) && gbp >= b.min && gbp < b.max);
}

// The systems that pass, in their order. price(id): a system's price in dollars.
export const filterSystems = (ids, f, price = (id) => STRUCTURES[id].cost) => ids.filter((id) => matches(id, f, price(id)));

// The filter with one choice turned on or off: the carrier is one at a time, types, sizes and bands any number.
export function toggle(f, key, value) {
  if (key === 'carrier') return { ...f, carrier: f.carrier === value ? null : value };
  return { ...f, [key]: f[key].includes(value) ? f[key].filter((v) => v !== value) : [...f[key], value] };
}
