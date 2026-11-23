// Only bundled, self-contained GLBs reach the parser. Embedded images use the
// HTML image path, which works with the app's img-src data: / connect-src self CSP.
import { LoadingManager, TextureLoader } from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { disposeAssetScene, prepareAssetTemplate } from './asset-instance.js';

export const MAX_ASSET_BYTES = 8 * 1024 * 1024;
const MAX_IMAGE_SIDE = 512, MAX_IMAGES = 24;
const allowedExtensions = new Set(['KHR_materials_ior', 'KHR_materials_specular', 'KHR_materials_transmission',
  'KHR_materials_clearcoat', 'KHR_materials_sheen', 'KHR_materials_emissive_strength', 'KHR_materials_unlit',
  'KHR_materials_volume', 'KHR_texture_transform']);
const integer = value => Number.isSafeInteger(value) && value >= 0;

function validateGeometryMetadata(json) {
  const componentBytes = { 5120: 1, 5121: 1, 5122: 2, 5123: 2, 5125: 4, 5126: 4 };
  const components = { SCALAR: 1, VEC2: 2, VEC3: 3, VEC4: 4 };
  for (const accessor of json.accessors ?? []) {
    const view = json.bufferViews?.[accessor.bufferView], width = componentBytes[accessor.componentType], size = components[accessor.type];
    if (!view || !width || !size || accessor.sparse || !integer(accessor.count) || accessor.count === 0 || accessor.count > 96000
      || !integer(accessor.byteOffset ?? 0)) throw new Error('Invalid runtime geometry accessor.');
    const stride = view.byteStride ?? width * size;
    if (!integer(stride) || stride < width * size || stride > 252 || stride % width
      || (accessor.byteOffset ?? 0) + (accessor.count - 1) * stride + width * size > view.byteLength) throw new Error('Runtime geometry accessor exceeds its buffer.');
    for (const values of [accessor.min, accessor.max].filter(Boolean)) {
      if (!Array.isArray(values) || values.length !== size || !values.every(Number.isFinite)) throw new Error('Invalid runtime geometry bounds.');
    }
  }
  const nodes = json.nodes ?? [], visiting = new Set(), visited = new Set();
  function visit(index) {
    if (!integer(index) || !nodes[index] || visiting.has(index)) throw new Error('Invalid runtime node hierarchy.');
    if (visited.has(index)) return;
    visiting.add(index);
    if (nodes[index].children && !Array.isArray(nodes[index].children)) throw new Error('Invalid runtime node children.');
    for (const child of nodes[index].children ?? []) visit(child);
    visiting.delete(index); visited.add(index);
  }
  nodes.forEach((_, index) => visit(index));
}

function imageDimensions(bytes, mime) {
  const view = new DataView(bytes.buffer, bytes.byteOffset, bytes.byteLength);
  if (mime === 'image/png') {
    if (bytes.length < 24 || view.getUint32(0) !== 0x89504e47 || view.getUint32(4) !== 0x0d0a1a0a || view.getUint32(12) !== 0x49484452) throw new Error('Invalid embedded PNG.');
    return [view.getUint32(16), view.getUint32(20)];
  }
  if (mime !== 'image/jpeg' || bytes.length < 4 || view.getUint16(0) !== 0xffd8) throw new Error('Unsupported embedded image.');
  let offset = 2;
  while (offset + 4 <= bytes.length) {
    if (bytes[offset++] !== 0xff) throw new Error('Invalid embedded JPEG.');
    while (bytes[offset] === 0xff) offset++;
    const marker = bytes[offset++];
    if (marker === 0xd9 || marker === 0xda) break;
    if (marker === 0x01 || (marker >= 0xd0 && marker <= 0xd8)) continue;
    if (offset + 2 > bytes.length) break;
    const length = view.getUint16(offset);
    if (length < 2 || offset + length > bytes.length) break;
    if ([0xc0, 0xc1, 0xc2].includes(marker) && length >= 7) return [view.getUint16(offset + 5), view.getUint16(offset + 3)];
    offset += length;
  }
  throw new Error('Missing embedded JPEG dimensions.');
}

