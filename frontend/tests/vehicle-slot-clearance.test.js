// Verify the proposed game layout against actual vertices, not guessed sizes.
import { readFileSync } from 'node:fs';
import { beforeAll, afterAll, describe, expect, it, vi } from 'vitest';
import { Matrix4, Texture, Vector3 } from 'three';
import { VEHICLE_MOUNTS, MOUNT_CLASSES, SYSTEM_UNIT_M } from '../src/sim/config/index.js';
import { unitDef } from '../src/sim/unit-config.js';
import { createStructureModel } from '../src/render/structure-model.js';
import catalogue from '../src/render/asset-catalogue.json';
import { parseRuntimeAsset } from '../src/render/asset-loader.js';

const envelope = new Map();
const images = { load(_url, onLoad) { const texture = new Texture({ width: 256, height: 256 }); queueMicrotask(() => onLoad(texture)); return texture; } };
beforeAll(async () => {
  vi.stubGlobal('self', { URL });
  for (const id of Object.keys(MOUNT_CLASSES)) {
    const spec = catalogue[id];
    let node, dispose, metres = 1;
    if (spec) {
      const bytes = readFileSync(new URL(`../public/game-assets/${id}.glb`, import.meta.url));
      const template = await parseRuntimeAsset(bytes.buffer.slice(bytes.byteOffset, bytes.byteOffset + bytes.byteLength), spec, { textureLoader: images });
      node = template.root.getObjectByName(spec.equipment?.head ?? spec.mounting?.node ?? spec.articulation?.head ?? spec.articulation?.spin);
      dispose = () => template.dispose();
    } else {
      // Fork equipment without a dedicated asset uses this same procedural head in live play.
      const def = unitDef(id); Object.assign(def, { vehicle: 'patria', mountSlot: 'primary' });
      const model = createStructureModel(def, null);
      node = model.parts.head; metres = SYSTEM_UNIT_M;
      dispose = () => model.dispose();
    }
    node.updateWorldMatrix(true, true);
    const inverse = node.matrixWorld.clone().invert(), matrix = new Matrix4(), vertex = new Vector3();
    let radius = 0;
    node.traverse(mesh => {
      if (!mesh.isMesh) return;
      matrix.multiplyMatrices(inverse, mesh.matrixWorld);
      const points = mesh.geometry.attributes.position;
      for (let index = 0; index < points.count; index++) {
        vertex.fromBufferAttribute(points, index).applyMatrix4(matrix).multiply(node.scale);
        radius = Math.max(radius, Math.hypot(vertex.x, vertex.z) * metres);
      }
    });
    envelope.set(id, { radius, panelWidth: spec?.equipment?.panels?.width });
    dispose();
  }
}, 15000);
afterAll(() => vi.unstubAllGlobals());

function radiusFor(id, slot) {
  const { radius, panelWidth } = envelope.get(id);
  return radius + (panelWidth && slot.maxPanels > 1 ? panelWidth / (2 * Math.tan(Math.PI / 12)) + .11 : 0);
}

describe('accepted mounting combinations retain swept footprint clearance', () => {
  it.each(Object.entries(VEHICLE_MOUNTS))('%s keeps every permitted pair clear, including maximum panel extension', (_vehicle, profile) => {
    for (let first = 0; first < profile.slots.length; first++) for (let second = first + 1; second < profile.slots.length; second++) {
      const a = profile.slots[first], b = profile.slots[second];
      const distance = Math.hypot(a.position[0] - b.position[0], a.position[2] - b.position[2]);
      for (const firstId of a.allowed) for (const secondId of b.allowed) {
        if (a.id === 'primary' && profile.reservations[firstId]?.includes(b.id)
          || b.id === 'primary' && profile.reservations[secondId]?.includes(a.id)) continue;
        const radii = radiusFor(firstId, a) + radiusFor(secondId, b) + .05;
        expect(distance, `${firstId}/${a.id} beside ${secondId}/${b.id}`).toBeGreaterThanOrEqual(radii);
      }
    }
  });
});
