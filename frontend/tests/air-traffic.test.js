import { beforeAll, describe, expect, it } from 'vitest';
import { createSimulation } from '../src/sim/simulation.js';
import { cleanTraffic, trafficDefaults, trafficProblem, TRAFFIC_LIMIT } from '../src/sim/config/traffic.js';
import { AIRCRAFT, airframeDef } from '../src/sim/config/crewed.js';
import { trafficEstimate, trafficRoutes } from '../src/sim/traffic-routes.js';
import { resetTraffic, updateTraffic } from '../src/sim/traffic.js';
import { moveTraffic, spawnTraffic } from '../src/sim/traffic-flight.js';
import { terrainState } from '../src/sim/terrain.js';
import { rand, seedAll } from '../src/sim/rng.js';
import { damageDrone, updateDrones } from '../src/sim/drones.js';
import { updateWaves } from '../src/sim/waves.js';
import { replayRun } from './support/replay.js';

beforeAll(() => { createSimulation(); });
const route = (changes = {}) => ({ id: 'test', types: ['dauphin'], ratePerHour: 60, maxActive: 2,
  altitudeM: 1000, altitudeReference: 'agl', waypoints: [[-500, 0], [500, 0]], closed: [],
  allegiance: 'neutral', mission: 'civilian', clearance: true, ...changes });
function world(config = { profile: 'custom', routes: [route()] }) {
  const events = [], w = { state: { seed: 'traffic-test', started: true, time: 0, wave: 0,
    traffic: cleanTraffic(config), neutralsDown: 0, friendlyDown: 0, birdsDown: 0 },
    drones: [], rec: { event: (...args) => events.push(args) }, emit() {},
    net: { onDroneRemoved() {}, raiseAlert() {}, isTracked: () => false }, events };
  resetTraffic(w); return w;
}
function scheduled(config, extraRandom = false, step = 1) {
  const w = world(config), flights = [];
  updateTraffic(w);
  for (let time = step; time <= 3600; time += step) {
    w.state.time = time;
    if (extraRandom) { rand(); rand(); }
    updateTraffic(w);
    flights.push(...w.drones.map(d => [d.traffic.flightId, d.type, d.flight.startedAt]));
    w.drones.length = 0;
  }
  return flights;
}

describe('airspace scenario validation', () => {
  it('migrates legacy choices without adding flights to old absent saves', () => {
    expect(cleanTraffic()).toEqual(trafficDefaults());
    expect(cleanTraffic('none').profile).toBe('off');
    expect(cleanTraffic('birds')).toMatchObject({ profile: 'off', birds: true });
    expect(cleanTraffic('busy')).toMatchObject({ profile: 'civilian', intensity: 'busy', birds: true });
  });
  it.each([
    { profile: '__proto__' }, { birds: 'yes' }, { military: ['boeing747'] },
    { profile: 'custom', routes: [route({ ratePerHour: Infinity })] },
    { profile: 'custom', routes: [route({ types: ['https://bad.invalid/model.glb'] })] },
    { profile: 'custom', routes: [route(), route()] },
    { profile: 'custom', routes: [route({ waypoints: [[0, 0], [0, 0]] })] },
    { profile: 'custom', routes: [route({ types: ['boeing747'] })] },
    { profile: 'custom', routes: [route({ closed: [[20, 10]] })] },
  ])('rejects unsafe or contradictory configuration %#', config => expect(trafficProblem(config)).toBeTruthy());
  it('keeps ordinary civilian airspace closed in wartime and separates optional flights and birds', () => {
    const base = cleanTraffic({ profile: 'wartime' });
    expect(trafficRoutes(base)).toEqual([]);
    const routes = trafficRoutes({ ...base, birds: true, exceptions: true, military: ['chinook'] });
    expect(routes.map(r => r.mission).sort()).toEqual(['bird', 'emergency', 'military']);
    expect(trafficRoutes(cleanTraffic({ profile: 'civilian' })).flatMap(r => r.types)).toEqual(['boeing747', 'dauphin']);
    expect(trafficEstimate(cleanTraffic({ profile: 'civilian' })).civilian).toBe(1);
    expect(trafficEstimate(cleanTraffic({ profile: 'grey-zone' })).civilian).toBe(.125);
  });
});

describe('independent time-based arrivals', () => {
  const config = { profile: 'custom', routes: [route({ maxActive: 8 })] };
  it('repeats schedules despite combat draws, independent birds and different update grouping', () => {
    seedAll('one'); const baseline = scheduled(config);
    seedAll('two'); expect(scheduled(config, true)).toEqual(baseline);
    expect(scheduled(config, false, 10)).toEqual(baseline);
    expect(scheduled({ ...config, birds: true }).filter(x => x[0].startsWith('test:'))).toEqual(baseline);
    expect(baseline.length).toBeGreaterThan(30);
  });
  it('cancels closed arrivals without releasing a reopening backlog', () => {
    const baseline = scheduled(config);
    const closed = scheduled({ ...config, routes: [route({ maxActive: 8, closed: [[0, 1800]] })] });
    expect(closed).toEqual(baseline.filter(([, , time]) => time >= 1800));
  });
  it('caps concurrent flights globally and per route', () => {
    const routes = Array.from({ length: 8 }, (_, i) => route({ id: `r${i}`, maxActive: 8 }));
    const w = world({ profile: 'custom', routes }); updateTraffic(w);
    for (let time = 0; time <= 3600; time += 10) { w.state.time = time; updateTraffic(w); }
    expect(w.drones).toHaveLength(TRAFFIC_LIMIT);
    for (const route of routes) expect(w.drones.filter(d => d.traffic.routeId === route.id).length).toBeLessThanOrEqual(8);
  });
  it('keeps custom route IDs distinct from optional built-in traffic', () => {
    const routes = trafficRoutes(cleanTraffic({ profile: 'custom', routes: [route({ id: 'birds' })], birds: true }));
    expect(new Set(routes.map(r => r.id)).size).toBe(2);
  });
  it('does not initialise or consume the combat random stream when Off', () => {
    seedAll('same'); const expected = rand(); seedAll('same');
    const w = world(); w.state.traffic = trafficDefaults(); updateTraffic(w);
    expect(w.traffic).toBeNull(); expect(w.drones).toEqual([]); expect(rand()).toBe(expected);
  });
});

