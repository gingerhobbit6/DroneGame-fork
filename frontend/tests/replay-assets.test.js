// @vitest-environment jsdom
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { BoxGeometry, Group, Mesh, MeshBasicMaterial, PerspectiveCamera, Scene, Vector3 } from 'three';
import { createReplay } from '../src/render/replay-view.js';
import { RUNTIME_ASSETS } from '../src/render/asset-library.js';
import { MAX_REPLAY_PROJECTILES } from '../src/render/replay-projectiles.js';
import { view } from '../src/render/view.js';

beforeEach(() => {
  HTMLCanvasElement.prototype.getContext = () => null;
  Object.assign(view, { truth: true, labels: true, symbols: false, modelDetail: true,
    zoom: 1, eye: null, drone: null, replayT: null, replayCasualties: null });
});

function setup(frames, live = []) {
  const scene = new Scene(), camera = new PerspectiveCamera(55, 1, .01, 1000);
  camera.position.set(0, 1, 3); camera.lookAt(0, 0, 0); camera.updateMatrixWorld();
  const geometry = new BoxGeometry(.2, .2, 1), material = new MeshBasicMaterial();
  const handles = [], made = [];
  const assets = { ready: true, emitter: false, request: vi.fn(async () => {}), instantiate: vi.fn(id => {
    if (!assets.ready) return null;
    const root = new Group(), pivot = new Group(), head = new Group();
    root.add(new Mesh(geometry, material), pivot, head);
    const handle = { root, spec: RUNTIME_ASSETS[id], motions: [{ name: 'propeller', axis: 'z', speed: 2, object: pivot, restAngle: .2 }],
      parts: { head, spin: null, raise() {} }, release: vi.fn() };
    if (assets.emitter) {
      const emitter = new Group(); emitter.position.set(.4, 1.6, .8); head.add(emitter);
      handle.parts.emitter = emitter;
    }
    handles.push(handle); made.push(id); return handle;
  }) };
  const labels = { make() { return document.createElement('span'); }, place: vi.fn() };
  const replay = createReplay({ scene, camera, assets, labels, rec: { frames },
    getStructures: () => live, hideLive: vi.fn(), setPaused: vi.fn(), resume: vi.fn(), getLastSpeed: () => 1 });
  return { scene, camera, replay, assets, handles, made, geometry, material, labels };
}
const frame = changes => ({ t: 2, drones: [], tracks: [], missiles: [], structs: [], ...changes });

