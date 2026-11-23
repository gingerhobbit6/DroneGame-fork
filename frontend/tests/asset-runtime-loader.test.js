import { readFileSync } from 'node:fs';
import { afterEach, describe, expect, it, vi } from 'vitest';
import { Texture } from 'three';
import { inspectAssetContainer, loadRuntimeAsset, MAX_ASSET_BYTES, parseRuntimeAsset } from '../src/render/asset-loader.js';
import catalogue from '../src/render/asset-catalogue.json';

const spec = catalogue.apache;
const bytes = readFileSync(new URL('../public/game-assets/apache.glb', import.meta.url));
const buffer = bytes.buffer.slice(bytes.byteOffset, bytes.byteOffset + bytes.byteLength);
const parsed = inspectAssetContainer(buffer);

function container(json, binary = parsed.binary) {
  const text = new TextEncoder().encode(JSON.stringify(json)), jsonLength = Math.ceil(text.length / 4) * 4;
  const binLength = Math.ceil(binary.length / 4) * 4, result = new ArrayBuffer(28 + jsonLength + binLength), view = new DataView(result);
  [0x46546c67, 2, result.byteLength, jsonLength, 0x4e4f534a].forEach((value, i) => view.setUint32(i * 4, value, true));
  new Uint8Array(result, 20, jsonLength).fill(32); new Uint8Array(result, 20, text.length).set(text);
  view.setUint32(20 + jsonLength, binLength, true); view.setUint32(24 + jsonLength, 0x004e4942, true);
  new Uint8Array(result, 28 + jsonLength, binary.length).set(binary); return result;
}
const meta = () => JSON.parse(JSON.stringify(parsed.json));
function fakeImages() {
  const urls = [];
  return { urls, load(url, onLoad) {
    urls.push(url);
    const texture = new Texture({ width: 256, height: 256 });
    queueMicrotask(() => onLoad(texture)); return texture;
  } };
}
afterEach(() => vi.unstubAllGlobals());

describe('bounded embedded runtime GLBs', () => {
  it('loads actual compact geometry and embedded images without blob or image-bitmap fetch', async () => {
    const objectURL = vi.fn(() => { throw new Error('Blob URLs would require a CSP exception'); });
    vi.stubGlobal('self', { URL: { createObjectURL: objectURL, revokeObjectURL: vi.fn() } });
    const bitmap = vi.fn(() => { throw new Error('ImageBitmap must not fetch data URLs'); }); vi.stubGlobal('createImageBitmap', bitmap);
    const images = fakeImages(), fetcher = vi.fn(async () => ({ ok: true, arrayBuffer: async () => buffer }));
    const template = await loadRuntimeAsset('apache', spec, { fetcher, textureLoader: images });
    expect(fetcher).toHaveBeenCalledExactlyOnceWith('/game-assets/apache.glb', { credentials: 'same-origin', signal: undefined });
    expect(template.triangles).toBe(spec.triangles); expect(template.meshes).toBe(spec.meshes);
    expect(images.urls.length).toBeGreaterThan(0);
    expect(images.urls.every(url => /^data:image\/(png|jpeg);base64,/.test(url))).toBe(true);
    expect(objectURL).not.toHaveBeenCalled(); expect(bitmap).not.toHaveBeenCalled();
    expect(template.residentBytes).toBeGreaterThan(bytes.length / 2); template.dispose();
  });

  it('rejects external resources, unsupported extensions and oversized decoded images before parsing', () => {
    for (const uri of ['', 'https://outside.invalid/model.bin', '/api/v1/auth/me']) {
      const json = meta(); json.buffers[0].uri = uri;
      expect(() => inspectAssetContainer(container(json))).toThrow('embedded');
    }
    const external = meta(); external.images[0].uri = 'https://outside.invalid/image.png';
    expect(() => inspectAssetContainer(container(external))).toThrow('External');
    const extension = meta(); extension.extensionsUsed = ['EXT_mesh_gpu_instancing'];
    expect(() => inspectAssetContainer(container(extension))).toThrow('extension');
    const skinned = meta(); skinned.skins = [{}]; expect(() => inspectAssetContainer(container(skinned))).toThrow();
    const animated = meta(); animated.animations = [{}]; expect(() => inspectAssetContainer(container(animated))).toThrow();
    const huge = meta(); huge.accessors[0].count = 1000000000;
    expect(() => inspectAssetContainer(container(huge))).toThrow('accessor');
    const cyclic = meta(); cyclic.nodes[0].children = [0];
    expect(() => inspectAssetContainer(container(cyclic))).toThrow('hierarchy');
    const pngIndex = parsed.json.images.findIndex(image => image.mimeType === 'image/png');
    expect(pngIndex).toBeGreaterThanOrEqual(0);
    const binary = parsed.binary.slice(), offset = parsed.json.bufferViews[parsed.json.images[pngIndex].bufferView].byteOffset ?? 0;
    new DataView(binary.buffer).setUint32(offset + 16, 65536);
    expect(() => inspectAssetContainer(container(meta(), binary))).toThrow('image exceeds');
  });

  it('rejects corrupt geometry, registry mismatch and missing pivots', async () => {
    vi.stubGlobal('self', { URL });
    await expect(parseRuntimeAsset(buffer, { ...spec, triangles: spec.triangles + 1 }, { textureLoader: fakeImages() })).rejects.toThrow('registry');
    await expect(parseRuntimeAsset(buffer, { ...spec, motions: [{ name: 'absent', axis: 'y', speed: 1 }] }, { textureLoader: fakeImages() })).rejects.toThrow('pivot');
    const json = meta(); json.nodes[0].translation = [Number.MAX_VALUE, 0, 0];
    await expect(parseRuntimeAsset(container(json), spec, { textureLoader: fakeImages() })).rejects.toThrow();
  });

  it('surfaces HTTP failure and rejects arbitrary requested paths', async () => {
    const fetcher = vi.fn(async () => ({ ok: false, status: 404 }));
    await expect(loadRuntimeAsset('apache', spec, { fetcher })).rejects.toThrow('404');
    await expect(loadRuntimeAsset('../apache', spec, { fetcher })).rejects.toThrow('path');
    await expect(loadRuntimeAsset('apache', { ...spec, url: 'https://outside.invalid/asset.glb' }, { fetcher })).rejects.toThrow('path');
    expect(fetcher).toHaveBeenCalledTimes(1);
  });

  it('stops an oversized stream even when Content-Length is missing or false', async () => {
    const cancel = vi.fn(), releaseLock = vi.fn(), read = vi.fn(async () => ({ done: false, value: new Uint8Array(MAX_ASSET_BYTES + 1) }));
    const fetcher = async () => ({ ok: true, headers: { get: () => '1' }, body: { getReader: () => ({ read, cancel, releaseLock }) } });
    await expect(loadRuntimeAsset('apache', spec, { fetcher })).rejects.toThrow('download exceeds');
    expect(read).toHaveBeenCalledOnce(); expect(cancel).toHaveBeenCalledOnce(); expect(releaseLock).toHaveBeenCalledOnce();
  });
});
