import { beforeEach, describe, expect, it } from 'vitest';
import { createSimulation } from '../src/sim/simulation.js';
import { carrierCounts, slotFor } from '../src/sim/config/index.js';
import { takeSnapshot } from '../src/sim/recorder.js';
import { hitStructure } from '../src/sim/targeting.js';
import { removeStructure } from '../src/sim/laydown.js';

const ROUTE = [[10, 10], [30, 10], [30, 30]];
const PAIR = [{ slot: 'primary', system: 'jammer' }, { slot: 'sensor_front', system: 'rf_s' }];
const TWO_RF = [{ slot: 'primary', system: 'rf' }, { slot: 'sensor_front', system: 'rf' }];
let sim;
beforeEach(() => { sim = createSimulation(); sim.state.started = true; });
const place = (mounts = PAIR, vehicle = 'hilux') => sim.commands.placeVehicle(vehicle, 25, 0, mounts);
const state = () => ({ budget: sim.state.budget, capex: sim.ledger.capex, ids: sim.structures.map(s => s.nodeId), laydown: sim.currentLaydown() });

describe('shared vehicle deployment', () => {
  it('creates independent equipment nodes while consuming one carrier and one of each device', () => {
    sim.commands.setPacked({ jammer: 1, rf_s: 1 }, { hilux: 1 });
    expect(place()).toBeNull();
    const [a, b] = sim.structures;
    expect(a.nodeId).not.toBe(b.nodeId);
    expect(a.def.carrierId).toBe(b.def.carrierId);
    expect(a.def.mountSlot).toBe('primary'); expect(b.def.mountSlot).toBe('sensor_front');
    expect(a.pos.equals(b.pos)).toBe(true);
    expect(carrierCounts(sim.structures)).toEqual({ hilux: 1 });
    expect(sim.commands.placeVehicle('hilux', -25, 0, [{ slot: 'primary', system: 'rf_s' }])).toMatch(/not enough/i);
    expect(sim.structures).toHaveLength(2);
  });

  it('rejects duplicate slots, incompatible devices and reserved clearance without spending or adding nodes', () => {
    expect(place()).toBeNull();
    const before = state();
    for (const mounts of [
      [PAIR[0], { slot: 'primary', system: 'rf_s' }],
      [{ slot: 'sensor_front', system: 'missile_s' }],
      [{ slot: 'primary', system: 'missile_rr' }, { slot: 'sensor_rear', system: 'rf_s' }],
      [{ slot: 'sensor_front', system: 'radar_s', settings: { panels: 2 } }],
      [],
    ]) expect(sim.commands.placeVehicle('hilux', -25, 0, mounts)).toBeTruthy();
    expect(state()).toEqual(before);
  });

  it('checks repeated equipment against stock and the vehicle quota separately', () => {
    sim.commands.setPacked({ rf: 1 }, { hilux: 1 });
    expect(place(TWO_RF)).toMatch(/not enough/i); expect(sim.structures).toHaveLength(0);
    sim.commands.setPacked({ rf: 4 }, { hilux: 1 });
    expect(place(TWO_RF)).toBeNull();
    const before = state();
    expect(sim.commands.placeVehicle('hilux', -25, 0, TWO_RF)).toMatch(/hilux vehicles/i);
    expect(state()).toEqual(before);
  });

  it('checks the combined price and total device limit before placement', () => {
    sim.state.budget = 1;
    expect(place()).toMatch(/budget/i); expect(sim.structures).toHaveLength(0);
    sim.commands.setPacked(true);
    for (let n = 0; n < 199; n++) sim.addStructure('rf', -30, n / 100);
    expect(place()).toMatch(/200 systems/); expect(sim.structures).toHaveLength(199);
  });

  it('keeps legacy vehicle placement as a separate single-slot carrier', () => {
    expect(sim.commands.place('rf', 25, 0, undefined, 'hilux')).toBeNull();
    expect(sim.commands.place('rf', -25, 0, undefined, 'hilux')).toBeNull();
    expect(new Set(sim.structures.map(s => s.def.carrierId)).size).toBe(2);
    expect(sim.structures.every(s => s.def.mountSlot === 'primary')).toBe(true);
  });
});

