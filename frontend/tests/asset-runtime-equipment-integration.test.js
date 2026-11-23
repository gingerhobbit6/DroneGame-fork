// @vitest-environment jsdom
import { Group, PerspectiveCamera, Vector3, Box3 } from 'three';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { STRUCTURES, SYSTEM_UNIT_M, WORLD } from '../src/sim/config/index.js';
import { createAssetLibrary } from '../src/render/asset-library.js';
import { prepareAssetTemplate } from '../src/render/asset-instance.js';
import { createStructureModel } from '../src/render/structure-model.js';
import { CARRIER_ATTACHMENTS } from '../src/render/carrier-attachments.js';
import { createReplayStructures } from '../src/render/replay-structures.js';
import { TRUE_UNIT } from '../src/render/system-parts.js';
import { view } from '../src/render/view.js';
import { carrierFixture, equipmentFixture } from './support/equipment-fixtures.js';

const fixtureRegistry = vi.hoisted(() => ({ entries: {} }));
vi.mock('../src/render/asset-library.js', async importOriginal => {
  const original = await importOriginal();
  return { ...original, assetSpec: id => fixtureRegistry.entries[id] ?? original.assetSpec(id) };
});
let camera, templates, libraries;
beforeEach(() => {
  HTMLCanvasElement.prototype.getContext = () => null;
  Object.assign(view, { modelDetail: true, zoom: .001, symbols: false, eye: null, labels: true });
  camera = new PerspectiveCamera(55, 1, .01, 1000);
  camera.position.set(1, 2, 4); camera.lookAt(0, .6, 0); camera.updateMatrixWorld();
  const sources = { camera: equipmentFixture(), camera_l: equipmentFixture(), radar: equipmentFixture(),
    radar_s: equipmentFixture('mast', true), laser: equipmentFixture('fixed', false, true),
    jammer_neo: equipmentFixture('operator'), boxer: carrierFixture() };
  fixtureRegistry.entries = Object.fromEntries(Object.entries(sources).map(([id, source]) => [id, source.spec]));
  templates = Object.fromEntries(Object.entries(sources).map(([id, source]) => [id, prepareAssetTemplate(source.scene, source.spec)]));
  libraries = [];
});
afterEach(() => {
  for (const library of libraries) library.dispose();
  for (const template of Object.values(templates)) template.dispose();
  fixtureRegistry.entries = {}; vi.restoreAllMocks();
});

function makeLibrary(maxInstances = 64) {
  const assets = createAssetLibrary({ registry: fixtureRegistry.entries, maxInstances, load: async id => templates[id] });
  libraries.push(assets); return assets;
}
async function setup(def, { ready = true, maxInstances = 64 } = {}) {
  const assets = makeLibrary(maxInstances);
  if (ready) await Promise.all([def.id, def.vehicle].filter(Boolean).map(id => assets.request(id)));
  const model = createStructureModel(def, assets), s = { def, pos: new Vector3(), heading: .3, aim: 1.1 };
  const sync = overrides => model.sync({ s, camera, unit: TRUE_UNIT, ...overrides });
  sync(); return { model, assets, s, sync, fallback: model.group.children[0] };
}

