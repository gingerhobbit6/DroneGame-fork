// The demo's ready-made defences (demo-maps/*.laydown.json, written by tools/demo-laydowns.mjs or placed by hand and saved from the
// game) must be files openLaydown accepts, and demo-seeds.json must describe them.

import { readdirSync, readFileSync, existsSync } from 'node:fs';
import { join } from 'node:path';
import { describe, expect, it } from 'vitest';
import { readable } from '../src/ui/dock/open-laydown.js';
import { parseWorldId } from '../src/sim/world-pack.js';
import { STRUCTURES } from '../src/sim/config/index.js';

const DIR = join(import.meta.dirname, '..', 'demo-maps');
const MAPS = readdirSync(DIR).filter((f) => f.endsWith('.sgmap')).map((f) => f.replace(/\.sgmap$/, '')); // every map the demo offers
const read = (file) => JSON.parse(readFileSync(join(DIR, file), 'utf8'));
const laydowns = readdirSync(DIR).filter((f) => f.endsWith('.laydown.json'));
const specOf = (file) => { const saved = read(file); return saved.spec || saved; }; // a saved laydown, or a bare spec, as openLaydown reads either

describe('demo laydowns', () => {
  it.each(MAPS)('%s has a generated laydown', (map) => {
    expect(existsSync(join(DIR, `${map}.auto.laydown.json`))).toBe(true);
  });

  it.each(laydowns)('%s is a laydown the game can open', (file) => {
    const spec = specOf(file);
    expect(readable(spec)).toBe(true); // hand-made ones are free in what they hold: only the game's own check applies
    expect(spec.structures.length).toBeGreaterThan(0);
  });

  it.each(laydowns.filter((f) => f.endsWith('.auto.laydown.json')))('%s is a wired starter kit with room left to add', (file) => {
    const spec = specOf(file);
    expect(spec.structures.length).toBeGreaterThanOrEqual(4);
    expect(spec.structures.length).toBeLessThanOrEqual(8);
    expect(spec.fusionUplinks.length).toBeGreaterThan(0); // wired, so the first wave has something to hear
    expect(spec.structures.filter((s) => STRUCTURES[s.id].kind !== 'jammer').every((s) => s.uplink)).toBe(true); // a jammer is not on the network
    const kinds = new Set(spec.structures.map((s) => STRUCTURES[s.id].kind));
    for (const kind of ['radar', 'camera', 'jammer', 'interceptor']) expect(kinds.has(kind)).toBe(true);
  });

  it.each(laydowns.filter((f) => f.endsWith('.auto.laydown.json')))('%s names a real map world', (file) => {
    const saved = read(file);
    expect(parseWorldId(saved.world)).not.toBeNull();
  });

  it('demo-seeds.json gives each map a seed, the waves survived and the best extra', () => {
    const seeds = read('demo-seeds.json');
    for (const map of MAPS) {
      const row = seeds[map];
      expect(row, map).toBeDefined();
      expect(typeof row.seed).toBe('string');
      expect(row.wavesSurvived).toBeGreaterThanOrEqual(2);
      expect(row.wavesSurvived).toBeLessThanOrEqual(5); // holds about three waves, not for ever
      expect(['radar', 'camera', 'jammer', 'interceptor']).toContain(row.bestExtra.kind);
      expect(STRUCTURES[row.bestExtra.id]).toBeDefined();
      expect(row.bestExtra.wavesSurvived).toBeGreaterThanOrEqual(row.wavesSurvived);
      expect(read(`${map}.auto.laydown.json`).seed).toBe(row.seed);
      expect(read(`${map}.auto.laydown.json`).world).toBe(row.world);
    }
  });
});
