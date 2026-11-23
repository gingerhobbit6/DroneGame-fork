import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { describe, expect, it } from 'vitest';
import { ASSETS } from '../src/asset-preview/catalogue.js';
import { assertGeneratedGeometry } from './preview-glb-geometry.js';

const publicDirectory = join(import.meta.dirname, '../public');
// These two housings use constant PBR materials and modelled surface details.
const materialOnlyAssets = new Set(['acoustic_s', 'rf_airfence']);

function hasMeshDescendant(nodes, index) {
  const node = nodes[index];
  return node.mesh !== undefined || (node.children ?? []).some((child) => hasMeshDescendant(nodes, child));
}

function readGLB(path) {
  const bytes = readFileSync(path);
  expect(bytes.readUInt32LE(0)).toBe(0x46546c67);
  expect(bytes.readUInt32LE(4)).toBe(2);
  expect(bytes.readUInt32LE(8)).toBe(bytes.length);
  let json, binary;
  for (let offset = 12; offset < bytes.length;) {
    const length = bytes.readUInt32LE(offset), type = bytes.readUInt32LE(offset + 4);
    expect(offset + 8 + length).toBeLessThanOrEqual(bytes.length);
    const chunk = bytes.subarray(offset + 8, offset + 8 + length);
    if (type === 0x4e4f534a) json = JSON.parse(chunk.toString('utf8'));
    if (type === 0x004e4942) binary = chunk;
    offset += 8 + length;
  }
  expect(json?.asset.version).toBe('2.0');
  expect(binary?.length).toBeGreaterThan(0);
  return { json, bytes, binary };
}

describe('generated model exports', () => {
  for (const asset of Object.values(ASSETS)) {
    it(`${asset.id} has self-contained materials, working geometry and a matching manifest`, async () => {
      const { json, bytes, binary } = readGLB(join(publicDirectory, asset.url));
      const manifest = JSON.parse(readFileSync(join(publicDirectory, 'assets', asset.id, 'manifest.json'), 'utf8'));
      expect(manifest.generator).toContain('Blender');
      expect(manifest.bytes).toBe(bytes.length);
      expect([manifest.units, manifest.up, manifest.forward]).toEqual(['metres', '+Y', '+Z']);
      if (asset.exportCategory) expect(manifest.category).toBe(asset.exportCategory);
      expect(manifest.rotors).toEqual(Object.fromEntries(asset.motions.map(({ name, axis }) => [name, axis.toUpperCase()])));
      expect(json.buffers).toHaveLength(1);
      expect(json.buffers[0].uri).toBeUndefined();
      expect(json.buffers[0].byteLength).toBeLessThanOrEqual(binary.length);
      for (const view of json.bufferViews) {
        expect(view.buffer).toBe(0);
        expect((view.byteOffset ?? 0) + view.byteLength).toBeLessThanOrEqual(binary.length);
      }
      const images = json.images ?? [];
      if (materialOnlyAssets.has(asset.id)) {
        expect(images).toHaveLength(0);
        expect(json.textures ?? []).toHaveLength(0);
      } else {
        expect(images.length).toBeGreaterThan(0);
      }
      for (const image of images) {
        expect(image.uri).toBeUndefined();
        expect(Number.isInteger(image.bufferView)).toBe(true);
        expect(json.bufferViews[image.bufferView].byteLength).toBeGreaterThan(0);
      }
      for (const { name } of asset.motions) {
        expect(json.nodes.filter((node) => node.name === name)).toHaveLength(1);
        expect(hasMeshDescendant(json.nodes, json.nodes.findIndex((node) => node.name === name))).toBe(true);
      }
      let triangles = 0, meshes = 0;
      for (const node of json.nodes) {
        for (const transform of ['translation', 'rotation', 'scale', 'matrix']) {
          if (node[transform]) expect(node[transform].every(Number.isFinite)).toBe(true);
        }
        if (node.mesh === undefined) continue;
        meshes++;
        for (const primitive of json.meshes[node.mesh].primitives) {
          expect(primitive.mode ?? 4).toBe(4);
          expect(json.accessors[primitive.attributes.POSITION].count).toBeGreaterThan(0);
          triangles += json.accessors[primitive.indices ?? primitive.attributes.POSITION].count / 3;
        }
      }
      expect(triangles).toBe(manifest.triangles);
      expect(meshes).toBe(manifest.meshes);
      await assertGeneratedGeometry(bytes, asset, triangles);
    });
  }
});
