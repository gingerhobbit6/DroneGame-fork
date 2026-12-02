// The demo's one switch: simple, or everything. The choice is kept in this browser as a convenience, and the page copes with no storage.
// Also what the demo offers, which the dev panel sets: the system behind each "Add to your defence" card, and the drones it can launch.

import { createContext, useContext } from 'react';
import { DRONES, STRUCTURES, TOOLBAR, firstClass } from '../sim/config/index.js';
import { DEMO_ATTACK } from './representative-attack.js';

export const ADVANCED_KEY = 'bombadil-demo.advanced';
export const SETTINGS_KEY = 'bombadil-demo.settings';

export const DemoContext = createContext({ advanced: false, setAdvanced: () => {} });
export const useDemo = () => useContext(DemoContext);

export function readAdvanced(storage) {
  try { return storage?.getItem(ADVANCED_KEY) === '1'; } catch { return false; }
}
export function saveAdvanced(storage, on) {
  try { if (on) storage?.setItem(ADVANCED_KEY, '1'); else storage?.removeItem(ADVANCED_KEY); } catch { /* blocked storage only loses the convenience */ }
}

// Every kind of system, in the words of someone who has never heard of a SAPIENT node, in the order the cards show.
// kind: its row in TOOLBAR.
export const KIT_WORDS = [
  { kind: 'radar', name: 'Radar', line: 'Sees drones from far away' },
  { kind: 'camera', name: 'Camera', line: 'Shows what a drone is, close in' },
  { kind: 'rf', name: 'RF detector', line: 'Hears the radio link between a drone and its pilot' },
  { kind: 'acoustic', name: 'Microphone', line: 'Hears drones that make no radio signal' },
  { kind: 'jammer', name: 'Jammer', line: 'Cuts the radio link of piloted drones' },
  { kind: 'interceptor', name: 'Interceptor', line: 'A drone that hunts and rams drones' },
  { kind: 'missile', name: 'Missile', line: 'Shoots down bigger, faster drones' },
  { kind: 'gun', name: 'Gun', line: 'Shoots down drones close in' },
  { kind: 'laser', name: 'Laser', line: 'Burns drones out of the sky, close in' },
];
const OFFERED = ['radar', 'camera', 'rf', 'jammer', 'interceptor']; // the cards a first-time player sees, each the standard system of its kind
const rowOf = (kind) => TOOLBAR.find((g) => g.kind === kind);

export const DEFAULT_SETTINGS = Object.freeze({
  cards: Object.fromEntries(OFFERED.map((kind) => [kind, [firstClass(rowOf(kind))]])), // kind: the systems it has cards for, up to MAX_PER_KIND. Left out: none
  drones: DEMO_ATTACK, // the drone types the attack panel can launch
  starter: false, // each map opens blank; true puts its ready-made defence on it
  soldiers: [4, 8, 20], // the groups of soldiers Add to your defence offers, a card each. They stand in the open
});

export const SOLDIER_GROUPS = [4, 8, 20];

export const MAX_PER_KIND = 3; // cards of one kind of system, such as two radars

// Settings made safe to use: known systems of their own kind, each once, at most MAX_PER_KIND a kind, and known drones in catalogue
// order. A save is untrusted. An older save gave one system a kind, as a string: it reads as a list of one.
export function cleanSettings(raw) {
  const cards = {}, drones = new Set(Array.isArray(raw?.drones) ? raw.drones : DEFAULT_SETTINGS.drones);
  for (const { kind } of KIT_WORDS) {
    const given = raw?.cards ? raw.cards[kind] : DEFAULT_SETTINGS.cards[kind];
    const ids = [...new Set((Array.isArray(given) ? given : [given]).filter((id) => typeof id === 'string' && rowOf(kind)?.classes.includes(id) && STRUCTURES[id]))];
    if (ids.length) cards[kind] = ids.slice(0, MAX_PER_KIND);
  }
  const soldiers = Array.isArray(raw?.soldiers) ? raw.soldiers : DEFAULT_SETTINGS.soldiers;
  return {
    cards, drones: Object.keys(DRONES).filter((id) => drones.has(id)), starter: raw?.starter === true,
    soldiers: SOLDIER_GROUPS.filter((n) => soldiers.includes(n)),
  };
}

const cache = new WeakMap(), NO_STORAGE = {};
export function demoSettings(storage) {
  const key = storage ?? NO_STORAGE;
  if (!cache.has(key)) {
    let raw = null;
    try { raw = JSON.parse(storage?.getItem(SETTINGS_KEY) ?? 'null'); } catch { /* blocked or broken: the defaults */ }
    cache.set(key, cleanSettings(raw ?? DEFAULT_SETTINGS));
  }
  return cache.get(key);
}
export function setDemoSettings(storage, next) {
  const clean = cleanSettings(next);
  cache.set(storage ?? NO_STORAGE, clean);
  try { storage?.setItem(SETTINGS_KEY, JSON.stringify(clean)); } catch { /* the settings last until the page closes */ }
  return clean;
}

// The cards "Add to your defence" shows, a kind's together: [{ kind, name, line, id, key, of }]. key is unique on the page: the kind for
// its first card, then kind-2 and kind-3. of: how many cards the kind has.
export const kitCards = (settings) => KIT_WORDS.flatMap((w) => (settings.cards[w.kind] ?? []).map((id, i, all) => ({ ...w, id, key: i ? `${w.kind}-${i + 1}` : w.kind, of: all.length })));
