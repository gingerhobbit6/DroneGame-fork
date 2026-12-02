// One original segmented Blender asset. Every segment uses the existing rigid people poses.
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { HIP, SHOULDERS, WAIST } from './figures.js';
import { modelMat } from './paint.js';

export const SOLDIER_URL = '/assets/soldier/soldier.glb';
export const SOLDIER_PARTS = [
  { name: 'soldier_torso', joint: 'torso', pivot: [0, WAIST, 0], colour: 0 },
  { name: 'soldier_leg_l', joint: 'leg', side: 0, pivot: [-HIP, WAIST, 0], colour: 0 },
  { name: 'soldier_leg_r', joint: 'leg', side: 1, pivot: [HIP, WAIST, 0], colour: 0 },
  { name: 'soldier_arms', joint: 'arm', side: 0, pivot: [0, SHOULDERS.military[1], 0], colour: 0 },
  { name: 'soldier_head', joint: 'torso', pivot: [0, WAIST, 0], colour: 1 },
  { name: 'soldier_hands', joint: 'arm', side: 0, pivot: [0, SHOULDERS.military[1], 0], colour: 1 },
  { name: 'soldier_manpack', joint: 'torso', pivot: [0, WAIST, 0], colour: 0, optional: true },
];
const MAX_BYTES = 4 * 1024 * 1024, MAX_TRIANGLES = 20000;

export function inspectSoldierContainer(buffer) {
  if (!(buffer instanceof ArrayBuffer) || buffer.byteLength < 28 || buffer.byteLength > MAX_BYTES) throw new Error('Invalid soldier asset size.');
  const data = new DataView(buffer);
  if (data.getUint32(0, true) !== 0x46546c67 || data.getUint32(4, true) !== 2 || data.getUint32(8, true) !== buffer.byteLength) throw new Error('Invalid soldier GLB.');
  const length = data.getUint32(12, true);
  if (data.getUint32(16, true) !== 0x4e4f534a || length > buffer.byteLength - 20) throw new Error('Invalid soldier metadata.');
  const json = JSON.parse(new TextDecoder().decode(new Uint8Array(buffer, 20, length)));
  if (json.asset?.version !== '2.0' || json.buffers?.length !== 1 || json.buffers[0].uri ||
      json.images?.length || json.skins?.length || json.animations?.length) throw new Error('Soldier must be an embedded, unskinned vertex-colour template.');
  return json;
}

function disposeScene(scene) {
  const geometries = new Set(), materials = new Set(), textures = new Set();
  scene?.traverse(node => {
    if (node.geometry) geometries.add(node.geometry);
    for (const material of [].concat(node.material ?? [])) if (material?.isMaterial) materials.add(material);
  });
  for (const material of materials) for (const value of Object.values(material)) if (value?.isTexture) textures.add(value);
  for (const texture of textures) { texture.source?.data?.close?.(); texture.dispose(); }
  for (const material of materials) material.dispose();
  for (const geometry of geometries) geometry.dispose();
}

export function prepareSoldierTemplate(scene) {
  const parts = [], bounds = new THREE.Box3();
  let material, triangles = 0;
  try {
    scene.updateMatrixWorld(true);
    const meshes = [];
    scene.traverse(node => {
      if (!node.matrixWorld.elements.every(Number.isFinite) || node.isSkinnedMesh) throw new Error('Invalid soldier transform.');
      if (node.isMesh) meshes.push(node);
    });
    if (meshes.length !== SOLDIER_PARTS.length) throw new Error('Soldier segment count differs from the pose contract.');
    for (const spec of SOLDIER_PARTS) {
      const matches = meshes.filter(node => node.name === spec.name);
      if (matches.length !== 1) throw new Error(`Missing soldier segment: ${spec.name}`);
      const node = matches[0], source = node.geometry;
      for (const name of ['position', 'normal', 'color']) {
        const attr = source.getAttribute(name);
        if (!attr || attr.count === 0 || attr.itemSize < 3 || attr.count > 100000) throw new Error(`Invalid soldier ${name}.`);
        for (let i = 0; i < attr.count; i++) if (![attr.getX(i), attr.getY(i), attr.getZ(i)].every(Number.isFinite)) throw new Error(`Non-finite soldier ${name}.`);
      }
      if (source.attributes.position.count !== source.attributes.color.count || source.attributes.normal.count !== source.attributes.position.count) throw new Error('Mismatched soldier attributes.');
      const count = source.index?.count ?? source.attributes.position.count;
      if (count % 3) throw new Error('Invalid soldier triangles.');
      triangles += count / 3;
      if (triangles > MAX_TRIANGLES) throw new Error('Soldier exceeds the detail budget.');
      const geometry = source.clone().applyMatrix4(node.matrixWorld);
      parts.push({ ...spec, geometry });
      geometry.clearGroups();
      geometry.computeBoundingBox();
      if (!spec.optional) bounds.union(geometry.boundingBox);
      geometry.translate(...spec.pivot.map(value => -value));
      geometry.computeBoundingBox(); geometry.computeBoundingSphere();
    }
    const size = bounds.getSize(new THREE.Vector3());
    if (size.y < 1.6 || size.y > 1.9 || size.x > 1.1 || size.z > 1.2 || bounds.min.y < -0.02 || bounds.min.y > 0.02) throw new Error('Soldier is not at human scale with grounded feet.');
    material = modelMat(0xffffff, 0.86, 0.02, 0.2);
    material.vertexColors = true; material.side = THREE.FrontSide;
    let disposed = false;
    return {
      parts, material, triangles, bounds,
      dispose() { if (disposed) return; disposed = true; parts.forEach(part => part.geometry.dispose()); material.dispose(); },
    };
  } catch (error) {
    parts.forEach(part => part.geometry.dispose()); material?.dispose(); throw error;
  } finally { disposeScene(scene); }
}

export async function loadSoldierTemplate({ signal, fetcher = fetch } = {}) {
  const response = await fetcher(SOLDIER_URL, { signal, credentials: 'same-origin' });
  if (!response.ok) throw new Error(`Soldier asset unavailable (${response.status}).`);
  const buffer = await response.arrayBuffer();
  inspectSoldierContainer(buffer);
  const manager = new THREE.LoadingManager();
  manager.setURLModifier(() => { throw new Error('Soldier external resources are not allowed.'); });
  const gltf = await new GLTFLoader(manager).parseAsync(buffer, '');
  return prepareSoldierTemplate(gltf.scene);
}
