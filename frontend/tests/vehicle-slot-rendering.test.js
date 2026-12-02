// @vitest-environment jsdom
import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { afterAll, afterEach, beforeAll, beforeEach, describe, expect, it, vi } from 'vitest';
import { Box3, Group, PerspectiveCamera, Raycaster, Texture, Vector3 } from 'three';
import { mountSettings, slotFor, slotsFor, STRUCTURES, SYSTEM_UNIT_M, VEHICLE_MOUNTS, WORLD } from '../src/sim/config/index.js';
import { createAssetLibrary } from '../src/render/asset-library.js';
import { parseRuntimeAsset } from '../src/render/asset-loader.js';
import { createStructureModel, structureAssetId } from '../src/render/structure-model.js';
import { carrierViews } from '../src/render/carrier-views.js';
import { createReplayStructures } from '../src/render/replay-structures.js';
import { createVehicleLoadoutModel } from '../src/render/vehicle-loadout-model.js';
import { createEyeView } from '../src/render/eye-view.js';
import { TRUE_UNIT } from '../src/render/system-parts.js';
import { view } from '../src/render/view.js';

const images = { load(_url, onLoad) { const texture = new Texture({ width: 256, height: 256 }); queueMicrotask(() => onLoad(texture)); return texture; } };
const axis = new Vector3(0, 1, 0), position = new Vector3(2, .4, -3);
let assets, camera, models;
beforeAll(() => vi.stubGlobal('self', { URL }));
afterAll(() => vi.unstubAllGlobals());
beforeEach(() => {
  HTMLCanvasElement.prototype.getContext = () => null;
  Object.assign(view, { modelDetail: true, symbols: false, zoom: .001, labels: true, eye: null });
  assets = createAssetLibrary({ maxResident: 16, load: async (id, spec) => {
    const bytes = readFileSync(join(import.meta.dirname, '../public/game-assets', `${id}.glb`));
    const buffer = new Uint8Array(bytes.length); buffer.set(bytes);
    return parseRuntimeAsset(buffer.buffer, spec, { textureLoader: images });
  } });
  camera = new PerspectiveCamera(55, 1, .01, 1000);
  camera.position.copy(position).add(new Vector3(.5, .8, 2)); camera.lookAt(position); camera.updateMatrixWorld();
  models = [];
});
afterEach(() => { models.forEach(model => model.dispose()); assets.dispose(); view.modelDetail = true; view.eye = null; });

function composite(vehicle, assignments, carrierId = 'shared') {
  const holder = new Group(); holder.position.copy(position);
  const records = assignments.map(([mountSlot, id], index) => {
    const def = { ...STRUCTURES[id], ...mountSettings(vehicle, mountSlot, id), vehicle, carrierId, mountSlot };
    const model = createStructureModel(def, assets); holder.add(model.group); models.push(model);
    return { nodeId: `${carrierId}-${index}`, def, pos: position.clone(), model, heading: .63, aim: 1.27 };
  });
  const sync = (unit = TRUE_UNIT, survivors = records) => {
    const owners = carrierViews(survivors, view.eye);
    for (const s of survivors) s.model.sync({ s, camera, unit, selected: true,
      renderHull: owners.get(s).renderHull, visible: !owners.get(s).hidden });
    holder.updateMatrixWorld(true);
  };
  return { holder, records, sync };
}
const countNamed = (root, name) => { let count = 0; root.traverse(node => { if (node.name === name) count++; }); return count; };

