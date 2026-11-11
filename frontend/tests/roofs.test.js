// Small and medium sensors and jammers can stand on a roof, which lifts them over the buildings round them. Nothing else can.

import { beforeEach, describe, expect, it } from 'vitest';
import { Ray, Vector3 } from 'three';
import { STRUCTURES, WORLD } from '../src/sim/config/index.js';
import { createSimulation } from '../src/sim/simulation.js';
import { terrainState } from '../src/sim/terrain.js';
import { canRoof, hereU, roofM, roofOn, u } from '../src/sim/units.js';
import { groundHit } from '../src/render/placement.js';
import { setUp } from './support/scenarios.js';

const sim = createSimulation();
const M = WORLD.metresPerUnit;
const ROOF = [-1479, 754], HEIGHT = 6; // metres: a building on terrain 1, and how tall the grid says it is
const at = ([xm, zm]) => [xm / M, zm / M];
const aboveGround = (s) => (s.pos.y - hereU(s.pos.x, s.pos.z)) * M;

beforeEach(() => setUp(sim, { seed: '1', laydown: [] }));

describe('standing on a roof', () => {
  it('is for small and medium sensors and jammers only', () => {
    for (const id of ['radar_s', 'radar', 'radar_a400', 'rf_s', 'rf', 'camera_s', 'camera', 'acoustic', 'jammer_s', 'jammer', 'jammer_jupiter']) expect(canRoof(STRUCTURES[id]), id).toBe(true);
    for (const id of ['radar_l', 'rf_l', 'camera_l', 'jammer_l', 'interceptor', 'missile', 'missile_l', 'laser', 'gun_hmg']) expect(canRoof(STRUCTURES[id]), id).toBe(false);
    expect(canRoof({ ...STRUCTURES.camera, vehicle: 'pickup' })).toBe(false); // one on a vehicle stays on the road
  });

  it('puts one on top of the building, and refuses the rest with the reason', () => {
    expect(terrainState.data.onBuilding(...ROOF)).toBe(true);
    expect(roofM(STRUCTURES.camera, ...ROOF)).toBe(HEIGHT);
    expect(roofM(STRUCTURES.missile, ...ROOF)).toBe(0);
    expect(roofOn(terrainState.data, STRUCTURES.camera, ROOF[0] + 4000, ROOF[1])).toBe(0); // open ground
    for (const id of ['missile', 'interceptor', 'laser', 'radar_l']) expect(sim.commands.place(id, ...at(ROOF))).toMatch(/There is a building here. Only small and medium sensors and jammers/);
    expect(sim.commands.place('camera', ...at(ROOF))).toBeNull();
    const [camera] = sim.structures;
    expect(aboveGround(camera)).toBeCloseTo(HEIGHT);
    expect(sim.commands.place('rf', ROOF[0] / M + 40, ROOF[1] / M)).toBeNull(); // and one on the ground stays on it
    expect(aboveGround(sim.structures[1])).toBeCloseTo(0);
  });

  it('keeps its roof through a save, a load and the rebuild at wave 1', () => {
    sim.commands.place('camera', ...at(ROOF));
    sim.commands.autoWire();
    const spec = sim.currentLaydown();
    setUp(sim, { seed: '1', laydown: [] });
    expect(sim.commands.loadLaydown(spec, sim.state.terrainSeed)).toBeNull();
    expect(aboveGround(sim.structures[0])).toBeCloseTo(HEIGHT);
    sim.state.warnedWire = true;
    sim.commands.startWave();
    expect(aboveGround(sim.structures[0])).toBeCloseTo(HEIGHT);
  });

  it('lets the cursor land on the roof it points at, not on the ground behind it', () => {
    const [x, z] = at(ROOF), ground = hereU(x, z), down = new Ray(new Vector3(x, ground + 50, z), new Vector3(0, -1, 0)), out = new Vector3();
    expect(groundHit(down, 1000, out).y).toBeCloseTo(ground, 1);
    const lift = (px, pz) => u(roofM(STRUCTURES.camera, px * M, pz * M));
    expect(groundHit(down, 1000, out, lift).y).toBeCloseTo(ground + u(HEIGHT), 1);
  });
});
