import { beforeAll, describe, expect, it } from 'vitest';
import { Vector3 } from 'three';
import { STRUCTURES, WORLD, resetAllFigures } from '../src/sim/config/index.js';
import { PROJECTILE_SPEEDS, kmhToMps, mphToMps } from '../src/sim/config/projectile-speeds.js';
import { updateMissiles } from '../src/sim/effectors.js';
import { createSimulation } from '../src/sim/simulation.js';
import { u } from '../src/sim/units.js';
import { setUp } from './support/scenarios.js';

beforeAll(() => {
  resetAllFigures();
  setUp(createSimulation(), { seed: 'projectile-speed', laydown: [] });
});

const EXPECTED = { missile_skysabre: 1028.192, missile_l: 1361.2,
  missile_hvm: 1361.2, missile_rr: 510.45, missile_s: 277.77777778,
  missile: 150, interceptor: 77.77777778, interceptor_p1: 86.11111111,
  interceptor_s: 25, interceptor_l: 78 };

describe('the public speed references used by the simulation', () => {
  it('converts units without confusing km/h, mph and m/s', () => {
    expect(kmhToMps(360)).toBe(100);
    expect(mphToMps(1)).toBeCloseTo(0.44704, 8);
    expect(Object.keys(PROJECTILE_SPEEDS).sort()).toEqual(Object.keys(EXPECTED).sort());
    const roster = Object.values(STRUCTURES).filter(d => ['missile', 'interceptor'].includes(d.kind)).map(d => d.id);
    expect(roster.sort()).toEqual(Object.keys(EXPECTED).sort());
    for (const [id, mps] of Object.entries(EXPECTED)) {
      expect(STRUCTURES[id].missileSpeed, id).toBeCloseTo(mps, 6);
      expect(STRUCTURES[id].ref.basis, id).toContain(PROJECTILE_SPEEDS[id].basis);
      expect(STRUCTURES[id].ref.sources, id).toEqual(expect.arrayContaining(PROJECTILE_SPEEDS[id].sources));
      expect(STRUCTURES[id].ref.basis, id).not.toMatch(/held at 400|cannot jump past/);
    }
    expect(PROJECTILE_SPEEDS.missile.quality).toBe('assumption');
    expect(PROJECTILE_SPEEDS.interceptor_l.quality).toBe('assumption');
    expect(PROJECTILE_SPEEDS.missile_l.quality).toBe('family-reference');
  });

  it.each(Object.keys(EXPECTED))('%s travels its configured metres per simulation second on a settled straight path', id => {
    const def = STRUCTURES[id];
    const target = { pos: new Vector3(u(100000), u(1000), 0), def: { speed: 0 }, dead: false };
    const round = { def, pos: new Vector3(0, u(1000), 0), vel: new Vector3(u(def.missileSpeed), 0, 0), target, life: 100 };
    const w = { missiles: [round], drones: [target], emit() {} };
    for (let step = 0; step < 20; step++) updateMissiles(w, 0.05);
    expect(w.missiles).toHaveLength(1);
    expect(round.pos.x * WORLD.metresPerUnit).toBeCloseTo(EXPECTED[id], 6);
    expect(round.vel.length() * WORLD.metresPerUnit).toBeCloseTo(EXPECTED[id], 6);
  });
});

describe('fast missiles and swept collision checks', () => {
  // A two-metre test envelope deliberately puts BOTH endpoints outside it.
  it.each(['missile_skysabre', 'missile_l', 'missile_hvm', 'missile_rr'])('%s cannot skip a target between fixed steps', id => {
    const def = { ...STRUCTURES[id], pk: 0, fuze: 2, beamRider: false };
    const distance = def.missileSpeed * 0.025;
    const target = { pos: new Vector3(u(distance), u(1000), 0), def: { speed: 0 }, dead: false };
    const round = { def, pos: new Vector3(0, u(1000), 0), vel: new Vector3(u(def.missileSpeed), 0, 0), target, life: 20 };
    const events = [];
    const w = { missiles: [round], drones: [target], emit: (name, event) => events.push({ name, ...event }) };
    updateMissiles(w, 0.05);
    expect(w.missiles).toHaveLength(0);
    expect(events).toHaveLength(1);
    expect(events[0].pos.distanceTo(target.pos)).toBeLessThan(1e-7);
  });

  it('does not report a hit merely because a fast missile passes the target along one axis', () => {
    const def = { ...STRUCTURES.missile_l, pk: 0, fuze: 2 };
    const target = { pos: new Vector3(u(30), u(1000), u(100)), def: { speed: 0 }, dead: false };
    const round = { def, pos: new Vector3(0, u(1000), 0), vel: new Vector3(u(def.missileSpeed), 0, 0), target, life: 20 };
    const w = { missiles: [round], drones: [target], emit() { throw new Error('False hit'); } };
    updateMissiles(w, 0.05);
    expect(w.missiles).toHaveLength(1);
  });
});
