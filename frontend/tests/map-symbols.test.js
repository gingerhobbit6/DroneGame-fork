// @vitest-environment jsdom
// With map symbols on, zoomed out, systems and drones are drawn as NATO map symbols instead of models far larger than life; tracks
// are too. With them off (the default), the models stay at every zoom and a track is its error ring and name tag, unless the
// truth overlay is off and its symbol is all there is to show.

import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import * as THREE from 'three';
import { createGame } from '../src/game.js';
import { DRONES, STRUCTURES } from '../src/sim/config/index.js';
import { u } from '../src/sim/units.js';
import { createStructureViews } from '../src/render/structure-view.js';
import { createDroneViews } from '../src/render/drone-view.js';
import { createBeliefViews } from '../src/render/belief-view.js';
import { createLabels } from '../src/render/labels.js';
import { OPENING_ZOOM, view } from '../src/render/view.js';
import { createFakeApi, createFakeStorage } from './support/fake-api.js';
import { setUp } from './support/scenarios.js';

const sprite = (group) => group.children.find((o) => o.isSprite && o.userData.symbol);
let game, camera, labels;

beforeEach(() => {
  HTMLCanvasElement.prototype.getContext = () => null;
  game = createGame({ seed: '1', terrainSeed: '1', api: createFakeApi(), storage: createFakeStorage() });
  camera = new THREE.PerspectiveCamera();
  labels = createLabels(document.createElement('div'), camera);
  view.symbols = true;
});
afterEach(() => { view.zoom = OPENING_ZOOM; view.eye = null; view.symbols = false; });