export function inspectAssetContainer(buffer) {
  if (!(buffer instanceof ArrayBuffer) || buffer.byteLength < 28 || buffer.byteLength > MAX_ASSET_BYTES) throw new Error('Invalid runtime asset size.');
  const data = new DataView(buffer);
  if (data.getUint32(0, true) !== 0x46546c67 || data.getUint32(4, true) !== 2 || data.getUint32(8, true) !== buffer.byteLength) throw new Error('Invalid runtime GLB.');
  let json, binary;
  for (let offset = 12; offset < buffer.byteLength;) {
    if (offset + 8 > buffer.byteLength) throw new Error('Truncated runtime GLB.');
    const length = data.getUint32(offset, true), type = data.getUint32(offset + 4, true);
    if (length % 4 || offset + 8 + length > buffer.byteLength) throw new Error('Invalid runtime GLB chunk.');
    const chunk = new Uint8Array(buffer, offset + 8, length);
    if (type === 0x4e4f534a && offset === 12 && !json && length <= 512 * 1024) json = JSON.parse(new TextDecoder().decode(chunk));
    else if (type === 0x004e4942 && json && !binary) binary = chunk;
    else throw new Error('Unexpected runtime GLB chunk.');
    offset += 8 + length;
  }
  if (!json || !binary || json.asset?.version !== '2.0' || !Array.isArray(json.buffers) || json.buffers.length !== 1 || json.buffers[0].uri !== undefined
    || !integer(json.buffers[0].byteLength) || json.buffers[0].byteLength > binary.length
    || binary.length - json.buffers[0].byteLength > 3 || json.skins?.length || json.animations?.length) throw new Error('Runtime assets must be embedded and unskinned.');
  for (const extension of [...(json.extensionsUsed ?? []), ...(json.extensionsRequired ?? [])]) {
    if (!allowedExtensions.has(extension)) throw new Error('Unsupported runtime asset extension.');
  }
  for (const [key, limit] of Object.entries({ nodes: 512, meshes: 128, materials: 64, textures: 32, accessors: 2048, bufferViews: 2048, images: MAX_IMAGES, skins: 0, animations: 0 })) {
    if (json[key] && (!Array.isArray(json[key]) || json[key].length > limit)) throw new Error(`Too many runtime asset ${key}.`);
  }
  for (const view of json.bufferViews ?? []) {
    if (view.buffer !== 0 || !integer(view.byteOffset ?? 0) || !integer(view.byteLength) || !view.byteLength
      || (view.byteOffset ?? 0) + view.byteLength > json.buffers[0].byteLength) throw new Error('Invalid runtime buffer view.');
  }
  validateGeometryMetadata(json);
  const images = (json.images ?? []).map(image => {
    const view = json.bufferViews?.[image.bufferView];
    if (image.uri !== undefined || !integer(image.bufferView) || !view) throw new Error('External runtime images are not allowed.');
    const bytes = binary.subarray(view.byteOffset ?? 0, (view.byteOffset ?? 0) + view.byteLength);
    const size = imageDimensions(bytes, image.mimeType);
    if (!size.every(value => value > 0 && value <= MAX_IMAGE_SIDE)) throw new Error('Embedded image exceeds the runtime budget.');
    return { mime: image.mimeType, bytes, size };
  });
  return { json, binary, images };
}

function imageURI({ mime, bytes }) {
  let text = '';
  for (let offset = 0; offset < bytes.length; offset += 16384) text += String.fromCharCode(...bytes.subarray(offset, offset + 16384));
  return `data:${mime};base64,${btoa(text)}`;
}

async function readBounded(response) {
  const declared = Number(response.headers?.get('content-length'));
  if (Number.isFinite(declared) && declared > MAX_ASSET_BYTES) {
    await response.body?.cancel?.();
    throw new Error('Runtime asset download exceeds its budget.');
  }
  if (!response.body?.getReader) {
    const result = await response.arrayBuffer();
    if (result.byteLength > MAX_ASSET_BYTES) throw new Error('Runtime asset download exceeds its budget.');
    return result;
  }
  const reader = response.body.getReader(), chunks = [];
  let length = 0;
  try {
    for (;;) {
      const { done, value } = await reader.read();
      if (done) break;
      length += value.byteLength;
      if (length > MAX_ASSET_BYTES) { await reader.cancel(); throw new Error('Runtime asset download exceeds its budget.'); }
      chunks.push(value);
    }
  } finally { reader.releaseLock(); }
  const joined = new Uint8Array(length);
  let offset = 0;
  for (const chunk of chunks) { joined.set(chunk, offset); offset += chunk.byteLength; }
  return joined.buffer;
}

export async function parseRuntimeAsset(buffer, spec, { textureLoader } = {}) {
  const inspected = inspectAssetContainer(buffer), uris = inspected.images.map(imageURI), allowed = new Set(uris);
  const manager = new LoadingManager(), failures = [];
  manager.setURLModifier(url => {
    if (!allowed.has(url)) throw new Error('External runtime resources are not allowed.');
    return url;
  });
  const images = textureLoader ?? new TextureLoader(manager);
  // The default GLTF loader uses ImageBitmapLoader, whose fetch would need
  // connect-src data:. TextureLoader uses img-src and needs no CSP exception.
  manager.addHandler(/^data:image\/(?:png|jpeg);base64,/, {
    load(url, onLoad, onProgress, onError) {
      return images.load(url, onLoad, onProgress, error => { failures.push('Embedded image failed to decode.'); onError(error); });
    },
  });
  manager.onError = () => failures.push('Embedded image failed to decode.');
  const loader = new GLTFLoader(manager).register(parser => ({
    name: 'SITE_GUARD_EMBEDDED_IMAGES',
    beforeRoot() {
      (parser.json.images ?? []).forEach((image, index) => {
        delete image.bufferView; image.uri = uris[index];
      });
    },
  }));
  let scene;
  try {
    const gltf = await loader.parseAsync(buffer, ''); scene = gltf.scene;
    if (failures.length) throw new Error(failures[0]);
  } catch (error) { disposeAssetScene(scene); throw error; }
  return prepareAssetTemplate(scene, spec);
}

export async function loadRuntimeAsset(id, spec, { signal, fetcher = fetch, textureLoader } = {}) {
  if (!/^[a-z0-9_]+$/.test(id) || spec?.url !== `/game-assets/${id}.glb`) throw new Error('Unknown runtime asset path.');
  const response = await fetcher(spec.url, { signal, credentials: 'same-origin' });
  if (!response.ok) throw new Error(`Runtime asset unavailable (${response.status}).`);
  const buffer = await readBounded(response);
  if (signal?.aborted) throw new DOMException('Runtime asset load aborted.', 'AbortError');
  const template = await parseRuntimeAsset(buffer, spec, { textureLoader });
  if (signal?.aborted) { template.dispose(); throw new DOMException('Runtime asset load aborted.', 'AbortError'); }
  return template;
}