describe('actual equipment at named carrier slots', () => {
  it('uses physical compact and main support diameters while retaining legacy carrier supports', () => {
    const cases = [['sensor_front', .05], ['primary', .12], [undefined, .352]];
    for (const [mountSlot, diameter] of cases) {
      const def = { ...STRUCTURES.camera_s, vehicle: 'hilux', mountSlot, mount: 3 };
      const model = createStructureModel(def, null); models.push(model);
      const s = { def, pos: new Vector3(), heading: 0, aim: 0 };
      const riser = model.group.children[0].children.filter(node => node.isGroup)[1];
      for (const scale of [1, 4]) {
        model.sync({ s, camera, unit: TRUE_UNIT * scale });
        model.group.updateMatrixWorld(true);
        const bounds = new Box3().setFromObject(riser, true), size = bounds.getSize(new Vector3());
        expect(Math.max(size.x, size.z) * WORLD.metresPerUnit / scale).toBeCloseTo(diameter, 6);
        if (mountSlot) expect(bounds.min.y * WORLD.metresPerUnit / scale).toBeCloseTo(slotFor('hilux', mountSlot).position[1], 6);
      }
    }
  });

  it.each(Object.keys(VEHICLE_MOUNTS))('%s has one hull and contact at every occupied sensor slot at both display scales', async vehicle => {
    const assetId = structureAssetId({ vehicle });
    await Promise.all([assetId, 'camera_s'].map(id => assets.request(id)));
    const slots = slotsFor(vehicle).filter(slot => slot.role !== 'light');
    const { holder, records, sync } = composite(vehicle, slots.map(slot => [slot.id, 'camera_s']));
    for (const scale of [1, 4]) {
      sync(TRUE_UNIT * scale);
      expect(countNamed(holder, `model:${assetId}`)).toBe(1);
      expect(countNamed(holder, 'model:camera_s')).toBe(slots.length);
      expect(assets.stats().instances).toBe(slots.length + 1);
      const hull = holder.getObjectByName(`model:${assetId}`);
      for (const s of records) {
        const slot = slotFor(vehicle, s.def.mountSlot), [x, deck, z] = slot.position;
        const height = deck + (s.def.mount - deck) / Math.sqrt(scale);
        const expected = new Vector3(x, height, z).multiplyScalar(scale / WORLD.metresPerUnit).applyAxisAngle(axis, s.heading).add(position);
        expect(s.model.parts.head.getWorldPosition(new Vector3()).distanceTo(expected)).toBeLessThan(1e-7);
        const origin = new Vector3(x, 20, z).multiplyScalar(scale / WORLD.metresPerUnit).applyAxisAngle(axis, s.heading).add(position);
        const hit = new Raycaster(origin, new Vector3(0, -1, 0)).intersectObject(hull, true)[0];
        expect(hit, `${vehicle}/${slot.id} has real supporting bodywork`).toBeDefined();
        const riser = s.model.group.children[0].children.filter(node => node.isGroup)[1];
        const pole = new Box3().setFromObject(riser, true);
        expect(Math.abs(pole.min.y - hit.point.y) * WORLD.metresPerUnit / scale).toBeLessThan(.005);
      }
    }
  });

  it('keeps occupied head positions and one fallback body during loading, failure and a detail toggle', async () => {
    const loadout = composite('hilux', [['primary', 'jammer'], ['sensor_front', 'camera_s'], ['sensor_rear', 'rf_s']]);
    loadout.sync();
    const before = loadout.records.map(s => s.model.parts.head.position.clone().multiplyScalar(SYSTEM_UNIT_M));
    expect(assets.stats().instances).toBe(0);
    const feet = () => loadout.records.filter(s => s.model.group.children[0].getObjectByName('foot').visible);
    expect(feet()).toHaveLength(1);
    await Promise.all(['hilux', 'jammer', 'camera_s', 'rf_s'].map(id => assets.request(id))); loadout.sync();
    expect(assets.stats().instances).toBe(4);
    loadout.records.forEach((s, index) => expect(s.model.parts.head.position.distanceTo(before[index])).toBeLessThan(1e-7));
    view.modelDetail = false; loadout.sync();
    expect(assets.stats().instances).toBe(0); expect(feet()).toHaveLength(1);
    loadout.records.forEach((s, index) => expect(s.model.parts.head.position.clone().multiplyScalar(SYSTEM_UNIT_M).distanceTo(before[index])).toBeLessThan(1e-7));
  });

  it('mounts independent gun heads and emitters without the source pickup, including the second Jackal pedestal', async () => {
    const { holder, records, sync } = composite('jackal', [['primary', 'gun_s'], ['light', 'gun_s']]);
    records[0].aim = .2; records[1].aim = 1.5; sync();
    const fallbackOrigins = records.map(s => {
      const out = new Vector3(); expect(s.model.emitterPosition(out)).toBe(true); return out;
    });
    expect(fallbackOrigins[0].distanceTo(fallbackOrigins[1])).toBeGreaterThan(.05);
    await Promise.all(['jackal', 'gun_s'].map(id => assets.request(id))); sync();
    expect(countNamed(holder, 'model:jackal')).toBe(1); expect(countNamed(holder, 'model:gun_s')).toBe(2);
    const emitters = records.map(s => {
      const handle = s.model.equipmentHandle;
      expect(handle.root.children[0].visible).toBe(false);
      expect(handle.parts.head.parent).toBe(handle.root);
      expect(handle.parts.head.rotation.y).toBeCloseTo(s.aim - s.heading);
      const out = new Vector3(); expect(s.model.emitterPosition(out)).toBe(true); return out;
    });
    expect(emitters[0].distanceTo(emitters[1])).toBeGreaterThan(.05);
    const secondary = records[1].model;
    expect(secondary.group.getObjectByName('light_mount_pedestal')).toBeDefined();
    expect(new Box3().setFromObject(secondary.parts.head, true).min.y).toBeCloseTo(position.y + 2 / WORLD.metresPerUnit);
    expect(assets.stats().instances).toBe(3);
  });

  it.each(['jammer_jupiter', 'jammer_sf', 'radar_giraffe'])('detaches %s without its original vehicle and preserves static or spinning orientation', async id => {
    await Promise.all(['mansv', id].map(key => assets.request(key)));
    const { records, sync } = composite('mansv', [['primary', id]]); sync();
    const model = records[0].model, payload = model.equipmentHandle.parts.payload;
    expect(payload).toBeDefined(); expect(model.equipmentHandle.root.children[0].visible).toBe(false);
    const bottom = new Box3().setFromObject(payload.node, true).min.y;
    const expected = id === 'radar_giraffe' ? 4 : slotFor('mansv', 'primary').position[1];
    expect(bottom).toBeCloseTo(position.y + expected / WORLD.metresPerUnit, 6);
    expect(!!model.parts.spin).toBe(id === 'radar_giraffe');
    const turn = payload.node.rotation.y; records[0].aim = 2; sync();
    expect(payload.node.rotation.y).toBe(turn); // omni equipment does not track weapon aim
  });

  it('transfers a hull to a survivor and hides the complete shared carrier in mast view', async () => {
    await Promise.all(['hilux', 'camera_s', 'rf_s'].map(id => assets.request(id)));
    const loadout = composite('hilux', [['primary', 'camera_s'], ['sensor_front', 'rf_s']]); loadout.sync();
    loadout.records[0].model.dispose(); loadout.holder.remove(loadout.records[0].model.group);
    loadout.sync(TRUE_UNIT, [loadout.records[1]]);
    expect(countNamed(loadout.holder, 'model:hilux')).toBe(1); expect(assets.stats().instances).toBe(2);
    view.eye = loadout.records[1]; loadout.sync(TRUE_UNIT, [loadout.records[1]]);
    expect(assets.stats().instances).toBe(0); expect(loadout.records[1].model.group.visible).toBe(false);
  });

  it('renders the placement preview with precisely the selected slots and releases it cleanly', async () => {
    await Promise.all(['hilux', 'camera_s', 'rf_s'].map(id => assets.request(id)));
    const preview = createVehicleLoadoutModel('hilux', [{ slot: 'primary', system: 'camera_s' }, { slot: 'sensor_front', system: 'camera_s', settings: { mount: 2.3 } }], assets);
    models.push(preview); preview.group.position.copy(position);
    preview.sync({ position, camera, unit: TRUE_UNIT });
    expect(countNamed(preview.group, 'model:hilux')).toBe(1); expect(countNamed(preview.group, 'model:camera_s')).toBe(2);
    const heads = []; preview.group.traverse(node => { if (node.name === 'equipment_head') heads.push(node); });
    expect(heads.find(node => node.position.x < 0).position.y).toBeCloseTo(2.3);
    expect(assets.stats().instances).toBe(3);
    preview.dispose(); expect(assets.stats().instances).toBe(0);
  });
});

