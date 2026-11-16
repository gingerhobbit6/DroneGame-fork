// Small and medium sensors and jammers can stand on a roof, which lifts them over the buildings round them. Nothing else can.
// And the placing preview: the ground round the cursor in green and red squares, on the roofs too.

import { beforeEach, describe, expect, it } from 'vitest';
import { Color, Matrix4, Ray, Scene, Vector3 } from 'three';
import { STRUCTURES, WORLD } from '../src/sim/config/index.js';
import { decodePack } from '../src/api/pack-store.js';
import { createSimulation } from '../src/sim/simulation.js';
import { terrainState } from '../src/sim/terrain.js';
import { canRoof, hereU, roofM, roofOn, u } from '../src/sim/units.js';
import { worldId } from '../src/sim/world-pack.js';
import { groundHit } from '../src/render/placement.js';
import { SIDE, createPlacingView, squareFor } from '../src/render/placing-view.js';
import { heightAt } from '../src/ui/ToolPicker.jsx';
import { CENTRE, COURTYARD, encodeOutlines, encodePack } from './support/fixture-pack.js';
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

  it('adds the roof and the mast up for the read-out at the cursor', () => {
    const spot = { x: ROOF[0] / M, z: ROOF[1] / M }, open = { x: spot.x + 200, z: spot.z };
    expect(heightAt(STRUCTURES.camera, spot)).toBe('Antenna 21 m above the street: a 6 m roof and its 15 m mast');
    expect(heightAt(STRUCTURES.camera, open)).toBe('Antenna 15 m above the ground, on its mast');
    expect(heightAt(STRUCTURES.missile, spot)).toBe('Stands on the ground');
  });
});

// The fixture pack's first building, 40 m by 30 m and 9 m tall round a 20 m by 10 m courtyard, at -1000, 1000.
describe('on a real map with true outlines', () => {
  const X = -1000, Z = 1000;
  const deploy = async () => {
    const { pack } = await decodePack(await encodePack({ outlines: encodeOutlines([COURTYARD, null]) }));
    sim.registerPack(pack);
    expect(sim.commands.deploy('1', worldId(pack.hash, CENTRE.east, CENTRE.north))).toBeNull();
    return terrainState.data;
  };
  const back = () => { sim.commands.reset('clear'); sim.commands.deploy('1', '1'); };

  it('a sensor stands on the wing at the building\'s own height, on the ground in its courtyard, and nowhere in the metre beside a wall', async () => {
    const data = await deploy(), camera = STRUCTURES.camera;
    expect(data.roofAt(X + 15, Z)).toBe(9);
    expect(data.roofAt(X, Z)).toBe(0); // the courtyard
    expect(data.roofAt(X + 20.5, Z)).toBe(0); // outside, within a metre of the wall
    expect(sim.spotProblem((X + 15) / M, Z / M, camera)).toBeNull();
    expect(sim.spotProblem(X / M, Z / M, camera)).toBeNull();
    expect(sim.spotProblem((X + 20.5) / M, Z / M, camera)).toMatch(/Too close to a wall/);
    expect(sim.spotProblem((X + 15) / M, Z / M, STRUCTURES.missile)).toMatch(/There is a building here/);
    expect(sim.spotProblem(X / M, Z / M, STRUCTURES.missile)).toBeNull(); // a launcher fits in the courtyard
    expect(sim.commands.place('camera', (X + 15) / M, Z / M)).toBeNull();
    expect(aboveGround(sim.structures[0])).toBeCloseTo(9);
    expect(sim.spotProblem((X + 15) / M, (Z + 3) / M, camera)).toMatch(/Too close to another structure/);
    expect(sim.whyNot((X + 15) / M, Z / M, STRUCTURES.missile)).toMatch(/There is a building here/);
    back();
  });

  it('the placing squares are green where it can stand and red where it cannot, drawn up on the roof over a building', async () => {
    const data = await deploy(), scene = new Scene();
    const colours = (def) => {
      const view = createPlacingView({ scene, problemAt: (x, z) => sim.spotProblem(x, z, def) });
      view.update({ x: X / M, z: Z / M }, 100, 'a'); // 100 m away: 2 m squares, the patch 192 m across
      const m4 = new Matrix4(), p = new Vector3(), c = new Color();
      const near = (xm, zm) => {
        let best = 0, bd = Infinity;
        for (let n = 0; n < SIDE * SIDE; n++) {
          p.setFromMatrixPosition((view.mesh.getMatrixAt(n, m4), m4));
          const d = Math.hypot(p.x * M - xm, p.z * M - zm);
          if (d < bd) { bd = d; best = n; }
        }
        p.setFromMatrixPosition((view.mesh.getMatrixAt(best, m4), m4));
        view.mesh.getColorAt(best, c);
        return { green: c.g > c.r, up: p.y * M - data.groundAt(xm, zm) };
      };
      return { view, near };
    };
    const camera = colours(STRUCTURES.camera), missile = colours(STRUCTURES.missile);
    expect(camera.view.mesh.visible).toBe(true);
    expect(camera.near(X + 15, Z)).toMatchObject({ green: true }); // the wing's roof
    expect(camera.near(X + 15, Z).up).toBeGreaterThan(9);
    expect(missile.near(X + 15, Z).green).toBe(false);
    expect(missile.near(X + 15, Z).up).toBeGreaterThan(9); // red, and still up on the roof where it can be seen
    expect(missile.near(X, Z)).toMatchObject({ green: true }); // the courtyard
    expect(missile.near(X, Z).up).toBeLessThan(1);
    expect(missile.near(X + 60, Z).green).toBe(true); // the street
    camera.view.update(null, 100, 'a');
    expect(camera.view.mesh.visible).toBe(false);
    back();
  });

  it('the squares are 2 m close up and grow as the camera pulls back, and a patch is not asked for again until something changes', () => {
    expect([100, 500, 1000, 3000, 20000].map(squareFor)).toEqual([2, 3, 7, 20, 25]);
    let asked = 0;
    const view = createPlacingView({ scene: new Scene(), problemAt: () => { asked++; return null; } });
    view.update({ x: 10, z: 10 }, 100, 'a', 0);
    expect(asked).toBe(SIDE * SIDE);
    view.update({ x: 10.01, z: 10 }, 100, 'a', 50); // the same squares
    expect(asked).toBe(SIDE * SIDE);
    view.update({ x: 30, z: 10 }, 100, 'a', 100); // moved, but too soon after the last patch
    expect(asked).toBe(SIDE * SIDE);
    view.update({ x: 30, z: 10 }, 100, 'a', 700);
    expect(asked).toBe(2 * SIDE * SIDE);
    view.update({ x: 30, z: 10 }, 100, 'b', 900); // a system was placed
    expect(asked).toBe(3 * SIDE * SIDE);
  });
});