describe('detailed equipment composition', () => {
  it('places a detailed head at custom physical mast height while keeping zoom compression and ignoring modelScale', async () => {
    const def = { ...STRUCTURES.camera_l, mount: 22, modelScale: 5 };
    const { model, fallback, sync } = await setup(def), handle = model.equipmentHandle;
    expect(handle).not.toBeNull(); expect(model.handle).toBe(handle);
    expect(handle.root.scale.x).toBeCloseTo(1 / WORLD.metresPerUnit);
    expect(handle.parts.head.position.y).toBeCloseTo(22);
    expect(handle.parts.head.getWorldPosition(new Vector3()).y).toBeCloseTo(22 / WORLD.metresPerUnit);
    expect(handle.parts.equipment.support.visible).toBe(false);
    expect(fallback.visible).toBe(true); expect(fallback.scale.x).toBe(TRUE_UNIT);
    expect(fallback.children.filter(node => node.isGroup)[0].visible).toBe(false);
    sync({ unit: TRUE_UNIT * 4 });
    expect(handle.parts.head.position.y).toBeCloseTo(.44 + (22 - .44) / 2);
    expect(handle.root.scale.x).toBeCloseTo(4 / WORLD.metresPerUnit);
    expect(def.mount).toBe(22); expect(def.modelScale).toBe(5);
    model.dispose();
  });

  it('checks visibility at the head of a tall mast when its foot is outside the frustum', async () => {
    camera.position.set(0, 2, .4); camera.lookAt(0, 2, 0); camera.updateMatrixWorld();
    const { model } = await setup({ ...STRUCTURES.camera, mount: 40 });
    expect(model.equipmentHandle).not.toBeNull(); model.dispose();
  });

  it('fits a sensor to the carrier mast and keeps aim and emitter positions in the same frame', async () => {
    const { model, s, fallback } = await setup({ ...STRUCTURES.camera, vehicle: 'boxer', mount: 8 });
    expect(model.handles).toHaveLength(2); expect(model.handle.spec).toBe(fixtureRegistry.entries.boxer);
    const equipment = model.equipmentHandle;
    expect(equipment.parts.head.position.y).toBeCloseTo(8);
    expect(equipment.parts.head.position.z).toBeCloseTo(-.85 * SYSTEM_UNIT_M);
    expect(equipment.parts.head.rotation.y).toBeCloseTo(s.aim - s.heading);
    expect(fallback.children.filter(node => node.isMesh && node.name !== 'foot').every(node => !node.visible)).toBe(true);
    const origin = new Vector3(); expect(model.emitterPosition(origin)).toBe(true);
    expect(origin.distanceTo(equipment.parts.emitter.getWorldPosition(new Vector3()))).toBeLessThan(1e-9);
    expect(origin.y).toBeCloseTo((8 + .3) / WORLD.metresPerUnit);
    model.dispose();
  });

  it.each(['fixed', 'operator'])('retains the complete %s model on the ground and fits it correctly to a carrier', async mode => {
    const id = mode === 'fixed' ? 'laser' : 'jammer_neo', def = { ...STRUCTURES[id], modelScale: 4 };
    const first = await setup(def), handle = first.model.equipmentHandle;
    expect(handle.parts.equipment.support.visible).toBe(true);
    expect(first.fallback.visible).toBe(false); expect(handle.parts.head.position.y).toBe(1.2);
    expect(handle.root.scale.x).toBeCloseTo(1 / WORLD.metresPerUnit);
    const bounds = new Box3().setFromObject(handle.root, true);
    expect(bounds.min.y).toBeCloseTo(0);
    first.model.dispose();
    const second = await setup({ ...def, vehicle: 'boxer' }), fitted = second.model.equipmentHandle;
    const roof = CARRIER_ATTACHMENTS.boxer[1];
    expect(fitted.parts.equipment.support.visible).toBe(false);
    expect(fitted.parts.head.position.y).toBeCloseTo(roof + (mode === 'operator' ? 1.2 : 0));
    if (mode === 'operator') {
      fitted.root.updateMatrixWorld(true);
      const operator = new Box3().setFromObject(fitted.parts.head, true);
      expect(operator.min.y).toBeCloseTo(roof / WORLD.metresPerUnit);
    }
    second.model.dispose();
  });

  it('uses the configured sector panel count and bearing without spinning an IRIS housing', async () => {
    const { model, s, sync } = await setup({ ...STRUCTURES.radar_s, panels: 3, arc: 120, facing: 90 });
    s.point = { az: 90 }; sync({ real: 2 });
    const equipment = model.equipmentHandle.parts.equipment;
    expect(equipment.panelCopies).toHaveLength(3);
    expect(model.parts.head.rotation.y).toBeCloseTo(Math.PI / 2 - s.heading);
    const middleDirection = new Vector3(0, 0, 1).transformDirection(equipment.panelCopies[1].matrixWorld);
    model.group.updateMatrixWorld(true);
    middleDirection.set(0, 0, 1).transformDirection(equipment.panelCopies[1].matrixWorld);
    expect(middleDirection.x).toBeCloseTo(1); expect(middleDirection.z).toBeCloseTo(0);
    model.dispose();
    const iris = await setup(STRUCTURES.radar), originalAngle = iris.model.parts.head.rotation.y;
    iris.sync({ real: 4 }); iris.sync({ real: 4 });
    expect(iris.model.parts.spin).toBeNull(); expect(iris.model.parts.head.rotation.y).toBe(originalAngle);
    iris.model.dispose();
  });

  it('retains fallback while loading, toggles both detail handles off, and restores clean instances', async () => {
    const { model, assets, fallback, sync } = await setup({ ...STRUCTURES.camera, vehicle: 'boxer', mount: 9 }, { ready: false });
    expect(model.handles).toHaveLength(0); expect(fallback.visible).toBe(true);
    await Promise.all(['camera', 'boxer'].map(id => assets.request(id))); sync();
    const oldHandles = [...model.handles]; expect(oldHandles).toHaveLength(2); expect(assets.stats().instances).toBe(2);
    view.modelDetail = false; sync();
    expect(model.handles).toHaveLength(0); expect(assets.stats().instances).toBe(0);
    expect(oldHandles.every(handle => handle.root.parent === null)).toBe(true);
    expect(fallback.children.filter(node => node.isGroup)[0].visible).toBe(true);
    view.modelDetail = true; sync(); expect(assets.stats().instances).toBe(2);
    expect(model.handles.every(handle => !oldHandles.includes(handle))).toBe(true);
    model.dispose(); expect(assets.stats().instances).toBe(0);
  });

  it('keeps procedural equipment when the carrier consumes the last instance slot', async () => {
    const { model, assets, fallback } = await setup({ ...STRUCTURES.camera, vehicle: 'boxer', mount: 8 }, { maxInstances: 1 });
    expect(model.handles).toHaveLength(1); expect(model.equipmentHandle).toBeNull();
    expect(fallback.children.filter(node => node.isGroup)[0].visible).toBe(true);
    expect(assets.stats().instances).toBe(1); model.dispose(); expect(assets.stats().instances).toBe(0);
  });

  it('uses the procedural deck until the detailed carrier arrives, then seats the same equipment instance', async () => {
    const assets = makeLibrary(); await assets.request('laser');
    const def = { ...STRUCTURES.laser, vehicle: 'boxer' }, model = createStructureModel(def, assets);
    const s = { def, pos: new Vector3(), heading: 0, aim: 0 }, sync = () => model.sync({ s, camera, unit: TRUE_UNIT });
    sync(); const equipment = model.equipmentHandle;
    expect(model.handles).toHaveLength(1);
    expect(equipment.parts.head.position.y).toBeCloseTo(1.14 * SYSTEM_UNIT_M);
    await assets.request('boxer'); sync();
    expect(model.handles).toHaveLength(2); expect(model.equipmentHandle).toBe(equipment);
    expect(equipment.parts.head.position.y).toBeCloseTo(CARRIER_ATTACHMENTS.boxer[1] - equipment.parts.equipment.headMinY);
    model.dispose(); expect(assets.stats().instances).toBe(0);
  });
});

