import { Box3, BoxGeometry, Group, Mesh, MeshBasicMaterial, PerspectiveCamera, Vector3 } from 'three';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { DRONES, STRUCTURES, SYSTEM_UNIT_M, WORLD } from '../src/sim/config/index.js';
import { assetSpec } from '../src/render/asset-library.js';
import { createModelVisual, modelDetailVisible } from '../src/render/model-visual.js';
import { createStructureModel, structureAssetId } from '../src/render/structure-model.js';
import { drawScale } from '../src/render/drone-models.js';
import { drawnUnit, TRUE_UNIT } from '../src/render/system-parts.js';
import { droneSymbol, trackSymbol } from '../src/render/symbols.js';
import { OPENING_ZOOM, view } from '../src/render/view.js';

const position = new Vector3();
let camera;
beforeEach(() => {
  view.modelDetail = true;
  camera = new PerspectiveCamera(55, 1, .01, 10000);
  camera.position.set(0, 1, 2); camera.lookAt(position); camera.updateMatrixWorld();
});
afterEach(() => { view.modelDetail = true; vi.restoreAllMocks(); });

function library(ready = true) {
  const handles = [];
  return {
    handles, request: vi.fn(() => Promise.resolve(true)),
    instantiate: vi.fn(id => {
      if (!ready) return null;
      const spec = assetSpec(id), root = new Group(), head = new Group();
      const size = new Vector3(...spec.max).sub(new Vector3(...spec.min));
      const mesh = new Mesh(new BoxGeometry(size.x, size.y, size.z), new MeshBasicMaterial());
      if (spec.category === 'vehicle') mesh.position.y = size.y / 2;
      root.add(mesh, head);
      const handle = { root, spec, motions: [], parts: { head, spin: null, yawOffset: 0 },
        release: vi.fn(() => { root.removeFromParent(); mesh.geometry.dispose(); mesh.material.dispose(); }) };
      handles.push(handle); return handle;
    }),
  };
}

describe('shared live model detail', () => {
  it('requests no model outside the view or below its physical projected size', () => {
    const assets = library(false), detail = createModelVisual(new Group(), assets);
    camera.position.set(0, 200, 2000); camera.lookAt(position);
    expect(detail.sync({ id: 'camm', position, camera })).toBeNull();
    expect(assets.request).not.toHaveBeenCalled();
    camera.position.set(0, 1, 2); camera.lookAt(position);
    expect(modelDetailVisible(assetSpec('camm'), new Vector3(500, 0, 0), camera)).toBe(false);
    detail.sync({ id: 'camm', position, camera });
    expect(assets.request).toHaveBeenCalledWith('camm');
  });

  it('reuses one hierarchy until identity/visibility changes, then releases it', () => {
    const assets = library(), parent = new Group(), detail = createModelVisual(parent, assets);
    for (let i = 0; i < 20; i++) detail.sync({ id: 'camm', position, camera, seconds: .02 });
    expect(assets.instantiate).toHaveBeenCalledTimes(1); expect(parent.children).toHaveLength(1);
    detail.sync({ id: 'camm', position, camera, unseen: true });
    expect(assets.handles[0].release).toHaveBeenCalledOnce();
    view.modelDetail = false;
    detail.sync({ id: 'camm', position, camera, unseen: true });
    expect(parent.children).toHaveLength(0); expect(assets.handles[1].release).toHaveBeenCalledOnce();
    detail.dispose(); expect(assets.handles[1].release).toHaveBeenCalledOnce();
  });

  it('retains fallback after a rejected download and retries requests while paused', async () => {
    const assets = library(false), detail = createModelVisual(new Group(), assets);
    assets.request.mockRejectedValue(new Error('404'));
    let now = 100; vi.spyOn(performance, 'now').mockImplementation(() => now);
    expect(detail.sync({ id: 'camm', position, camera, seconds: 0 })).toBeNull();
    await Promise.resolve(); now = 1200;
    detail.sync({ id: 'camm', position, camera, seconds: 0 });
    await Promise.resolve(); expect(assets.request).toHaveBeenCalledTimes(2);
  });
});

