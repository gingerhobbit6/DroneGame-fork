import { Box3, Vector3 } from 'three';
import { beforeAll, describe, expect, it } from 'vitest';
import { PATROL_VEHICLES, SYSTEM_UNIT_M, carries } from '../src/sim/config/index.js';
import { createSimulation } from '../src/sim/simulation.js';
import { columnProblem } from '../src/sim/patrol.js';
import { VEHICLES } from '../src/render/vehicle-models.js';
import { vehiclePaintOf } from '../src/render/paint.js';
import { kit } from '../src/render/drone-models.js';
import { systemMats } from '../src/render/system-parts.js';
import { setUp } from './support/scenarios.js';

const ADDED = ['boxer', 'mansv', 'landrover', 'jackal', 'foxhound', 'van', 'lorry'];
let sim;
beforeAll(() => { sim = createSimulation(); setUp(sim, { seed: '1', laydown: [] }); });

describe('additional carriers in the game', () => {
  it.each(ADDED)('%s can carry a sensor, retain its saved identity and has a bounded fallback', vehicle => {
    expect(carries(vehicle, 'rf')).toBe(true);
    expect(columnProblem([{ vehicle, system: 'rf', gap: 0 }])).toBeNull();
    const k = kit(), mount = VEHICLES[vehicle](k), mats = systemMats({ id: 'rf', vehicle });
    const body = k.finish(mats), size = new Box3().setFromObject(body).getSize(new Vector3()).multiplyScalar(SYSTEM_UNIT_M);
    expect(mount.roof).toBeGreaterThan(0);
    expect(Number.isFinite(mount.z)).toBe(true);
    expect(size.x).toBeGreaterThan(1.5); expect(size.x).toBeLessThan(3.5);
    expect(size.z).toBeGreaterThan(4); expect(size.z).toBeLessThan(10);
    let triangles = 0;
    body.traverse(object => {
      if (!object.isMesh) return;
      triangles += (object.geometry.index?.count ?? object.geometry.attributes.position.count) / 3;
      object.geometry.dispose();
    });
    expect(triangles).toBeLessThan(2500);
    Object.values(mats).forEach(material => material.dispose());
    const spec = { structures: [{ id: 'rf', x: 30, z: 0, uplink: null, cellBand: 'B8', jam: null, vehicle }], fusionUplinks: [], fusionCell: 'B8' };
    expect(sim.commands.loadLaydown(spec, '1')).toBeNull();
    expect(sim.currentLaydown().structures[0].vehicle).toBe(vehicle);
  });

  it('keeps one capacity contract for placement and patrols, including surveillance conversions', () => {
    expect(Object.keys(PATROL_VEHICLES)).toHaveLength(10);
    expect(Object.keys(VEHICLES).sort()).toEqual(Object.keys(PATROL_VEHICLES).sort());
    for (const vehicle of ['van', 'lorry']) {
      for (const system of ['rf', 'jammer', 'interceptor']) expect(carries(vehicle, system)).toBe(true);
      for (const system of ['gun_hmg', 'missile_s']) {
        expect(carries(vehicle, system)).toBe(false);
        expect(columnProblem([{ vehicle, system, gap: 0 }])).toMatch(/cannot carry/);
      }
      expect(vehiclePaintOf({ id: 'rf', vehicle })).toBe(PATROL_VEHICLES[vehicle].paint);
    }
    expect(carries('mule', 'radar_giraffe')).toBe(false);
    expect(carries('boxer', 'radar_giraffe')).toBe(true);
  });

  it('faces each moving hull along its route, including turns and the return leg', () => {
    setUp(sim, { seed: '1', laydown: [] });
    expect(sim.commands.setPatrol([[10, 10], [30, 10], [30, 30]], [{ vehicle: 'boxer', system: 'rf', gap: 0 }])).toBeNull();
    const patrol = sim.getPatrol(), hull = patrol.escorts[0].s;
    expect(hull.heading).toBeCloseTo(Math.PI / 2);
    expect(hull.wheelTravelMetres).toBe(0);
    hull.aim = -0.5;
    sim.state.sandbox = true; patrol.phase = 'out'; patrol.dist = 25;
    sim.run(1);
    expect(hull.heading).toBeCloseTo(0);
    const travelled = hull.wheelTravelMetres;
    expect(travelled).toBeGreaterThan(0);
    patrol.phase = 'back'; patrol.dir = -1;
    sim.run(1);
    expect(Math.abs(hull.heading)).toBeCloseTo(Math.PI);
    expect(hull.wheelTravelMetres).toBeGreaterThan(travelled);
    expect(hull.aim).not.toBe(hull.heading);
  });
});
