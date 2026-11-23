import { describe, expect, it } from 'vitest';
import { Vector3 } from 'three';
import { createRecorder, takeSnapshot } from '../src/sim/recorder.js';

function world() {
  const state = { time: 4, wave: 1, budget: 200, kills: 0, leaks: 0, health: 100,
    neutralsDown: 2, friendlyDown: 1, birdsDown: 3 };
  return { state, drones: [], missiles: [], structures: [], people: [],
    net: { tracks: new Map() }, rec: createRecorder(() => state.time) };
}

describe('typed visual replay records', () => {
  it('keeps stable missile identity, type and velocity without retaining live vectors', () => {
    const w = world();
    const missile = { def: { id: 'missile_skysabre' }, pos: new Vector3(1, 2, 3), vel: new Vector3(5, 1, 0) };
    w.missiles.push(missile);
    const first = takeSnapshot(w);
    w.rec.push(first);
    missile.pos.x = 8; missile.vel.z = 6;
    const second = takeSnapshot(w);
    expect(first.missiles[0]).toEqual({ uid: 1, type: 'missile_skysabre', x: 1, y: 2, z: 3, vx: 5, vy: 1, vz: 0 });
    expect(second.missiles[0]).toMatchObject({ uid: 1, x: 8, vz: 6 });
    w.missiles.push({ ...missile, pos: missile.pos.clone(), vel: missile.vel.clone() });
    expect(takeSnapshot(w).missiles.map(m => m.uid)).toEqual([1, 2]);
    w.rec.clear();
    expect(takeSnapshot(w).missiles.map(m => m.uid)).toEqual([1, 2]);
  });

  it('records traffic identity and losses independently of its sensor track', () => {
    const w = world();
    const traffic = { routeId: 'east-west', category: 'civilian', clearance: 'authorised', flightId: 'flight-1', altitudeReference: 'MSL' };
    w.drones.push({ uid: -1, type: 'boeing747', pos: new Vector3(3, 40, 8), heading: 1, bank: .1,
      neutral: true, allegiance: 'neutral', traffic, detected: false, track: { id: 'unconfirmed' } });
    const frame = takeSnapshot(w);
    traffic.routeId = 'later-route';
    expect(frame.drones[0]).toMatchObject({ u: -1, type: 'boeing747', ry: 1, bank: .1,
      tracked: false, neutral: true, allegiance: 'neutral', traffic: { routeId: 'east-west', flightId: 'flight-1' } });
    expect(frame).toMatchObject({ neutralsDown: 2, friendlyDown: 1, birdsDown: 3 });
  });

  it('keeps stationary entries shared, but records changed hull position, aim and visual configuration', () => {
    const w = world();
    const s = { nodeId: 'vehicle-1', short: 'V1', mode: 'Ready', health: 30,
      pos: new Vector3(1, 2, 3), heading: .4, aim: .8, point: { az: 45 },
      def: { id: 'radar', vehicle: 'boxer', kind: 'radar', mount: 4, color: 0xffffff,
        externalUrl: 'https://example.invalid/model.glb', texture: { mutable: true } } };
    w.structures.push(s);
    const first = takeSnapshot(w); w.rec.push(first);
    const still = takeSnapshot(w); w.rec.push(still);
    expect(still.structs[0]).toBe(first.structs[0]);
    expect(first.structs[0].visual).not.toHaveProperty('externalUrl');
    expect(first.structs[0].visual).not.toHaveProperty('texture');
    s.pos.x = 5; s.heading = 1; s.aim = 2; s.wheelTravelMetres = 80;
    const moved = takeSnapshot(w); w.rec.push(moved);
    expect(moved.structs[0]).toMatchObject({ x: 5, heading: 1, aim: 2, pointAz: 45, wheelTravelMetres: 80 });
    expect(moved.structs[0].visual).toBe(first.structs[0].visual);
    expect(first.structs[0]).toMatchObject({ x: 1, heading: .4, aim: .8 });
    s.def.vehicle = 'hilux';
    expect(takeSnapshot(w).structs[0].visual.vehicle).toBe('hilux');
    expect(first.structs[0].visual.vehicle).toBe('boxer');
  });
});