it('uses both detailed handles and the mounted emitter through the replay adapter, then releases them on removal', async () => {
  const assets = makeLibrary(), made = [], instantiate = assets.instantiate;
  assets.instantiate = (...args) => { const handle = instantiate(...args); if (handle) made.push(handle); return handle; };
  await Promise.all(['laser', 'boxer'].map(id => assets.request(id)));
  const parent = new Group(), labels = { make: () => document.createElement('span'), place: vi.fn() };
  const replay = createReplayStructures(parent, labels, assets);
  const record = { id: 'recorded', short: 'LAS', mode: 'Engage', x: 0, y: 0, z: 0, heading: .3, aim: 1.1,
    target: 42, wheelTravelMetres: 5, visual: { id: 'laser', vehicle: 'boxer' } };
  const states = replay.show([record], [], camera, 3);
  expect(made).toHaveLength(2); expect(assets.stats().instances).toBe(2);
  const carrier = made.find(handle => handle.root.name === 'model:boxer'), equipment = made.find(handle => handle.root.name === 'model:laser');
  expect(carrier.motions[0].object.rotation.x).toBeCloseTo(5 / .48 % (Math.PI * 2));
  expect(equipment.motions[0].object.rotation.y).toBeCloseTo(9 % (Math.PI * 2));
  expect(states[0].beamOrigin.distanceTo(equipment.parts.emitter.getWorldPosition(new Vector3()))).toBeLessThan(1e-9);
  replay.show([record], [], camera, 1);
  expect(equipment.motions[0].object.rotation.y).toBeCloseTo(3);
  replay.show([], [], camera, 2); expect(assets.stats().instances).toBe(0);
  expect(parent.children).toHaveLength(0); replay.clear();
});