describe('refitting and removal', () => {
  it('loses the complete carrier after a destructive strike and ignores repeat removal', () => {
    expect(place()).toBeNull();
    const [target, companion] = sim.structures;
    const drone = sim.spawnDrone('fpv', 0, { jitter: 0, altFrac: .5 });
    drone.pos.copy(target.pos); target.health = .01;
    const world = { ...sim, emit() {} };
    hitStructure(world, drone, target);
    expect(sim.structures).toEqual([]); expect(companion.health).toBeLessThanOrEqual(0);
    expect(carrierCounts(sim.structures)).toEqual({});
    expect(sim.ledger.lost).toEqual({ jammer: 1, rf_s: 1 });
    removeStructure(world, target);
    expect(sim.structures).toEqual([]);
  });

  it('preserves retained node identity and wiring, and changes the actual fitted loadout atomically', () => {
    expect(place()).toBeNull();
    const [primary, sensor] = sim.structures;
    sim.commands.wireNode(sensor, 'cellular');
    const carrier = primary.def.carrierId;
    const replacement = [{ slot: 'primary', system: 'interceptor' }, PAIR[1]];
    expect(sim.commands.configureVehicle(carrier, replacement)).toBeNull();
    expect(sim.structures).toContain(sensor); expect(sensor.uplink).toBe('cellular');
    expect(sim.structures).not.toContain(primary);
    expect(sim.structures.map(s => s.def.id).sort()).toEqual(['interceptor', 'rf_s']);
    expect(sim.structures.every(s => s.def.carrierId === carrier)).toBe(true);
    const before = state();
    expect(sim.commands.configureVehicle(carrier, [PAIR[1], PAIR[1]])).toBeTruthy();
    expect(state()).toEqual(before);
  });

  it('does not discard existing equipment when stock or budget refuses a refit', () => {
    sim.commands.setPacked({ jammer: 1, rf_s: 1 }, { hilux: 1 });
    expect(place()).toBeNull();
    const before = state(), carrier = sim.structures[0].def.carrierId;
    expect(sim.commands.configureVehicle(carrier, [{ slot: 'primary', system: 'missile_rr' }])).toMatch(/not enough/i);
    expect(state()).toEqual(before);
    sim.commands.setPacked(false); sim.state.budget = 0;
    const low = state();
    expect(sim.commands.configureVehicle(carrier, [{ slot: 'primary', system: 'missile_rr' }])).toMatch(/budget/i);
    expect(state()).toEqual(low);
  });

  it('can remove one selected module or sell the whole carrier without double refunds', () => {
    expect(place()).toBeNull();
    const [a, b] = sim.structures, before = sim.state.budget;
    expect(sim.commands.sellUnit(a.nodeId)).toBeNull();
    expect(sim.structures).toEqual([b]); expect(carrierCounts(sim.structures)).toEqual({ hilux: 1 });
    expect(sim.state.budget).toBe(before + a.def.cost);
    expect(sim.commands.sellUnit(a.nodeId)).toMatch(/no longer/);
    sim.commands.sell(25, 0); expect(sim.structures).toHaveLength(0);
    expect(sim.state.budget).toBe(before + a.def.cost + b.def.cost);
    expect(place()).toBeNull(); sim.commands.sell(25, 0); expect(sim.structures).toHaveLength(0);
  });

  it('uses physical slot height and prevents panel/height changes beyond that support', () => {
    const mounts = [{ slot: 'sensor_front', system: 'radar_s' }];
    expect(place(mounts)).toBeNull();
    const s = sim.structures[0], slot = slotFor('hilux', 'sensor_front');
    expect(s.def.mount).toBe(slot.height); expect(s.def.panels).toBe(1);
    expect(sim.commands.configureUnit(s, 'panels', 2)).toMatch(/at most 1/);
    expect(sim.commands.configureUnit(s, 'mount', 20)).toMatch(/supports heights/);
    expect(sim.commands.configureUnit(s, 'mount', slot.height + .2)).toBeNull();
    expect(s.def.mount).toBeCloseTo(slot.height + .2);
    expect(sim.commands.configureUnit(s, 'mount', null)).toBeNull(); expect(s.def.mount).toBe(slot.height);
  });
});

