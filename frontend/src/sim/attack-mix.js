// Which drone types the waves send. The default is the four generic types, which keeps the original waves exactly.
// A wave has a slot for each of the four types (see waves.js). Each slot sends the ticked drones of its type, taking turns, or any
// ticked strike drone if none of its type is ticked. Spotters only come if one is ticked, because they never strike.

import { ADAPT, DRONES, DRONE_CLASSES } from './config/index.js';
import { designLocked } from './lock.js';

export const DEFAULT_MIX = DRONE_CLASSES.map((d) => d.id);
const isSpotter = (id) => DRONES[id].role === 'spotter';
const typeOf = (id) => DRONES[id].variantOf ?? id;

export const hasStrike = (ids) => Array.isArray(ids) && ids.some((id) => Object.hasOwn(DRONES, id) && !isSpotter(id));
export const isDefaultMix = (mix) => mix.length === DEFAULT_MIX.length && mix.every((id, i) => id === DEFAULT_MIX[i]);

// A mix made safe to keep: known types only, once each, in catalogue order, with at least one that strikes. A save is untrusted.
export function cleanMix(ids) {
  if (!hasStrike(ids)) return DEFAULT_MIX;
  const want = new Set(ids);
  return Object.keys(DRONES).filter((id) => want.has(id));
}

export const MAX_PER_TYPE = 30; // of one drone type in a wave, as in the sandbox

// Exact numbers of each drone for every wave, made safe to keep: known types in catalogue order, whole numbers from 1 to
// MAX_PER_TYPE, and at least one that strikes. Anything else is null: the waves keep their own sizes. A save is untrusted.
export function cleanCounts(counts) {
  if (!counts || typeof counts !== 'object' || Array.isArray(counts)) return null;
  const kept = Object.keys(DRONES).filter((id) => Object.hasOwn(counts, id) && Number.isFinite(counts[id]) && counts[id] >= 1);
  return hasStrike(kept) ? Object.fromEntries(kept.map((id) => [id, Math.min(Math.round(counts[id]), MAX_PER_TYPE)])) : null;
}

// How well a drone type is flown. `steps` counts like waves of the enemy adapting (ADAPT): a novice flies as the enemy did four waves
// before the figures, an expert four waves on. `height` is the part of its height band it keeps to: an expert flies low, where
// ground and buildings hide it, and a novice high. Game rules, not measured figures.
export const SKILLS = {
  novice: { name: 'Novice', steps: -4, height: [0.6, 1] },
  trained: { name: 'Trained', steps: 0, height: [0, 1] },
  expert: { name: 'Expert', steps: 4, height: [0, 0.4] },
};

// The skill chosen for each drone type, made safe to keep: known types at novice or expert. Trained is the default, and is left out.
export function cleanSkill(skill) {
  if (!skill || typeof skill !== 'object' || Array.isArray(skill)) return {};
  return Object.fromEntries(Object.keys(DRONES).filter((id) => Object.hasOwn(skill, id) && ['novice', 'expert'].includes(skill[id])).map((id) => [id, skill[id]]));
}

// How this drone flies in a wave, at a skill: how easy it is to hit (1 is easy), how well it resists jamming, and where in its
// height band it keeps. A drone no jammer can touch stays so at any skill.
export function flown(def, wave, level) {
  const skill = SKILLS[level] ?? SKILLS.trained;
  const k = Math.max(wave - 1, 0) * (def.adapt ?? 1) + skill.steps;
  const evade = Math.min(1, Math.max(Math.min(ADAPT.evadeFloor, def.evade), def.evade * (1 - ADAPT.evadePerWave * k)));
  const jamResist = k < 0 && def.jamResist < 1
    ? Math.max(0, def.jamResist + ADAPT.jamResistPerWave * k)
    : Math.max(def.jamResist, Math.min(ADAPT.jamResistCap, def.jamResist + ADAPT.jamResistPerWave * k));
  return { evade, jamResist, height: skill.height };
}

// The drones that fill each of the four slots.
export function slotsFor(mix) {
  const of = (type) => mix.filter((id) => typeOf(id) === type);
  const strikes = mix.filter((id) => !isSpotter(id));
  const fill = (type) => (of(type).length ? of(type) : strikes);
  return { fpv: fill('fpv'), fw: fill('fw'), fo: fill('fo'), spotter: of('spotter') };
}

// ---- the commands that set the attack (w is the simulation's world). Each is locked once the first wave starts ----

// Which drone types the waves send. Like the laydown, it is locked once the first wave starts. Returns why not, or null.
export function setAttack(w, ids) {
  if (designLocked(w)) return 'The attack is locked once the first wave starts';
  if (!hasStrike(ids)) return 'Tick at least one drone that strikes: spotters alone attack nothing';
  w.state.attack = cleanMix(ids);
  w.state.attackCounts = null; // ticking types is how the waves of their own size are chosen
  return null;
}

// Exact numbers of each drone, sent by every wave ({ type: how many }), or null for waves of their own size. Returns why not, or null.
export function setAttackCounts(w, counts) {
  if (designLocked(w)) return 'The attack is locked once the first wave starts';
  const clean = counts == null ? null : cleanCounts(counts);
  if (counts != null && !clean) return 'Give at least one drone that strikes: spotters alone attack nothing';
  w.state.attackCounts = clean;
  if (clean) w.state.attack = cleanMix(Object.keys(clean)); // what an unnamed track is judged to be follows the drones that come
  return null;
}

// How well one drone type is flown: 'novice', 'trained' or 'expert' (SKILLS). Returns why not, or null.
export function setAttackSkill(w, type, level) {
  if (designLocked(w)) return 'The attack is locked once the first wave starts';
  if (!Object.hasOwn(DRONES, type) || !Object.hasOwn(SKILLS, level)) return 'That is not a drone type and skill the game knows';
  w.state.attackSkill = cleanSkill({ ...w.state.attackSkill, [type]: level });
  return null;
}
