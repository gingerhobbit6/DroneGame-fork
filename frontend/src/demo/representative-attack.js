// The demo's attackers, and what a real attack of the chosen drone types looks like.
//
// The representative attack is a game assumption drawn from public reporting of the war in Ukraine, not a model: a reconnaissance
// drone finds the site first; loitering munitions follow once it is on station; first-person-view and fibre-optic drones come in a
// stream, each from its own direction; long-range strike drones arrive close together on one or two axes, padded out with decoys.

import { DRONES, THREAT_GROUPS } from '../sim/config/index.js';

// The drone types the demo's waves send: the generic types and the Russian ones.
export const DEMO_GROUPS = THREAT_GROUPS.filter((g) => g.name === 'Generic types' || g.name === 'Russia');
export const DEMO_ATTACK = DEMO_GROUPS.flatMap((g) => g.drones.map((d) => d.id));

export const isStrike = (id) => DRONES[id]?.role !== 'spotter';

// spotter, decoy, longRange (from off the map), loiter (a loitering munition launched nearer), or close (first-person-view, fibre-optic)
export function roleOf(id) {
  const def = DRONES[id];
  if (def.role === 'spotter') return 'spotter';
  if (/decoy/i.test(def.name)) return 'decoy';
  if ((def.variantOf ?? def.id) === 'fw') return def.launch === 'long' || def.launch === 'short' ? 'loiter' : 'longRange';
  return 'close';
}

// A short tag for each kind of drone, for the launch list: its type, or what it does where that matters more (a decoy, a loitering munition).
export const TYPE_TAGS = {
  S: 'Spotter: finds the site and watches, and never strikes',
  FPV: 'First-person view: a small strike drone a pilot flies by its camera, over radio',
  FO: 'Fibre-optic: flown down a cable, so it sends no radio and cannot be jammed',
  FW: 'Fixed-wing strike: a long-range one-way attack drone',
  LM: 'Loitering munition: circles until it finds a target, then dives',
  D: 'Decoy: draws fire away from the drones that strike; some are armed',
};
export function typeTag(id) {
  const role = roleOf(id), type = DRONES[id].variantOf ?? id;
  if (role === 'spotter') return 'S';
  if (role === 'decoy') return 'D';
  if (role === 'loiter') return 'LM';
  return type === 'fo' ? 'FO' : type === 'fpv' ? 'FPV' : 'FW';
}

// the colour the map draws the drone's type in, so its tag matches its symbol
export const tagColour = (id) => `#${(DRONES[DRONES[id].variantOf ?? id].color ?? 0xffffff).toString(16).padStart(6, '0')}`;

const TURN = Math.PI * 2;
// Shares out `total` drones among `ids`, taking turns, so every chosen type comes.
const share = (ids, total) => Array.from({ length: ids.length ? Math.max(total, ids.length) : 0 }, (_, i) => ids[i % ids.length]);

// count drones of the chosen strike types (any type, spotters too, with withSpotters), taken at random, a second and a half apart,
// each from its own random direction (null: the simulation rolls it).
export function launchPlan(ids, count, random = Math.random, withSpotters = false) {
  const pool = withSpotters ? ids.filter((id) => Object.hasOwn(DRONES, id)) : ids.filter(isStrike);
  return Array.from({ length: pool.length ? count : 0 }, (_, i) => ({ type: pool[Math.floor(random() * pool.length)], t: i * 1.5, bearing: null }));
}

// A whole attack of the chosen types, as [{ type, t, bearing }] for the devLaunch command.
export function representativePlan(ids, random = Math.random) {
  const by = { spotter: [], decoy: [], longRange: [], loiter: [], close: [] };
  for (const id of ids) if (Object.hasOwn(DRONES, id)) by[roleOf(id)].push(id);
  const plan = [];
  const axis = random() * TURN; // the direction the attack is planned from
  const near = (a, spread) => a + (random() - 0.5) * spread;
  // 1. one reconnaissance drone of each type, first
  by.spotter.forEach((type, i) => plan.push({ type, t: i * 3, bearing: near(axis, 0.6) }));
  const onStation = by.spotter.length ? 25 : 0; // the strikes wait until something is watching
  // 2. loitering munitions, two of each type, from the spotter's side
  share(by.loiter, by.loiter.length * 2).forEach((type, i) => plan.push({ type, t: onStation + i * 8, bearing: near(axis, 1) }));
  // 3. a stream of first-person-view and fibre-optic drones, each from its own direction
  share(by.close, 10).forEach((type, i) => plan.push({ type, t: onStation + 5 + i * 5, bearing: null }));
  // 4. long-range strike drones together on one or two axes, with as many decoys again among them
  const strikes = share(by.longRange, 6), decoys = share(by.decoy, by.decoy.length ? Math.max(strikes.length, 4) : 0);
  const axes = strikes.length + decoys.length > 8 ? [axis, axis + Math.PI * (0.5 + random())] : [axis];
  [...strikes, ...decoys].forEach((type, i) => plan.push({ type, t: onStation + 15 + random() * 20, bearing: near(axes[i % axes.length], 0.25) }));
  return plan.sort((a, b) => a.t - b.t);
}
