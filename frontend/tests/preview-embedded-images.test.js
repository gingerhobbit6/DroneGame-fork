// @vitest-environment jsdom
import { readFileSync } from 'node:fs';
import { createHash } from 'node:crypto';
import { join } from 'node:path';
import { BufferGeometry, Cache, Material } from 'three';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { disposeModel, loadAsset } from '../src/asset-preview/model.js';

const bytes = readFileSync(join(import.meta.dirname, '../public/assets/orlan10/orlan10.glb'));
const jsonLength = bytes.readUInt32LE(12), json = JSON.parse(bytes.subarray(20, 20 + jsonLength).toString());
const binary = bytes.subarray(28 + jsonLength);
const expectedImages = json.images.map(image => {
  const view = json.bufferViews[image.bufferView], start = view.byteOffset ?? 0;
  return `data:${image.mimeType};base64,${binary.subarray(start, start + view.byteLength).toString('base64')}`;
});
const digest = value => createHash('sha256').update(value).digest('hex');

function changedContainer(mutate) {
  const metadata = structuredClone(json); mutate(metadata);
  const text = Buffer.from(JSON.stringify(metadata)), paddedLength = Math.ceil(text.length / 4) * 4;
  const output = Buffer.alloc(28 + paddedLength + binary.length);
  [0x46546c67, 2, output.length, paddedLength, 0x4e4f534a].forEach((value, i) => output.writeUInt32LE(value, i * 4));
  output.fill(32, 20, 20 + paddedLength); text.copy(output, 20);
  output.writeUInt32LE(binary.length, 20 + paddedLength); output.writeUInt32LE(0x004e4942, 24 + paddedLength);
  binary.copy(output, 28 + paddedLength); return output;
}

let imageURLs, fetcher, objectURL, bitmap, failure, responseBytes;
beforeEach(() => {
  Cache.clear(); imageURLs = []; failure = false; responseBytes = bytes;
  vi.stubGlobal('location', { href: 'http://localhost:8200/drones.html?asset=orlan10' });
  objectURL = vi.fn(() => { throw new Error('Blob loading violates the production CSP.'); });
  vi.stubGlobal('self', { URL: { createObjectURL: objectURL, revokeObjectURL: vi.fn() } });
  bitmap = vi.fn(() => { throw new Error('ImageBitmap loading would fetch a data URI.'); });
  vi.stubGlobal('createImageBitmap', bitmap);
  fetcher = vi.fn(async () => new Response(responseBytes, { status: 200, headers: { 'content-length': String(responseBytes.length) } }));
  vi.stubGlobal('fetch', fetcher);
  const createElement = document.createElementNS.bind(document);
  vi.spyOn(document, 'createElementNS').mockImplementation((namespace, tag, options) => {
    const element = createElement(namespace, tag, options);
    if (tag === 'img') Object.defineProperty(element, 'src', {
      set(value) { imageURLs.push(value); this.dataset.source = value; queueMicrotask(() => this.dispatchEvent(new Event(failure ? 'error' : 'load'))); },
      get() { return this.dataset.source; },
    });
    return element;
  });
  vi.spyOn(console, 'error').mockImplementation(() => {});
});
afterEach(() => { Cache.clear(); vi.restoreAllMocks(); vi.unstubAllGlobals(); });

describe('production preview image route', () => {
  it('loads the actual Orlan GLB through HTML images without blob or bitmap fetches', async () => {
    const progress = vi.fn(), model = await loadAsset('orlan10', progress);
    try {
      expect(fetcher).toHaveBeenCalledTimes(1);
      expect(fetcher.mock.calls[0][0].url).toBe('http://localhost:8200/assets/orlan10/orlan10.glb');
      expect(progress).toHaveBeenCalled();
      expect(imageURLs).toHaveLength(expectedImages.length);
      expect(imageURLs.map(digest).sort()).toEqual(expectedImages.map(digest).sort());
      expect(objectURL).not.toHaveBeenCalled(); expect(bitmap).not.toHaveBeenCalled();
      const textures = new Set();
      for (const material of model.materials) for (const value of Object.values(material)) if (value?.isTexture) textures.add(value);
      expect(textures.size).toBeGreaterThan(0);
      expect([...textures].every(texture => texture.source.data instanceof HTMLImageElement)).toBe(true);
      expect(model.propeller.name).toBe('propeller');
    } finally { disposeModel(model.root); }
  });

  it('reports a decoded-image failure and disposes the partial scene instead of showing untextured geometry', async () => {
    failure = true;
    const geometry = vi.spyOn(BufferGeometry.prototype, 'dispose'), material = vi.spyOn(Material.prototype, 'dispose');
    await expect(loadAsset('orlan10')).rejects.toThrow('image failed to decode');
    expect(geometry).toHaveBeenCalled(); expect(material).toHaveBeenCalled();
    expect(fetcher).toHaveBeenCalledTimes(1); expect(objectURL).not.toHaveBeenCalled();
  });

  it.each([
    ['URI-backed buffer', metadata => { metadata.buffers[0].uri = '/api/v1/auth/me'; }],
    ['external image', metadata => { metadata.images[0].uri = 'https://outside.invalid/texture.png'; }],
    ['unsupported image MIME', metadata => { metadata.images[0].mimeType = 'image/svg+xml'; }],
    ['out-of-bounds image', metadata => { metadata.bufferViews[metadata.images[0].bufferView].byteLength = binary.length + 1; }],
  ])('rejects a %s before any dependent resource request', async (_name, mutate) => {
    responseBytes = changedContainer(mutate);
    await expect(loadAsset('orlan10')).rejects.toThrow();
    expect(fetcher).toHaveBeenCalledTimes(1); expect(imageURLs).toHaveLength(0);
    expect(objectURL).not.toHaveBeenCalled(); expect(bitmap).not.toHaveBeenCalled();
  });
});