describe('saved loadouts and deterministic recording', () => {
  it('round-trips physical slots, short supports and distinct carrier identities', () => {
    expect(place()).toBeNull();
    const saved = structuredClone(sim.currentLaydown());
    expect(sim.commands.loadLaydown(saved, '1')).toBeNull();
    expect(sim.currentLaydown()).toEqual(saved);
    expect(sim.structures[1].def.mount).toBe(slotFor('hilux', sim.structures[1].def.mountSlot).height);
    const frame = takeSnapshot(sim);
    expect(frame.structs.every(s => s.visual.carrierId && s.visual.mountSlot)).toBe(true);
  });

  it('rejects conflicting saved groups before clearing the current deployment', () => {
    expect(place()).toBeNull();
    for (const edit of [
      s => { s.structures[1].mountSlot = s.structures[0].mountSlot; },
      s => { s.structures[1].x += .1; },
      s => { s.structures[1].vehicle = 'boxer'; },
      s => { delete s.structures[1].mountSlot; },
      s => { s.structures[1].carrierId = '__proto__'; },
      s => { s.structures[1].carrierId = 'Constructor'; },
    ]) {
      const before = state(), invalid = structuredClone(before.laydown); edit(invalid);
      expect(sim.commands.loadLaydown(invalid, '1')).toBeTruthy(); expect(state()).toEqual(before);
    }
  });

  it('refuses an unaffordable or invalid saved patrol before replacing the current layout', () => {
    expect(place()).toBeNull();
    const before = state(), base = { structures: [], fusionUplinks: [], fusionCell: 'B8', patrol: ROUTE };
    const expensive = { ...base, patrolColumn: Array.from({ length: 6 }, () => ({ vehicle: 'boxer', system: 'gun_skyranger', gap: 0 })) };
    expect(sim.commands.loadLaydown(expensive, '1')).toMatch(/costs/); expect(state()).toEqual(before);
    expect(sim.commands.loadLaydown({ ...base, patrol: [[30, 30], [50, 30], [50, 50]], patrolColumn: [{ vehicle: 'hilux', mounts: PAIR, gap: 0 }] }, '1')).toMatch(/water/);
    expect(state()).toEqual(before);
    expect(sim.commands.loadLaydown({ ...base, patrolPlan: { width: 2, formation: 'file' }, patrolColumn: [{ vehicle: 'hilux', mounts: PAIR, gap: 0 }] }, '1')).toMatch(/corridor/);
    expect(state()).toEqual(before);
  });

  it('does not merge old co-located independent vehicles and avoids restored identity collisions', () => {
    const record = id => ({ id, vehicle: 'hilux', x: 25, z: 0, uplink: null, cellBand: 'B8', jam: null });
    const saved = { structures: [record('rf'), record('rf_s'), { ...record('jammer'), carrierId: 'carrier-1', mountSlot: 'primary' }], fusionUplinks: [], fusionCell: 'B8' };
    expect(sim.commands.loadLaydown(saved, '1')).toBeNull();
    expect(new Set(sim.structures.map(s => s.def.carrierId)).size).toBe(3);
    expect(carrierCounts(sim.structures)).toEqual({ hilux: 3 });
  });

  it('copies input loadouts into the command log so later UI changes do not rewrite history', () => {
    const mounts = structuredClone(PAIR);
    expect(place(mounts)).toBeNull(); mounts[0].system = 'missile_rr';
    expect(sim.log.at(-1).args[3][0].system).toBe('jammer');
  });
});

describe('patrol carriers', () => {
  it('moves and charges each fitted device while counting one escort vehicle', () => {
    const row = { vehicle: 'hilux', mounts: PAIR, gap: 0, side: 0 };
    sim.commands.setPacked({ jammer: 1, rf_s: 1 }, { hilux: 1 });
    expect(sim.commands.setPatrol(ROUTE, [row])).toBeNull();
    const p = sim.getPatrol(), [a, b] = p.escorts.map(e => e.s);
    expect(p.column).toHaveLength(1); expect(p.escorts).toHaveLength(2);
    expect(a.def.carrierId).toBe(b.def.carrierId); expect(a.nodeId).not.toBe(b.nodeId);
    expect(a.uplink).toBe('starlink'); expect(b.uplink).toBe('starlink');
    sim.state.sandbox = true; sim.step();
    expect(a.pos.equals(b.pos)).toBe(true); expect(a.heading).toBe(b.heading);
    const before = state();
    expect(sim.commands.setPatrol(ROUTE, [row, row])).toMatch(/not enough/i);
    expect(state()).toEqual(before);
  });

  it('refits a patrol carrier without losing retained nodes, and records changes in its saved column', () => {
    expect(sim.commands.setPatrol(ROUTE, [{ vehicle: 'hilux', mounts: PAIR, gap: 0 }])).toBeNull();
    const p = sim.getPatrol(), old = p.escorts[1].s, carrier = old.def.carrierId;
    expect(sim.commands.configureVehicle(carrier, [PAIR[1], { slot: 'primary', system: 'interceptor' }])).toBeNull();
    expect(p.escorts.map(e => e.s)).toContain(old);
    expect(p.escorts.every(e => e.s.uplink === 'starlink')).toBe(true);
    expect(p.column[0].mounts.map(m => m.system)).toEqual(['rf_s', 'interceptor']);
    const saved = structuredClone(sim.currentLaydown());
    expect(sim.commands.loadLaydown(saved, '1')).toBeNull();
    expect(sim.getPatrol().escorts.map(e => e.s.def.id)).toEqual(['rf_s', 'interceptor']);
  });

  it('removes patrol modules, carrier rows and the final patrol without orphaned devices', () => {
    expect(sim.commands.setPatrol(ROUTE, [{ vehicle: 'hilux', mounts: PAIR, gap: 0 }, { vehicle: 'mule', system: 'rf_s', gap: -40 }])).toBeNull();
    const first = sim.getPatrol().escorts[0].s;
    expect(sim.commands.sellUnit(first.nodeId)).toBeNull(); expect(sim.getPatrol().column[0].mounts).toHaveLength(1);
    const second = sim.structures.find(s => s.def.carrierId === first.def.carrierId);
    expect(sim.commands.sellUnit(second.nodeId)).toBeNull(); expect(sim.getPatrol().column).toHaveLength(1);
    expect(sim.getPatrol().escorts[0].columnIndex).toBe(0);
    expect(sim.commands.sellUnit(sim.structures[0].nodeId)).toBeNull();
    expect(sim.getPatrol()).toBeNull(); expect(sim.structures).toHaveLength(0); expect(sim.people).toHaveLength(0);
  });
});