describe('map symbols', () => {
  it('rebuilds multi-panel radar geometry when its arc is reconfigured', () => {
    setUp(game.sim, { seed: '1', laydown: [['radar_s', 600, 0]] });
    const scene = new THREE.Scene(), views = createStructureViews(scene, game.sim, labels);
    const radar = game.sim.structures[0];
    game.commands.configureUnit(radar, 'panels', 2);
    game.commands.configureUnit(radar, 'arc', 90);
    views.sync(0);
    const holder = scene.children[0], first = holder.children.find(o => o.isGroup);
    game.commands.configureUnit(radar, 'arc', 60); views.sync(0);
    expect(holder.children.find(o => o.isGroup)).not.toBe(first);
    expect(first.parent).toBeNull();
    views.dispose();
  });

  it('a system shows its friend symbol zoomed out and its model zoomed in, never a symbol from a mast', () => {
    setUp(game.sim, { seed: '1', laydown: [['radar', 600, 0], ['missile', -400, 300]] });
    const scene = new THREE.Scene();
    const views = createStructureViews(scene, game.sim, labels);
    const model = (h) => h.children.find((o) => o.isGroup);
    view.zoom = u(3000); views.sync(0);
    const [radar, missile] = scene.children;
    expect(sprite(radar).visible).toBe(true);
    expect(model(radar).visible).toBe(false);
    expect(sprite(radar).userData.symbol).toBe('friend:radar');
    expect(sprite(missile).userData.symbol).toBe('friend:missile');
    view.zoom = u(300); views.sync(0);
    expect(sprite(radar).visible).toBe(false);
    expect(model(radar).visible).toBe(true);
    view.zoom = u(3000); view.eye = game.sim.structures[1]; views.sync(0);
    expect(sprite(radar).visible).toBe(false);
    expect(model(radar).visible).toBe(true);
    expect(model(missile).visible).toBe(false); // the camera is on its mast
  });

  it("a laser's beam is red and starts at its symbol zoomed out, at its muzzle zoomed in; an RF weapon's is its own colour", () => {
    setUp(game.sim, { seed: '1', laydown: [['laser', 300, 0], ['laser_rfdew', -300, 0]] });
    const scene = new THREE.Scene(), views = createStructureViews(scene, game.sim, labels);
    const [laser, rf] = game.sim.structures, target = { pos: new THREE.Vector3(40, 10, 0) };
    laser.beamTarget = rf.beamTarget = target;
    const beams = () => scene.children.filter((o) => o.name === 'beam');
    const from = (o) => o.geometry.attributes.instanceStart.data.array;
    view.zoom = u(3000); views.sync(0);
    const [red, wide] = beams();
    expect(red.geometry.instanceCount).toBe(1);
    expect(from(red)[1]).toBeCloseTo(laser.pos.y + 0.5); // where its symbol is drawn
    expect(from(red)[3]).toBeCloseTo(target.pos.x); // and on to the target
    const glow = new THREE.Color().fromArray(red.geometry.attributes.instanceColorStart.data.array);
    expect(glow.r).toBeGreaterThan(0.9); expect(glow.g).toBeLessThan(0.3); // red
    expect(new THREE.Color().fromArray(wide.geometry.attributes.instanceColorStart.data.array).getHex()).toBe(rf.def.color);
    expect(scene.children.filter((o) => o.name === 'beam core')).toHaveLength(1); // only the laser has a white-hot core
    view.zoom = u(300); views.sync(0);
    expect(from(red)[1]).toBeGreaterThan(laser.pos.y + 0.5); // from its drawn muzzle, higher up
    laser.beamTarget = null; views.sync(0);
    expect(red.geometry.instanceCount).toBe(0);
  });

  it('a true drone shows a hostile air symbol zoomed out, grey if unseen, and its model zoomed in', () => {
    const d = { type: 'fpv', def: DRONES.fpv, detected: true, hp: 20, uid: 1, heading: 0, bank: 0, pos: new THREE.Vector3(0, 5, 0), launch: new THREE.Vector3() };
    const scene = new THREE.Scene();
    const views = createDroneViews(scene, { drones: [d] }, labels, camera);
    view.zoom = u(3000); views.sync(0);
    const [group] = scene.children;
    expect(sprite(group).visible).toBe(true);
    expect(sprite(group).userData.symbol).toBe('hostile:rotary');
    expect(group.children[0].visible).toBe(false); // the model
    d.detected = false; views.sync(0);
    expect(sprite(group).userData.symbol).toBe('unseen:rotary');
    view.zoom = u(50); d.detected = true; views.sync(0);
    expect(sprite(group).visible).toBe(false);
    expect(group.children[0].visible).toBe(true);
  });

  it('with map symbols off, a drone is its painted model at every zoom, tracked or not, with nothing round it', () => {
    view.symbols = false;
    const d = { type: 'fpv', def: DRONES.fpv, detected: false, hp: 20, uid: 1, heading: 0, bank: 0, pos: new THREE.Vector3(0, 5, 0), launch: new THREE.Vector3() };
    const scene = new THREE.Scene();
    const views = createDroneViews(scene, { drones: [d] }, labels, camera);
    view.zoom = u(3000); views.sync(0);
    const [group] = scene.children, [model] = group.children;
    expect(sprite(group).visible).toBe(false);
    expect(model.visible).toBe(true); // no sensor has it, and it is drawn the same
    expect(group.children.filter((o) => o.isSprite)).toHaveLength(1); // its hidden symbol only: no ring
    d.detected = true; views.sync(0);
    expect(model.visible).toBe(true);
    expect(sprite(group).visible).toBe(false);
  });

  it('requests the visible drone artwork at opening zoom and skips downloads in symbol mode', () => {
    const d = { type: 'fpv', def: DRONES.fpv, detected: true, hp: 20, uid: 1, heading: 0, pos: new THREE.Vector3(), launch: new THREE.Vector3() };
    const assets = { request: vi.fn(() => Promise.resolve()), instantiate: () => null };
    const views = createDroneViews(new THREE.Scene(), { drones: [d] }, labels, camera, assets);
    camera.position.set(0, 300, 380); camera.lookAt(d.pos); view.zoom = OPENING_ZOOM;
    views.sync(0);
    expect(assets.request).not.toHaveBeenCalled();
    view.symbols = false; views.sync(0);
    expect(assets.request).toHaveBeenCalledWith('fpv');
    views.dispose();
  });

  it('a track takes the hostile frame once classified, sharing one texture per symbol', () => {
    const tr = (id) => ({ id, short: `T${id}`, status: 'confirmed', airframe: 'Unknown', estErr: 20, est: { east: 100 * id, north: 0, up: 50 } });
    const net = { tracks: new Map([[1, tr(1)], [2, tr(2)]]), bearingCandidates: () => [] };
    const scene = new THREE.Scene();
    const beliefs = createBeliefViews(scene, net, createLabels(document.createElement('div'), camera));
    beliefs.update();
    const [a, b] = scene.children.filter((o) => sprite(o)).map(sprite);
    expect(a.userData.symbol).toBe('unknown:uav');
    expect(a.material.map).toBe(b.material.map);
    net.tracks.get(1).airframe = 'Multirotor';
    net.tracks.get(2).airframe = 'Fixed wing';
    beliefs.update();
    expect(a.userData.symbol).toBe('hostile:rotary');
    expect(b.userData.symbol).toBe('hostile:uav');
    net.tracks.get(2).status = 'tentative';
    beliefs.update();
    expect(b.userData.symbol).toBe('pending:uav');
    expect(a.visible).toBe(true);
    view.symbols = false; beliefs.update();
    expect(a.visible).toBe(false); // the real drone is drawn, so the track is its ring and name tag
    view.truth = false; beliefs.update();
    expect(a.visible).toBe(true); // nothing else would show it
    view.truth = true;
  });

  it('draws every symbol with a frame and an icon', async () => {
    vi.resetModules();
    const calls = [];
    HTMLCanvasElement.prototype.getContext = () => new Proxy({}, { get: (t, k) => (k in t ? t[k] : (...args) => calls.push([k, ...args])) });
    const { symbolSprite } = await import('../src/render/symbols.js');
    for (const kind of ['radar', 'rf', 'camera', 'acoustic', 'jammer', 'interceptor', 'missile', 'gun', 'laser']) symbolSprite(`friend:${kind}`, 0);
    for (const key of ['hostile:rotary', 'unseen:uav', 'unknown:uav', 'pending:uav']) symbolSprite(key, 0);
    const texts = calls.filter(([k]) => k === 'fillText').map(([, text]) => text);
    expect(texts).toEqual(['RAD', 'RF', 'EO', 'ACU', 'EW', 'GUN', 'LSR']);
    expect(calls.filter(([k]) => k === 'stroke')).toHaveLength(13);
    expect(calls.filter(([k]) => k === 'setLineDash')).toHaveLength(1); // only the pending frame is dashed
    calls.length = 0;
    for (const def of Object.values(STRUCTURES)) symbolSprite(`friend:${def.kind}`, 0); // every kind in the catalogue, not just these
    expect(calls.filter(([k, text]) => k === 'fillText' && text === '?')).toEqual([]);
  });
});