it('moves the mast camera between actual slot origins at physical scale despite map enlargement', () => {
  const records = ['sensor_front', 'sensor_rear'].map(mountSlot => ({
    nodeId: mountSlot, def: { ...STRUCTURES.camera_s, vehicle: 'hilux', carrierId: 'one', mountSlot, mount: 2.3 },
    pos: position.clone(), heading: Math.PI / 2,
  }));
  const controls = { target: new Vector3(), enabled: true };
  const eyes = createEyeView(camera, controls, { structures: records, drones: [], state: {} }, document.createElement('canvas'));
  view.zoom = 100;
  for (const s of records) {
    view.eye = s; expect(eyes.update()).toBe(true);
    const slot = slotFor('hilux', s.def.mountSlot);
    const expected = new Vector3(slot.position[0], 2.3 + 2, slot.position[2])
      .divideScalar(WORLD.metresPerUnit).applyAxisAngle(axis, s.heading).add(position);
    expect(camera.position.distanceTo(expected)).toBeLessThan(1e-8);
  }
  view.eye = null; eyes.update(); expect(controls.enabled).toBe(true);
});

it('replays only recorded slots with one hull after the live loadout disappears or changes', async () => {
  await Promise.all(['hilux', 'camera_s', 'rf_s'].map(id => assets.request(id)));
  const parent = new Group(), labels = { make: () => document.createElement('span'), place: vi.fn() };
  const replay = createReplayStructures(parent, labels, assets); models.push({ dispose: () => replay.clear() });
  const records = [['primary', 'camera_s'], ['sensor_front', 'rf_s']].map(([mountSlot, id], index) => ({
    id: `saved-${index}`, short: id, mode: 'Ready', x: position.x, y: position.y, z: position.z, heading: .63, aim: 1.27,
    wheelTravelMetres: 5, visual: { id, vehicle: 'hilux', carrierId: 'saved-vehicle', mountSlot, mount: slotFor('hilux', mountSlot).height },
  }));
  replay.show(records, [], camera, 2);
  expect(countNamed(parent, 'model:hilux')).toBe(1); expect(assets.stats().instances).toBe(3);
  const oldPose = parent.getObjectByName('model:rf_s').getObjectByName('equipment_head').position.toArray();
  replay.show(records, [{ nodeId: records[1].id, def: STRUCTURES.laser, pos: new Vector3(50, 0, 50) }], camera, 2);
  expect(parent.getObjectByName('model:rf_s').getObjectByName('equipment_head').position.toArray()).toEqual(oldPose);
  replay.show([records[1]], [], camera, 2);
  expect(countNamed(parent, 'model:hilux')).toBe(1); expect(assets.stats().instances).toBe(2);
  replay.show([], [], camera, 2); expect(assets.stats().instances).toBe(0);
});