describe('shared runtime artwork in replay', () => {
  it('renders typed rounds along recorded velocity and releases detail on exit', () => {
    const { replay, scene, made, handles } = setup([frame({ missiles: [{ uid: 4, type: 'missile_skysabre', x: 0, y: 0, z: 0, vx: 1, vy: 0, vz: 0 }] })]);
    replay.enter(0); replay.update(0);
    expect(made).toEqual(['camm']);
    const round = scene.getObjectByName('replay-projectile:4');
    expect(new Vector3(0, 0, 1).applyQuaternion(round.quaternion).x).toBeCloseTo(1);
    expect(handles[0].root.scale.x).toBeCloseTo(.05); // metres, not the legacy system-model unit
    replay.exit();
    expect(handles[0].release).toHaveBeenCalledTimes(1);
    expect(scene.children).toHaveLength(0);
  });

  it('keeps the fallback while loading, then replaces it without changing identity', () => {
    const test = setup([frame({ missiles: [{ uid: 3, type: 'missile_rr', x: 0, y: 0, z: 0, vx: 0, vy: 0, vz: 1 }] })]);
    test.assets.ready = false; test.replay.enter(0); test.replay.update(0);
    const round = test.scene.getObjectByName('replay-projectile:3');
    expect(round.children[0].visible).toBe(true);
    expect(test.assets.request).toHaveBeenCalledWith('lmm');
    test.assets.ready = true; test.replay.update(0);
    expect(test.scene.getObjectByName('replay-projectile:3')).toBe(round);
    expect(round.children[0].visible).toBe(false);
    test.replay.reset();
    expect(test.handles[0].release).toHaveBeenCalledTimes(1);
  });

  it('uses recorded crewed identity, bank and rotor phase when scrubbing or paused', () => {
    const drone = { u: -1, type: 'chinook', x: 0, y: 0, z: 0, ry: 1, bank: .3, tracked: true, allegiance: 'friendly' };
    const test = setup([frame({ drones: [drone] }), frame({ t: 5, drones: [{ ...drone, bank: -.1 }] })]);
    test.replay.enter(1); test.replay.update(0);
    expect(test.made).toEqual(['chinook']);
    const handle = test.handles[0], pivot = handle.motions[0].object;
    const laterPhase = pivot.rotation.z;
    expect(handle.root.rotation.z).toBeCloseTo(-.1);
    test.replay.update(1);
    expect(pivot.rotation.z).toBe(laterPhase); // paused, regardless of wall-clock time
    test.replay.enter(0); test.replay.update(0);
    expect(pivot.rotation.z).toBeCloseTo(.2 + 4);
    expect(handle.root.rotation.z).toBeCloseTo(.3);
    test.replay.reset();
  });

  it('reconstructs removed structures at recorded positions rather than live patrol positions', () => {
    const record = { id: 'old-stormer', short: 'HVM1', mode: 'Engage', x: 0, y: 0, z: 0,
      heading: .4, aim: 1.1, visual: { id: 'missile_hvm' } };
    const test = setup([frame({ structs: [record] })], []);
    test.replay.enter(0); test.replay.update(0);
    expect(test.made).toContain('missile_hvm');
    const holder = test.scene.getObjectByName('replay-structure:old-stormer');
    expect(holder.position.toArray()).toEqual([0, 0, 0]);
    const handle = test.handles[0];
    expect(handle.root.rotation.y).toBeCloseTo(.4);
    expect(handle.parts.head.rotation.y).toBeCloseTo(.7);
    test.replay.exit();
    expect(handle.release).toHaveBeenCalledTimes(1);
  });

  it('keeps legacy position-only rounds readable and bounds the visible round pool', () => {
    const missiles = Array.from({ length: MAX_REPLAY_PROJECTILES + 10 }, () => ({ x: 0, y: 0, z: 0 }));
    const test = setup([frame({ missiles }), frame({ t: 3 })]);
    test.replay.enter(0); test.replay.update(0);
    expect(test.scene.getObjectByName('replay').children).toHaveLength(MAX_REPLAY_PROJECTILES);
    expect(test.assets.instantiate).not.toHaveBeenCalled();
    test.replay.enter(1); test.replay.update(0);
    expect(test.scene.getObjectByName('replay').children).toHaveLength(0);
    test.replay.dispose();
  });

  it('hides the recorded platform being viewed from by node ID, then restores it on leaving the mast view', () => {
    const record = { id: 'my-platform', short: 'HVM1', mode: 'Ready', x: 0, y: 0, z: 0,
      heading: 0, aim: 0, visual: { id: 'missile_hvm' } };
    const test = setup([frame({ structs: [record, { ...record, id: 'other-platform', x: .1 }] })]);
    test.replay.enter(0); test.replay.update(0);
    const own = test.scene.getObjectByName('replay-structure:my-platform');
    const other = test.scene.getObjectByName('replay-structure:other-platform');
    expect(own.children[0].visible).toBe(true);
    view.eye = { nodeId: 'my-platform' }; // live object identity differs from the recorded state
    test.replay.update(0);
    expect(own.children[0].visible).toBe(false);
    expect(other.children[0].visible).toBe(true);
    expect(test.handles[0].release).toHaveBeenCalledTimes(1);
    expect(test.handles[1].release).not.toHaveBeenCalled();
    view.eye = null; test.replay.update(0);
    expect(own.children[0].visible).toBe(true);
    expect(test.handles).toHaveLength(3);
    test.replay.reset();
  });

  it('releases a distant aircraft detail while retaining its inexpensive representation', () => {
    const drone = { u: 2, type: 'shahed136', x: 0, y: 0, z: 0, ry: 0, tracked: true };
    const test = setup([frame({ drones: [drone] })]);
    test.replay.enter(0); test.replay.update(0);
    expect(test.handles).toHaveLength(1);
    test.camera.position.set(0, 1, 900); test.camera.lookAt(0, 0, 0);
    test.replay.update(0);
    expect(test.handles[0].release).toHaveBeenCalledTimes(1);
    const aircraft = test.scene.getObjectByName('replay-aircraft:2');
    expect(aircraft.visible).toBe(true);
    expect(aircraft.children.some(object => object.isGroup && object.visible)).toBe(true);
    test.replay.reset();
  });

  it('restores recorded wheel phase when a vehicle replay seeks backwards', () => {
    const record = { id: 'truck', short: 'CAMM1', mode: 'Ready', x: 0, y: 0, z: 0,
      heading: 0, aim: 0, visual: { id: 'missile_skysabre' } };
    const test = setup([frame({ structs: [{ ...record, wheelTravelMetres: 5 }] }),
      frame({ t: 4, structs: [{ ...record, wheelTravelMetres: 10 }] })]);
    test.replay.enter(0); test.replay.update(0);
    const handle = test.handles[0], motion = handle.motions[0];
    motion.name = 'wheel_1l'; motion.axis = 'x'; motion.restAngle = 0;
    const radius = Math.max(.15, (handle.spec.max[1] - handle.spec.min[1]) * .2);
    test.replay.update(0);
    const originalAngle = motion.object.rotation.x;
    expect(originalAngle).toBeCloseTo(5 / radius % (Math.PI * 2));
    test.replay.enter(1); test.replay.update(0);
    expect(motion.object.rotation.x).toBeCloseTo(10 / radius % (Math.PI * 2));
    test.replay.enter(0); test.replay.update(0);
    expect(motion.object.rotation.x).toBe(originalAngle);
    test.replay.reset();
  });

  it.each([true, false])('uses an authored beam origin when available (%s), preserving the legacy fallback', authored => {
    const record = { id: 'laser', short: 'LSR1', mode: 'Engage', target: 99,
      x: 1, y: 0, z: 0, heading: .4, aim: 1.1, visual: { id: 'laser_s' } };
    const drone = { u: 99, type: 'fpv', x: 0, y: 1, z: -1, ry: 0, tracked: true };
    const test = setup([frame({ structs: [record], drones: [drone] })]);
    test.assets.emitter = authored;
    test.replay.enter(0); test.replay.update(0);
    const line = test.scene.getObjectByName('replay').children.find(object => object.isLine);
    const origin = new Vector3().fromBufferAttribute(line.geometry.attributes.position, 0);
    if (authored) {
      const handle = test.handles.find(value => value.root.name === 'model:laser_s');
      const expected = handle.parts.emitter.getWorldPosition(new Vector3());
      expect(origin.distanceTo(expected)).toBeLessThan(1e-6);
      expect(origin.x).not.toBeCloseTo(record.x, 3);
    } else {
      // The legacy replay anchor follows laser_s's configured 3-metre mast.
      expect(origin.toArray()).toEqual([1, expect.closeTo(.15, 6), 0]);
    }
    expect(record).not.toHaveProperty('beamOrigin');
    test.replay.reset();
  });
});