describe('mounted and complete vehicles', () => {
  it('requests the carrier and its sensor artwork at the opening map zoom', () => {
    const assets = library(false), def = { ...STRUCTURES.radar, vehicle: 'hilux' };
    const model = createStructureModel(def, assets);
    camera.position.set(0, 300, 380); camera.lookAt(position);
    model.sync({ s: { def, pos: position.clone() }, camera, unit: drawnUnit(OPENING_ZOOM) });
    expect(assets.request).toHaveBeenCalledWith('hilux');
    expect(assets.request).toHaveBeenCalledWith('radar');
    model.dispose();
  });

  it('uses the existing THeMIS artwork for both names', () => {
    expect(structureAssetId({ vehicle: 'themis' })).toBe('mule');
    expect(structureAssetId({ vehicle: 'mule' })).toBe('mule');
  });

  it('uses metre-authored dimensions and turns the head independently of the hull', () => {
    const assets = library(), def = { ...STRUCTURES.gun_skyranger, modelScale: 2 };
    const model = createStructureModel(def, assets), s = { def, pos: position.clone(), heading: .5, aim: 1.4 };
    model.sync({ s, camera, unit: TRUE_UNIT });
    expect(model.handle.root.scale.x).toBeCloseTo(1 / WORLD.metresPerUnit);
    expect(model.handle.root.rotation.y).toBe(.5);
    expect(model.parts.head.rotation.y).toBeCloseTo(.9);
    const bounds = new Box3().setFromObject(model.handle.root);
    expect(bounds.min.y).toBeCloseTo(0);
    expect(model.handle.root.scale.x).toBe(TRUE_UNIT / SYSTEM_UNIT_M);
    model.dispose(); expect(assets.handles[0].release).toHaveBeenCalledOnce();
  });

  it('replaces a carrier body while retaining its configured procedural equipment', () => {
    const assets = library(), def = { ...STRUCTURES.camera, vehicle: 'boxer', mount: 8 };
    const model = createStructureModel(def, assets), s = { def, pos: position.clone(), heading: .2, aim: .8 };
    model.sync({ s, camera, unit: TRUE_UNIT });
    expect(model.handle.spec).toBe(assetSpec('boxer'));
    expect(model.parts.base.every(part => !part.visible)).toBe(true);
    expect(model.parts.head.parent.visible).toBe(true);
    expect(model.parts.head.rotation.y).toBeCloseTo(.6);
    view.modelDetail = false; model.sync({ s, camera, unit: TRUE_UNIT });
    expect(model.parts.base.every(part => part.visible)).toBe(true);
    model.dispose();
  });

  it('uses the adjustable model for custom mast heights', () => {
    const def = STRUCTURES.radar_giraffe;
    expect(structureAssetId(def)).toBe('radar_giraffe');
    expect(structureAssetId({ ...def, mount: def.mount + 3 })).toBeNull();
  });

  it('places a visual emitter in the detailed head frame without changing physical figures', () => {
    const assets = library(), def = { ...STRUCTURES.laser_s }, holder = new Group();
    const model = createStructureModel(def, assets), s = { def, pos: new Vector3(0, 0, 0), heading: .4, aim: 1 };
    holder.position.set(2, 3, 4); holder.add(model.group);
    model.sync({ s, camera, unit: TRUE_UNIT });
    const emitter = new Group(); emitter.position.set(0, 3, 1);
    model.parts.head.add(emitter); model.parts.emitter = emitter;
    const at = new Vector3();
    expect(model.emitterPosition(at)).toBe(true);
    expect(at.x).toBeCloseTo(2 + Math.sin(1) / WORLD.metresPerUnit);
    expect(at.y).toBeCloseTo(3 + 3 / WORLD.metresPerUnit);
    expect(at.z).toBeCloseTo(4 + Math.cos(1) / WORLD.metresPerUnit);
    expect(def.muzzleY).toBe(STRUCTURES.laser_s.muzzleY);
    model.dispose(); expect(model.emitterPosition(at)).toBe(false);
  });
});

it('uses the drawn footprint of drones, vehicles and sensors when deciding detail visibility', () => {
  camera.position.set(0, 300, 380); camera.lookAt(position);
  for (const [id, scale] of [
    ['orlan10', drawScale(DRONES.orlan10, OPENING_ZOOM)],
    ['hilux', drawnUnit(OPENING_ZOOM) / SYSTEM_UNIT_M],
    ['radar', drawnUnit(OPENING_ZOOM) / SYSTEM_UNIT_M],
  ]) {
    const spec = assetSpec(id);
    expect(modelDetailVisible(spec, position, camera)).toBe(false);
    expect(modelDetailVisible(spec, position, camera, false, scale), id).toBe(true);
    expect(modelDetailVisible(spec, new Vector3(5000, 0, 0), camera, false, scale)).toBe(false);
  }
});

it('keeps scenario allegiance distinct from sensor classification and aircraft appearance', () => {
  const def = { model: 'plane', airframe: 'Fixed wing' };
  expect(droneSymbol(def, true, 'friendly')).toBe('friendly-air:aircraft');
  expect(droneSymbol(def, true, 'neutral')).toBe('neutral:aircraft');
  expect(droneSymbol(def, false, 'friendly')).toBe('unseen:aircraft');
  expect(trackSymbol({ status: 'confirmed', airframe: 'Unknown' })).toBe('unknown:uav');
  expect(trackSymbol({ status: 'confirmed', airframe: 'Fixed wing', neutral: true })).toBe('neutral:aircraft');
});
