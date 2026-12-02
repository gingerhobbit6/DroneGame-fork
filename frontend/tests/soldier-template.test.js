import { readFileSync } from 'node:fs';
import { describe, expect, it, vi } from 'vitest';
import { inspectSoldierContainer, loadSoldierTemplate, SOLDIER_PARTS, SOLDIER_URL } from '../src/render/soldier-template.js';

const bytes = readFileSync(new URL('../public/assets/soldier/soldier.glb', import.meta.url));
const buffer = bytes.buffer.slice(bytes.byteOffset, bytes.byteOffset + bytes.byteLength);
const manifest = JSON.parse(readFileSync(new URL('../public/assets/soldier/manifest.json', import.meta.url), 'utf8'));
function metadata(json) {
  const text = new TextEncoder().encode(JSON.stringify(json));
  const length = Math.ceil(text.length / 4) * 4, result = new ArrayBuffer(20 + length), data = new DataView(result);
  [0x46546c67, 2, result.byteLength, length, 0x4e4f534a].forEach((v,i) => data.setUint32(i*4,v,true));
  new Uint8Array(result,20).fill(32); new Uint8Array(result,20,text.length).set(text);
  return result;
}

describe('real Blender soldier template', () => {
  it('loads all seven coloured pose segments at human scale with a bounded cost', async () => {
    const fetcher = vi.fn(async () => ({ok:true, arrayBuffer:async () => buffer}));
    const controller = new AbortController();
    const template = await loadSoldierTemplate({fetcher, signal:controller.signal});
    expect(fetcher).toHaveBeenCalledWith(SOLDIER_URL,{signal:controller.signal,credentials:'same-origin'});
    expect(template.parts.map(p => p.name)).toEqual(SOLDIER_PARTS.map(p => p.name));
    expect(template.triangles).toBe(manifest.triangles);
    expect(bytes.length).toBe(manifest.bytes);
    expect(template.bounds.max.y-template.bounds.min.y).toBeCloseTo(manifest.bodyHeight,4);
    expect(template.bounds.min.y).toBeCloseTo(0,3);
    expect(template.parts.filter(p => p.optional).map(p => p.name)).toEqual(['soldier_manpack']);
    for (const part of template.parts) {
      expect(part.geometry.attributes.color.count).toBe(part.geometry.attributes.position.count);
      const first = part.geometry.boundingBox.clone();
      const scaled = part.geometry.clone().scale(2,2,2); scaled.computeBoundingBox();
      expect(scaled.boundingBox.max.toArray()).toEqual(first.max.clone().multiplyScalar(2).toArray());
      scaled.dispose();
    }
    const dispose = vi.fn(); template.material.addEventListener('dispose',dispose);
    template.dispose(); template.dispose(); expect(dispose).toHaveBeenCalledTimes(1);
  });
  it('rejects external resources, skinning and animation before parsing the asset', () => {
    const valid = inspectSoldierContainer(buffer);
    for (const change of [
      {buffers:[{uri:'https://outside.invalid/data.bin'}]},
      {images:[{uri:'https://outside.invalid/image.png'}]}, {skins:[{}]}, {animations:[{}]},
    ]) expect(() => inspectSoldierContainer(metadata({...valid,...change}))).toThrow();
    expect(() => inspectSoldierContainer(new ArrayBuffer(4*1024*1024+1))).toThrow();
    const broken=buffer.slice(0); new DataView(broken).setUint32(8,0,true);
    expect(() => inspectSoldierContainer(broken)).toThrow('Invalid soldier GLB');
  });
  it('surfaces fetch failure so the existing renderer can retain its fallback', async () => {
    await expect(loadSoldierTemplate({fetcher:async () => ({ok:false,status:404})})).rejects.toThrow('404');
  });
});
