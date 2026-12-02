// Freddie's atmospheric range model must limit detection without changing geometric classification pixels.
import { afterEach, beforeEach, describe, expect, it } from 'vitest';
import { DRONES, SENSING } from '../src/sim/config/index.js';
import { hazeLimit, pixelReach, reachFor, zoomedReach } from '../src/sim/site-range.js';
import { createSensors } from '../src/sim/network/sensors.js';
import { terrainState } from '../src/sim/terrain.js';
import { unitDef } from '../src/sim/unit-config.js';
import { seedAll } from '../src/sim/rng.js';
import { ENV } from '../src/sim/conditions.js';

let previousTerrain, previousVisibility, previousConditions;
beforeEach(() => {
  previousTerrain = terrainState.data; previousVisibility = SENSING.visibility; previousConditions = ENV.now;
  ENV.now = 'day'; seedAll('haze-regression');
  terrainState.data = { groundAt: () => 0, coverAt: () => 0, los: () => ({ clear: true, canopy: 0 }) };
});
afterEach(() => { terrainState.data = previousTerrain; SENSING.visibility = previousVisibility; ENV.now = previousConditions; });

function rig(range = 3800, neutral = false) {
  const reports = [], def = Object.create(unitDef('camera'), { mount: { value: 0 }, falseAlarm: { value: 0 } });
  const target = { def: { ...DRONES.shahed136, size: 7, ...(neutral ? { kind: 'Aircraft', label: 'Civilian aircraft', seenAs: 'Aircraft' } : {}) },
    neutral, pos: { x: range, y: 0, z: 0 } };
  const s = { def, pos: { x: 0, y: 0, z: 0 }, point: { az: 90, el: 0 }, objIds: new WeakMap(), nodeId: 'camera' };
  const nodes = new Map([[s.nodeId, s]]);
  const core = {
    ctx: { drones: [target], siteCentre: () => ({ x: 0, z: 0 }), confusion: () => neutral },
    mpu: () => 1, T: () => 1, nodes, tracker: { tracks: new Map() }, fusion: { nodeId: 'fusion' },
    antennaM: () => 0,
    rel: () => ({ east: range, north: 0, up: 0, hr: range, rng: range }),
    bearingOf: () => ({ az: 90, el: 0 }),
    send(msg) { reports.push(msg); return {}; }, deliver: (_, fn) => fn(),
  };
  return { s, target, reports, sensors: createSensors(core, () => {}) };
}

describe('camera haze calibration', () => {
  it.each(['camera_s', 'camera', 'camera_l', 'camera_podview', 'camera_spyke', 'camera_skyspyke'])(
    'keeps %s at its catalogue range for the reference drone', id => {
      const def = unitDef(id);
      expect(reachFor(def, { size: SENSING.refSize })).toBe(def.range);
      expect(reachFor(def, { size: SENSING.refSize / 2 })).toBe(def.range / 2);
    });

  it('reduces a large target range and satisfies the calibrated contrast threshold', () => {
    const def = unitDef('camera'), drone = { size: 7 };
    const pixels = pixelReach(def, drone), reach = reachFor(def, drone);
    expect(pixels).toBeCloseTo(13000);
    expect(reach).toBeGreaterThan(5000); expect(reach).toBeLessThan(7000);
    expect((pixels / reach) * Math.exp(-3.912 / SENSING.visibility * (reach - def.range))).toBeCloseTo(1, 5);
  });

  it('applies haze after zoom and responds to changed visibility', () => {
    const def = unitDef('camera_l'), drone = { size: 7 }, open = reachFor(def, drone);
    const zoomed = zoomedReach(def, drone, open, 14.2);
    expect(zoomed).toBeGreaterThan(open); expect(zoomed).toBeLessThan(open * 14.2);
    expect(zoomed).toBeCloseTo(hazeLimit(def, pixelReach(def, drone) * 14.2));
    SENSING.visibility /= 2;
    expect(reachFor(def, drone)).toBeLessThan(open);
    expect(zoomedReach(def, drone, 0, 14.2)).toBe(0);
    expect(zoomedReach({ kind: 'radar' }, drone, 1200, 2)).toBe(2400);
  });

  it('keeps rain and thermal channel losses in the atmospheric calculation', () => {
    const drone = { size: 7 }, dry = reachFor(unitDef('camera'), drone);
    ENV.now = 'rain';
    const wet = unitDef('camera');
    expect(wet.range).toBe(390);
    expect(reachFor(wet, drone)).toBeLessThan(dry);
    expect(reachFor(wet, { size: SENSING.refSize })).toBe(390);
  });
});

describe('haze in sensor reports and coverage', () => {
  it('uses geometric pixels to identify a detected large drone', () => {
    const { s, sensors, reports } = rig();
    for (let n = 0; n < 50 && reports.length === 0; n++) sensors.scan(s);
    const cls = reports[0].detection_report.classification;
    expect(JSON.stringify(cls)).toContain(DRONES.shahed136.label);
    expect(sensors.coverageAt(3800, 0, 0, { ...DRONES.shahed136, size: 7 })).toBe(1);
  });

  it('retains civilian identification through the traffic classifier', () => {
    const { s, sensors, reports } = rig(3800, true);
    for (let n = 0; n < 50 && reports.length === 0; n++) sensors.scan(s);
    const cls = reports[0].detection_report.classification;
    expect(JSON.stringify(cls)).toContain('Crewed aircraft');
    expect(JSON.stringify(cls)).toContain('Civilian aircraft');
  });

  it('does not let zoom see through a blocked path or use zoom for search coverage', () => {
    const { s, target, sensors } = rig(17000);
    s.cue = { trackId: 'cue', from: 0, onAt: null };
    expect(sensors.pd(s, target, { pointing: false })).toBe(0);
    expect(sensors.pd(s, target)).toBeGreaterThan(0);
    terrainState.data.los = () => ({ clear: false, canopy: 0 });
    expect(sensors.pd(s, target)).toBe(0);
  });
});
