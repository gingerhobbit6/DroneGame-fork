import { readFileSync } from 'node:fs';
import { afterAll, beforeAll, describe, expect, it, vi } from 'vitest';
import { Box3, PerspectiveCamera, Raycaster, Texture, Vector3 } from 'three';
import { STRUCTURES, SYSTEM_UNIT_M, WORLD } from '../src/sim/config/index.js';
import { createAssetLibrary } from '../src/render/asset-library.js';
import { parseRuntimeAsset } from '../src/render/asset-loader.js';
import { createStructureModel } from '../src/render/structure-model.js';
import { TRUE_UNIT } from '../src/render/system-parts.js';
import { view } from '../src/render/view.js';

beforeAll(() => vi.stubGlobal('self', { URL }));
afterAll(() => { vi.unstubAllGlobals(); view.modelDetail = true; });
const images = { load(_url, onLoad) { const texture = new Texture({ width: 256, height: 256 }); queueMicrotask(() => onLoad(texture)); return texture; } };
const camera = new PerspectiveCamera(55, 1, .01, 1000);
camera.position.set(.5, .8, 2); camera.lookAt(0, .25, 0); camera.updateMatrixWorld();
const carriers = ['mule', 'patria', 'boxer', 'mansv', 'lorry', 'hilux', 'landrover', 'jackal', 'foxhound', 'van'];

function deckAt(model) {
  model.group.updateMatrixWorld(true);
  const origin = model.parts.head.getWorldPosition(new Vector3()); origin.y = 3;
  const hit = new Raycaster(origin, new Vector3(0, -1, 0)).intersectObject(model.handle.root, true)[0];
  expect(hit, 'a real carrier deck sits beneath the mounting point').toBeDefined();
  return hit.point.y;
}

describe('actual Blender carrier deck contact', () => {
  it.each(carriers)('%s seats fixed equipment and meets the mast without changing its requested height', async id => {
    view.modelDetail = true;
    const library = createAssetLibrary({ maxResident: 3, load: async (assetId, spec) => {
      const bytes = readFileSync(new URL(`../public/game-assets/${assetId}.glb`, import.meta.url));
      return parseRuntimeAsset(bytes.buffer.slice(bytes.byteOffset, bytes.byteOffset + bytes.byteLength), spec, { textureLoader: images });
    } });
    const models = [];
    const make = def => {
      const model = createStructureModel(def, library), s = { def, pos: new Vector3(), heading: 0, aim: 0 };
      models.push(model); return { model, s, sync: () => model.sync({ s, camera, unit: TRUE_UNIT, selected: true }) };
    };
    try {
      await Promise.all([id, 'interceptor', 'camera'].map(assetId => library.request(assetId)));
      const fixed = make({ ...STRUCTURES.interceptor, vehicle: id });
      const fallbackHead = fixed.model.group.children[0].children.find(node => node.isGroup), resting = fallbackHead.position.clone();
      fixed.sync(); expect(fixed.model.handles).toHaveLength(2);
      const deck = deckAt(fixed.model), head = new Box3().setFromObject(fixed.model.parts.head, true);
      expect(Math.abs(head.min.y - deck) * WORLD.metresPerUnit, 'fixed device rests on the actual deck, in metres').toBeLessThan(.005);
      view.modelDetail = false; fixed.sync();
      expect(fixed.model.handles).toHaveLength(0);
      expect(fallbackHead.position.distanceTo(resting)).toBeLessThan(1e-8);
      view.modelDetail = true;

      const mast = make({ ...STRUCTURES.camera, vehicle: id, mount: 10 });
      const fallback = mast.model.group.children[0], riser = fallback.children.filter(node => node.isGroup)[1];
      const originalDeck = riser.position.y * SYSTEM_UNIT_M; mast.sync();
      expect(mast.model.parts.head.getWorldPosition(new Vector3()).y * WORLD.metresPerUnit).toBeCloseTo(10, 5);
      const mastDeck = deckAt(mast.model), pole = new Box3().setFromObject(riser, true);
      expect(Math.abs(pole.min.y - mastDeck) * WORLD.metresPerUnit, 'mast pole meets the actual deck, in metres').toBeLessThan(.005);
      camera.lookAt(0, .8, 0); camera.updateMatrixWorld();
      mast.model.sync({ s: mast.s, camera, unit: TRUE_UNIT * 4, selected: true });
      expect(mast.model.parts.head.getWorldPosition(new Vector3()).y).toBeCloseTo((originalDeck + (10 - originalDeck) / 2) * 4 / WORLD.metresPerUnit, 6);
      const zoomedDeck = deckAt(mast.model), zoomedPole = new Box3().setFromObject(riser, true);
      expect(Math.abs(zoomedPole.min.y - zoomedDeck) * WORLD.metresPerUnit).toBeLessThan(.005);
    } finally { for (const model of models) model.dispose(); library.dispose(); }
  });
});
