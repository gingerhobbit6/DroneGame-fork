// The compact files are production inputs, not interchangeable with the larger
// studio exports. Exercise every real file through the shipping loader contract.
import { readFileSync } from 'node:fs';
import { afterAll, beforeAll, describe, expect, it, vi } from 'vitest';
import { Box3, Color, Texture, Vector3 } from 'three';
import catalogue from '../src/render/asset-catalogue.json';
import { inspectAssetContainer, parseRuntimeAsset } from '../src/render/asset-loader.js';
import { instantiateAsset } from '../src/render/asset-instance.js';
import { configureEquipmentPanels, positionEquipment } from '../src/render/equipment-parts.js';

beforeAll(() => vi.stubGlobal('self', { URL }));
afterAll(() => vi.unstubAllGlobals());
const images = { load(_url, onLoad) { const texture = new Texture({ width: 256, height: 256 }); queueMicrotask(() => onLoad(texture)); return texture; } };

function checkAuthoredOperatorTint(head) {
  // These static operators bake their authored skin colour. The separate animated
  // soldier template uses runtime tinting, which equipment instances do not apply.
  const expected = new Color(0xd9a47e);
  let matched = false;
  head.traverse(node => {
    if (!node.isMesh || !/Soldier[ _]skin[ _]tint/.test(node.material?.name ?? '')) return;
    const colours = node.geometry.getAttribute('color'), factor = node.material.color;
    for (let i = 0; colours && i < colours.count; i++) {
      const error = Math.hypot(colours.getX(i) * factor.r - expected.r,
        colours.getY(i) * factor.g - expected.g, colours.getZ(i) * factor.b - expected.b);
      if (error < .04) matched = true;
    }
  });
  expect(matched, 'Authored operator skin tint survives glTF export').toBe(true);
}

function checkEquipmentPoses(first, second, spec) {
  const rig = first.parts.equipment, other = second.parts.equipment;
  expect(rig).toBeTruthy(); expect(rig.head).not.toBe(other.head); expect(rig.support).not.toBe(other.support);
  expect(rig.head.parent).toBe(rig.support.parent);
  expect(rig.head.position.distanceTo(new Vector3(0, spec.equipment.mountHeight, 0))).toBeLessThan(1e-5);
  expect(rig.support.position.toArray()).toEqual([0, 0, 0]);
  if (rig.mode === 'operator') checkAuthoredOperatorTint(rig.head);
  first.root.updateMatrixWorld(true);
  const supportMatrix = rig.support.matrixWorld.clone();
  const pivot = rig.head.getWorldPosition(new Vector3());
  let sample;
  rig.head.traverse(node => {
    if (!node.isMesh || sample) return;
    const positions = node.geometry.getAttribute('position');
    for (let i = 0; i < positions.count && !sample; i++) {
      const local = new Vector3().fromBufferAttribute(positions, i), world = local.clone().applyMatrix4(node.matrixWorld);
      if (Math.hypot(world.x - pivot.x, world.z - pivot.z) > .01) sample = { node, local, world };
    }
  });
  expect(sample).toBeTruthy();
  rig.head.rotation.y = Math.PI / 2;
  first.root.updateMatrixWorld(true);
  expect(rig.support.matrixWorld.elements).toEqual(supportMatrix.elements);
  expect(sample.local.clone().applyMatrix4(sample.node.matrixWorld).distanceTo(sample.world)).toBeGreaterThan(.01);
  expect(other.head.rotation.y).toBe(0);
  const attachment = new Vector3(.7, 2.4, -.4);
  positionEquipment(first, attachment, true);
  const expected = attachment.clone();
  if (rig.mode === 'operator') expected.y += rig.mountHeight;
  expect(rig.head.position.toArray()).toEqual(expected.toArray());
  expect(rig.support.visible).toBe(false); expect(other.support.visible).toBe(true);
  expect(other.head.position.distanceTo(new Vector3(0, spec.equipment.mountHeight, 0))).toBeLessThan(1e-5);
  if (rig.panel) {
    configureEquipmentPanels(first, { panels: 4, arc: 90 });
    expect(rig.panelCopies).toHaveLength(4); expect(other.panelCopies).toHaveLength(1);
    expect(new Set(rig.panelCopies).size).toBe(4);
  }
  first.root.updateMatrixWorld(true);
  const headBounds = new Box3().setFromObject(rig.head, true);
  expect([...headBounds.min, ...headBounds.max].every(Number.isFinite)).toBe(true);
  expect(headBounds.getSize(new Vector3()).toArray().every(value => value > 0 && value < 30)).toBe(true);
  if (first.parts.emitter) {
    expect(first.parts.emitter.parent).toBe(rig.head);
    expect(headBounds.clone().expandByScalar(.05).containsPoint(first.parts.emitter.getWorldPosition(new Vector3()))).toBe(true);
  }
}

describe('generated game asset contracts', () => {
  it.each(Object.entries(catalogue))('%s is embedded, bounded, correctly anchored and independently animated', async (id, spec) => {
    const bytes = readFileSync(new URL(`../public/game-assets/${id}.glb`, import.meta.url));
    const buffer = bytes.buffer.slice(bytes.byteOffset, bytes.byteOffset + bytes.byteLength);
    expect(bytes.byteLength).toBe(spec.bytes);
    const metadata = inspectAssetContainer(buffer);
    expect(metadata.images.every(image => image.size.every(side => side <= 512))).toBe(true);
    const template = await parseRuntimeAsset(buffer, spec, { textureLoader: images });
    const first = instantiateAsset(template, () => {}), second = instantiateAsset(template, () => {});
    try {
      const bounds = new Box3().setFromObject(first.root, true), centre = bounds.getCenter(new Vector3());
      if (spec.category === 'equipment') {
        for (const key of ['min', 'max']) expect(bounds[key].distanceTo(new Vector3(...spec[key]))).toBeLessThan(.001);
      } else {
        expect(centre.x).toBeCloseTo(0, 4); expect(centre.z).toBeCloseTo(0, 4);
        if (spec.category === 'vehicle') expect(bounds.min.y).toBeCloseTo(0, 4);
        else expect(centre.y).toBeCloseTo(0, 4);
      }
      if (spec.articulation?.emitter) {
        const point = first.parts.emitter.getWorldPosition(new Vector3());
        expect([...point].every(Number.isFinite)).toBe(true);
        expect(bounds.clone().expandByScalar(.5).containsPoint(point), `${id} emitter sits on the visible assembly`).toBe(true);
        expect(first.parts.emitter).not.toBe(second.parts.emitter);
        expect(first.parts.emitter.userData.kind).toBe(spec.articulation.emitter.kind);
      } else expect(first.parts.emitter).toBeNull();
      if (spec.category === 'equipment') checkEquipmentPoses(first, second, spec);
      for (let i = 0; i < first.motions.length; i++) {
        const motion = first.motions[i], resting = second.motions[i].object.rotation[motion.axis];
        motion.object.rotation[motion.axis] += .5;
        expect(second.motions[i].object.rotation[motion.axis]).toBe(resting);
      }
      if (first.parts.head) {
        expect(first.parts.head).not.toBe(second.parts.head);
        first.parts.head.rotation.y += .4; expect(second.parts.head.rotation.y).toBe(0);
      }
      expect(template.triangles).toBeLessThanOrEqual(24000);
    } finally { first.release(); second.release(); template.dispose(); }
  });
});
