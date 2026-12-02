// Exercise the real network without terrain generation or probabilistic detections.
// Tracker-built snapshots supply the reports already received by the fusion node.
import { afterEach, beforeEach, describe, expect, it } from 'vitest';
import { STRUCTURES } from '../src/sim/config/index.js';
import { createNetwork } from '../src/sim/network/index.js';
import { seedAll } from '../src/sim/rng.js';
import { emission, pickTarget } from '../src/sim/targeting.js';
import { terrainState } from '../src/sim/terrain.js';
import { createTracker } from '../src/sim/tracker.js';

let network, time, savedTerrain;

beforeEach(() => {
  savedTerrain = terrainState.data;
  terrainState.data = { groundAt: () => 0 };
  seedAll('radar-cue');
  time = 0;
  network = createNetwork({
    drones: [], getTime: () => time, siteCentre: () => ({ x: 0, z: 0 }),
    expected: () => [], monitoring: () => false,
  });
  network.init();
});

afterEach(() => { terrainState.data = savedTerrain; });

function node(id, cueHold) {
  const base = STRUCTURES[id];
  const record = {
    def: { ...base, falseAlarm: 0, sapient: { ...base.sapient, interval: .25 } },
    pos: { x: 0, y: 0, z: 0 },
    ...(cueHold == null ? {} : { cueHold }),
  };
  return network.registerNode(record);
}

function tick(seconds = .25) {
  time += seconds;
  network.update(seconds);
}

function reportedTrack(source, confirmed = true) {
  const tracker = createTracker(() => `track-${network.tracks.size}`);
  let track;
  for (let scan = 0; scan < (confirmed ? 3 : 1); scan++) {
    track = tracker.ingest({
      node: source.nodeId, from: [0, 0, 0], az: 0, el: 0, range: 25000,
      sigAz: .001, sigEl: .001, sigRange: 10, t: time, scan, every: 1,
    }, time);
  }
  expect(track.status).toBe(confirmed ? 'confirmed' : 'tentative');
  network.tracks.set(track.id, track);
  return track;
}

const scans = radar => radar.scanId ?? 0;

describe('passive-cued radar emissions', () => {
  it('leaves ordinary game radars scanning and emitting without a cue', () => {
    const radar = node('radar');
    tick();
    expect(scans(radar)).toBeGreaterThan(0);
    expect(emission(radar)).toBeGreaterThan(0);
  });

  it('keeps a controlled radar silent before any passive confirmation', () => {
    const radar = node('radar', 1);
    tick(.75);
    expect(radar.radiating).toBe(false);
    expect(scans(radar)).toBe(0);
    expect(emission(radar)).toBe(0);
  });

  it.each(['tentative passive', 'radar only', 'deregistered passive', 'non-sensor']) (
    'does not activate for %s reports', sourceKind => {
      const radar = node('radar', 1);
      const source = sourceKind === 'radar only' ? node('radar')
        : sourceKind === 'non-sensor' ? network.fusion : node('acoustic');
      reportedTrack(source, sourceKind !== 'tentative passive');
      if (sourceKind === 'deregistered passive') network.deregisterNode(source);
      tick();
      expect(radar.radiating).toBe(false);
      expect(scans(radar)).toBe(0);
      expect(emission(radar)).toBe(0);
    },
  );

  it('scans after passive confirmation, then stops when the last passive report expires', () => {
    const radar = node('radar', 1), passive = node('acoustic');
    tick();
    expect(scans(radar)).toBe(0);
    reportedTrack(passive);
    tick(.5);
    expect(radar.radiating).toBe(true);
    expect(scans(radar)).toBeGreaterThan(0);
    expect(emission(radar)).toBeGreaterThan(0);
    const activeScans = scans(radar), activeSeconds = radar.onT;
    tick(.75);
    expect(radar.radiating).toBe(false);
    expect(scans(radar)).toBe(activeScans);
    expect(radar.onT).toBe(activeSeconds);
    expect(emission(radar)).toBe(0);
  });

  it('extends the hold only when another passive report arrives', () => {
    const radar = node('radar', 1), passive = node('acoustic');
    const track = reportedTrack(passive);
    tick(.75);
    track.heard.get(passive.nodeId).t = time;
    tick(.75);
    expect(radar.radiating).toBe(true);
    const activeScans = scans(radar);
    tick(.5);
    expect(radar.radiating).toBe(false);
    expect(scans(radar)).toBe(activeScans);
  });

  it('forgets the previous run\'s passive cue on network reset', () => {
    const radar = node('radar', 1), passive = node('acoustic');
    reportedTrack(passive);
    tick();
    expect(radar.radiating).toBe(true);
    network.init();
    const nextRadar = node('radar', 1);
    tick();
    expect(nextRadar.radiating).toBe(false);
    expect(scans(nextRadar)).toBe(0);
    expect(emission(nextRadar)).toBe(0);
  });
});

describe('anti-radar targeting', () => {
  it('chooses a radiating radar and ignores a stronger silent one', () => {
    const silent = node('radar', 1), active = node('radar_s');
    tick();
    expect(silent.def.signature).toBeGreaterThan(active.def.signature);
    expect(emission(silent)).toBe(0);
    expect(emission(active)).toBeGreaterThan(0);
    const drone = () => ({
      def: { seeksEmitters: true, antiRadar: true, seekRange: 3000 },
      pos: { x: 1, y: 5, z: 1 },
    });
    expect(pickTarget({ structures: [silent, active] }, drone()).structure).toBe(active);
    expect(pickTarget({ structures: [silent] }, drone()).structure).toBeNull();
  });
});