describe('real traffic actors', () => {
  it('keeps model identity, physical speeds and metre/altitude conventions separate', () => {
    const w = world();
    for (const id of Object.keys(AIRCRAFT)) expect(airframeDef(id).id).toBe(id);
    const d = spawnTraffic(w, route(), 'dauphin', 'test:1', 0, -1);
    const before = d.pos.clone();
    expect(moveTraffic(w, d, 1)).toBe(true);
    expect(Math.hypot(d.pos.x - before.x, d.pos.z - before.z) * 20).toBeCloseTo(70, 8);
    expect(d.neutral).toBe(true); expect(d.uid).toBe(-1);
    const geo = terrainState.data.geo;
    try {
      terrainState.data.geo = { H0: 250 };
      const jet = spawnTraffic(w, route({ types: ['boeing747'], altitudeReference: 'msl', altitudeM: 10000 }), 'boeing747', 'test:2', 0, -2);
      expect(jet.pos.y * 20).toBe(9750);
    } finally { terrainState.data.geo = geo; }
  });
  it('does not credit a civilian, friendly aircraft or bird as an enemy kill', () => {
    const sim = createSimulation(); sim.state.started = true;
    for (const type of ['dauphin', 'apache', 'bird']) {
      expect(sim.commands.previewTraffic(type)).toBeNull();
      const d = sim.drones.at(-1);
      damageDrone({ state: sim.state, drones: sim.drones, ledger: sim.ledger, net: sim.net, rec: sim.rec, emit() {} }, d, 1000, 'laser');
    }
    expect(sim.state).toMatchObject({ kills: 0, neutralsDown: 1, friendlyDown: 1, birdsDown: 1 });
    expect(sim.ledger.killed).toEqual({}); expect(sim.ledger.launched).toEqual({});
    expect(sim.rec.events.filter(e => e.type === 'traffic-hit')).toHaveLength(3);
  });
  it('does not keep an attack wave alive or withdraw traffic when attackers are gone', () => {
    const w = world(); spawnTraffic(w, route(), 'dauphin', 'test:1', 0, -1);
    Object.assign(w.state, { waveActive: true, queue: [], waveTime: 0, budget: 100, autoStart: false });
    updateWaves(w, .05, () => {});
    expect(w.state.waveActive).toBe(false); expect(w.drones[0].mode).toBe('transit');
  });
  it('ends a normal transit without adding an escape, kill or civilian incident', () => {
    const w = world();
    spawnTraffic(w, route(), 'dauphin', 'test:1', 0, -1);
    Object.assign(w.state, { kills: 0, leaks: 0, wave: 0 });
    w.structures = [];
    for (let i = 0; i < 1000 && w.drones.length; i++) { w.state.time += .05; updateDrones(w, .05); }
    expect(w.drones).toHaveLength(0);
    expect(w.state).toMatchObject({ kills: 0, leaks: 0, neutralsDown: 0 });
    expect(w.events.filter(e => e[0] === 'traffic-exit')).toHaveLength(1);
  });
  it('saves the profile and restores it on reset while old saves stay Off', () => {
    const sim = createSimulation(); sim.state.started = true;
    const cfg = { profile: 'wartime', military: ['merlin'], birds: true };
    expect(sim.commands.setTraffic(cfg)).toBeNull();
    const saved = sim.currentLaydown();
    expect(saved.traffic).toEqual(cleanTraffic(cfg));
    sim.commands.reset('keep'); expect(sim.state.traffic).toEqual(cleanTraffic(cfg));
    sim.commands.reset('clear'); expect(sim.state.traffic).toEqual(trafficDefaults());
    sim.state.wave = 1; expect(sim.commands.setTraffic(cfg)).toMatch(/locked/);
  });
  it('replays a saved combat run with traffic to the same digest and arrival identities', () => {
    const sim = createSimulation(); sim.state.started = true; sim.state.warnedWire = true;
    sim.commands.setTraffic({ profile: 'custom', birds: true, routes: [route()] });
    sim.commands.startWave(); sim.run(3000);
    const arrivals = () => sim.rec.events.filter(e => e.type === 'traffic-enter').map(e => [e.t, e.uid, e.text]);
    const before = arrivals(); expect(before.length).toBeGreaterThan(0);
    let saved;
    sim.on('runEnded', record => { saved = record; }); sim.endRun();
    const record = JSON.parse(JSON.stringify(saved));
    expect(record.spec.traffic.profile).toBe('custom');
    replayRun(sim, record);
    expect(sim.digest()).toBe(record.digest);
    expect(arrivals()).toEqual(before);
  }, 60000);
});
