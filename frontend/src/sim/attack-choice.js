// The player's choice of attack: which drones the waves send, how many, and how well each is flown. Like the laydown, it is
// locked once the first wave starts. Each returns why not, or null.

import { DRONES } from './config/index.js';
import { SKILLS, cleanCounts, cleanMix, cleanSkill, hasStrike } from './attack-mix.js';
import { designLocked } from './lock.js';

const LOCKED = 'The attack is locked once the first wave starts';

// Which drone types the waves send.
export function setAttack(w, ids) {
  if (designLocked(w)) return LOCKED;
  if (!hasStrike(ids)) return 'Tick at least one drone that strikes: spotters alone attack nothing';
  w.state.attack = cleanMix(ids);
  w.state.attackCounts = null; // ticking types is how the waves of their own size are chosen
  return null;
}

// Exact numbers of each drone, sent by every wave ({ type: how many }), or null for waves of their own size.
export function setAttackCounts(w, counts) {
  if (designLocked(w)) return LOCKED;
  const clean = counts == null ? null : cleanCounts(counts);
  if (counts != null && !clean) return 'Give at least one drone that strikes: spotters alone attack nothing';
  w.state.attackCounts = clean;
  if (clean) w.state.attack = cleanMix(Object.keys(clean)); // what an unnamed track is judged to be follows the drones that come
  return null;
}

// How well one drone type is flown: 'novice', 'trained' or 'expert' (attack-mix.js SKILLS).
export function setAttackSkill(w, type, level) {
  if (designLocked(w)) return LOCKED;
  if (!Object.hasOwn(DRONES, type) || !Object.hasOwn(SKILLS, level)) return 'That is not a drone type and skill the game knows';
  w.state.attackSkill = cleanSkill({ ...w.state.attackSkill, [type]: level });
  return null;
}
