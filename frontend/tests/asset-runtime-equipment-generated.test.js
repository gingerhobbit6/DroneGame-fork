// The real equipment files must survive the same adapter used by live play and
// replay, including fitting a second instance onto an independently loaded hull.
import { readFileSync } from 'node:fs';
import { afterAll, beforeAll, describe, expect, it, vi } from 'vitest';
import { Group, PerspectiveCamera, Texture, Vector3 } from 'three';
import catalogue from '../src/render/asset-catalogue.json';
import { STRUCTURES, SYSTEM_UNIT_M, WORLD } from '../src/sim/config/index.js';
import { createAssetLibrary } from '../src/render/asset-library.js';
import { parseRuntimeAsset } from '../src/render/asset-loader.js';
import { createStructureModel, systemHeadTurn } from '../src/render/structure-model.js';
import { TRUE_UNIT } from '../src/render/system-parts.js';
import { view } from '../src/render/view.js';

beforeAll(() => vi.stubGlobal('self', { URL }));
afterAll(() => { vi.unstubAllGlobals(); view.modelDetail = true; });
const images = { load(_url, onLoad) { const texture = new Texture({ width: 256, height: 256 }); queueMicrotask(() => onLoad(texture)); return texture; } };
const yAxis = new Vector3(0, 1, 0);

describe('generated equipment through the live/replay adapter', () => {
  it.each(Object.entries(catalogue).filter(([, spec]) => spec.category === 'equipment'))('%s fits its ground support and a detailed carrier', async (id, spec) => {
    view.modelDetail = true;
    const library = createAssetLibrary({ maxResident: 2, maxInstances: 3, load: async (assetId, entry) => {
      const bytes = readFileSync(new URL(`../public/game-assets/${assetId}.glb`, import.meta.url));
      return parseRuntimeAsset(bytes.buffer.slice(bytes.byteOffset, bytes.byteOffset + bytes.byteLength), entry, { textureLoader: images });
    } });
    const models = new Set(), holder = new Group(); holder.position.set(2, .4, -1);
    const camera = new PerspectiveCamera(55, 1, .01, 1000);
    camera.position.copy(holder.position).add(new Vector3(.5, 1.5, 3));
    camera.lookAt(holder.position.clone().add(new Vector3(0, .8, 0))); camera.updateMatrixWorld();
    const def = { ...STRUCTURES[id], modelScale: 3, ...(spec.equipment.panels ? { panels: 4, arc: 30 } : {}) };
    const s = { def, pos: holder.position.clone(), heading: .4, aim: 1.1 };
    const checkEmitter = model => {
      if (!spec.articulation?.emitter) return;
      const expected = new Vector3(...spec.articulation.emitter.position)
        .applyAxisAngle(yAxis, model.parts.head.rotation.y).add(model.parts.head.position)
        .applyAxisAngle(yAxis, s.heading).multiplyScalar(1 / WORLD.metresPerUnit).add(s.pos);
      const actual = new Vector3(); expect(model.emitterPosition(actual)).toBe(true);
      expect(actual.distanceTo(expected)).toBeLessThan(1e-6);
    };
    const attach = fittedDef => {
      s.def = fittedDef;
      const model = createStructureModel(fittedDef, library); models.add(model); holder.add(model.group);
      model.sync({ s, camera, unit: TRUE_UNIT, selected: true }); return model;
    };
    try {
      await Promise.all([library.request(id), library.request('boxer')]);
      const ground = attach(def), equipment = ground.equipmentHandle;
      expect(equipment, `${id} detailed head is eligible and ready`).not.toBeNull();
      expect(ground.handles).toHaveLength(1);
      expect(equipment.root.scale.x).toBeCloseTo(1 / WORLD.metresPerUnit);
      expect(ground.parts.head.rotation.y).toBeCloseTo(systemHeadTurn(s) - s.heading);
      expect(equipment.parts.equipment.support.visible).toBe(spec.equipment.mode !== 'mast');
      if (spec.equipment.panels) expect(equipment.parts.equipment.panelCopies).toHaveLength(4);
      if (id === 'radar') expect(ground.parts.spin).toBeNull();
      checkEmitter(ground);
      ground.dispose(); models.delete(ground);

      const mountedDef = { ...def, vehicle: 'boxer', ...(spec.equipment.mode === 'mast' ? { mount: 10 } : {}) };
      const mounted = attach(mountedDef), mountedEquipment = mounted.equipmentHandle;
      expect(mounted.handles).toHaveLength(2); expect(library.stats().instances).toBe(2);
      expect(mounted.handle.spec).toBe(catalogue.boxer);
      expect(mountedEquipment.parts.equipment.support.visible).toBe(false);
      const fallbackHead = mounted.group.children[0].children.find(node => node.isGroup);
      const attachment = fallbackHead.position.clone().multiplyScalar(SYSTEM_UNIT_M);
      if (spec.equipment.mode !== 'mast') attachment.y -= mounted.parts.equipment.headMinY;
      expect(mounted.parts.head.position.distanceTo(attachment)).toBeLessThan(1e-8);
      expect(fallbackHead.visible).toBe(false); checkEmitter(mounted);
      mounted.sync({ s, camera, unit: TRUE_UNIT, visible: false });
      expect(mounted.handles).toHaveLength(0); expect(library.stats().instances).toBe(0);
    } finally { for (const model of models) model.dispose(); library.dispose(); }
  });
});
