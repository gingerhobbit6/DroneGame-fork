// Cross-feature regressions for the fork's patrols, roofs and grouped damage with named mounting positions.
import { beforeEach, describe, expect, it } from 'vitest';
import { createSimulation } from '../src/sim/simulation.js';
import { ECONOMY, PATROL, WORLD, mountLoadoutProblem } from '../src/sim/config/index.js';
import { savedMountProblem } from '../src/sim/vehicle-loadouts.js';
import { removeStructure } from '../src/sim/laydown.js';
import { hitStructure } from '../src/sim/targeting.js';
import { terrainState } from '../src/sim/terrain.js';

let sim;
const PAIR = [{ slot: 'primary', system: 'jammer' }, { slot: 'sensor_front', system: 'rf_s' }];
beforeEach(() => { sim = createSimulation(); sim.state.started = true; });

describe('Freddie fork and named carrier compatibility', () => {
  it('imports legacy riders into valid slots with matching prices and saves them again', () => {
    const record = (id, x, extra = {}) => ({ id, x, z: 0, vehicle: 'hilux', uplink: null, cellBand: 'B8', jam: null, ...extra });
    const spec = { structures: [record('camera', 25), record('radar_s', 25.06, { rider: true, settings: { panels: 3, mount: 3 } })],
      fusionUplinks: [], fusionCell: 'B8' };
    expect(sim.commands.loadLaydown(spec, '1')).toBeNull();
    const saved = sim.currentLaydown(), radar = saved.structures.find(s => s.id === 'radar_s');
    expect(radar.mountSlot).toBe('sensor_front');
    expect(radar.settings.panels).toBe(1);
    const mounts = saved.structures.map(s => ({ slot: s.mountSlot, system: s.id, settings: s.settings }));
    expect(mountLoadoutProblem('hilux', mounts)).toBeNull();
    expect(savedMountProblem({ state: {}, structures: [] }, saved)).toBeNull();
    const equipmentCost = sim.structures.reduce((sum, s) => sum + s.def.cost, 0);
    expect(sim.ledger.capex).toBe(equipmentCost);
    expect(sim.state.budget).toBe(ECONOMY.budget - equipmentCost);
    expect(sim.commands.loadLaydown(saved, '1')).toBeNull();
    expect(sim.currentLaydown()).toEqual(saved);
  });

  it('shares a destructive strike only across modules belonging to the hit carrier', () => {
    expect(sim.commands.placeVehicle('hilux', 25, 0, PAIR)).toBeNull();
    expect(sim.commands.placeVehicle('hilux', -25, 0, [{ slot: 'primary', system: 'rf_s' }])).toBeNull();
    const [target, companion, independent] = sim.structures;
    target.health = .01;
    const drone = sim.spawnDrone('fpv', 0, { jitter: 0, altFrac: .5 });
    drone.pos.copy(target.pos);
    hitStructure({ ...sim, emit() {} }, drone, target);
    expect(sim.structures).toEqual([independent]);
    expect(companion.health).toBeLessThanOrEqual(0);
    expect(independent.health).toBe(independent.def.health);
  });

  it('allows a fixed sensor on a roof while refusing a complete vehicle there', () => {
    const world = terrainState.data, index = world.cellOf(500, 0), previous = world.bldg[index];
    world.bldg[index] = 10;
    try {
      expect(sim.commands.placeVehicle('hilux', 25, 0, PAIR)).toMatch(/building/);
      expect(sim.structures).toHaveLength(0);
      expect(sim.commands.place('camera', 25, 0)).toBeNull();
      expect(sim.structures[0].pos.y * WORLD.metresPerUnit).toBeCloseTo(world.groundAt(500, 0) + 10);
    } finally { world.bldg[index] = previous; }
  });

  it('returns a mounted patrol to walking speed after its last carrier is lost', () => {
    expect(sim.commands.setPatrol([[10, 10], [30, 10]], [{ vehicle: 'hilux', mounts: PAIR, gap: 0 }],
      { type: 'mounted', formation: 'file', spacing: 40, width: 200 })).toBeNull();
    const patrol = sim.getPatrol();
    for (const { s } of patrol.escorts) removeStructure({ ...sim, patrol, emit() {} }, s);
    sim.state.wave = 1;
    sim.step(1);
    expect(patrol.dist * WORLD.metresPerUnit).toBeCloseTo(PATROL.foot.walkSpeed);
    expect(sim.structures).toHaveLength(0);
  });

  it('keeps a soldier’s tuned equipment through a save and run rebuild', () => {
    expect(sim.commands.setPatrol([[10, 10], [30, 10]], [{ vehicle: 'foot', system: 'gun_shotgun', gap: 0, soldier: 0 }])).toBeNull();
    expect(sim.commands.configureUnit(sim.structures[0], 'reload', 1.3)).toBeNull();
    const saved = structuredClone(sim.currentLaydown());
    expect(saved.patrolColumn[0].settings).toEqual([{ reload: 1.3 }]);
    expect(sim.commands.loadLaydown(saved, '1')).toBeNull();
    expect(sim.structures[0].def.cooldown).toBe(1.3);
    sim.state.warnedWire = true; sim.commands.startWave();
    expect(sim.structures[0].def.cooldown).toBe(1.3);
  });
});
