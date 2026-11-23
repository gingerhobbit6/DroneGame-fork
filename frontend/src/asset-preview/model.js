import { Box3, LoadingManager, Matrix4, Vector3 } from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { ASSETS, getAsset } from './catalogue.js';
import { embeddedPreviewImages } from './embedded-images.js';

export const MODEL_URL = ASSETS.apache.url;
const MAX_TRIANGLES = 750_000;
const materialsOf = (mesh) => Array.isArray(mesh.material) ? mesh.material : [mesh.material];

// A parked horizontal blade can reach below the static bounds when it turns.
// Work in each pivot's space to cover a full revolution, including model scale.
export function minimumSweptHeight(motions, minimumY) {
  const point = new Vector3(), relative = new Matrix4();
  for (const { object: pivot, axis } of motions) {
    const axial = 'xyz'.indexOf(axis), radial = [0, 1, 2].filter((index) => index !== axial);
    const matrix = pivot.matrixWorld.elements, inverse = pivot.matrixWorld.clone().invert();
    const verticalRadius = Math.hypot(...radial.map((index) => matrix[index * 4 + 1]));
    pivot.traverse((object) => {
      if (!object.isMesh) return;
      relative.multiplyMatrices(inverse, object.matrixWorld);
      const position = object.geometry.getAttribute('position');
      for (let index = 0; index < position.count; index++) {
        point.fromBufferAttribute(position, index).applyMatrix4(relative);
        const radius = Math.hypot(...radial.map((component) => point.getComponent(component)));
        const centreY = matrix[13] + point.getComponent(axial) * matrix[axial * 4 + 1];
        minimumY = Math.min(minimumY, centreY - radius * verticalRadius);
      }
    });
  }
  return minimumY;
}

// Reject broken exports before they can put NaN bounds or transforms into the view.
export function inspectModel(root, asset = ASSETS.apache) {
  let triangles = 0, meshCount = 0;
  const materials = new Set();
  root.traverse((object) => {
    if (![...object.position, ...object.scale, ...object.quaternion].every(Number.isFinite)) throw new Error('Invalid model transform.');
    if (!object.isMesh) return;
    const position = object.geometry.getAttribute('position');
    if (!position || !position.count) throw new Error('The model contains an empty mesh.');
    for (let i = 0; i < position.count; i++) {
      if (![position.getX(i), position.getY(i), position.getZ(i)].every(Number.isFinite)) throw new Error('Invalid model geometry.');
    }
    triangles += (object.geometry.index?.count ?? position.count) / 3;
    meshCount++;
    const assigned = materialsOf(object);
    if (!assigned.length || assigned.some((material) => !material?.isMaterial)) throw new Error('Invalid model material.');
    assigned.forEach((material) => {
      const values = [material.opacity, material.roughness, material.metalness, ...(material.color?.toArray() ?? [])].filter((value) => value !== undefined);
      if (!values.every(Number.isFinite)) throw new Error('Invalid model material.');
      materials.add(material);
    });
  });
  if (!meshCount || triangles > MAX_TRIANGLES) throw new Error('The model exceeds this preview’s geometry limit or is empty.');
  root.updateMatrixWorld(true);
  const bounds = new Box3().setFromObject(root, true), size = bounds.getSize(new Vector3());
  if (![...size].every((value) => Number.isFinite(value) && value > 0 && value < asset.maxDimension)) throw new Error('Invalid model dimensions.');
  const motions = asset.motions.map((motion) => ({ ...motion, object: root.getObjectByName(motion.name) }));
  if (motions.some((motion) => !motion.object)) throw new Error('The model is missing a named moving assembly.');
  const sweptMinY = minimumSweptHeight(motions, bounds.min.y);
  const parts = Object.fromEntries(motions.map((motion) => [motion.key, motion.object]));
  return { triangles, meshCount, materialCount: materials.size, materials, bounds, size, motions, sweptMinY, ...parts };
}

export function localResourceURL(url, base) {
  if (url.startsWith('data:')) return url;
  const target = new URL(url, base);
  if (target.origin !== new URL(base).origin) throw new Error('External model resources are not allowed.');
  return target.href;
}

export async function loadAsset(id, onProgress = () => {}) {
  const asset = getAsset(id);
  const manager = new LoadingManager();
  manager.setURLModifier((url) => localResourceURL(url, location.href));
  const loader = new GLTFLoader(manager), checkImages = embeddedPreviewImages(loader);
  const gltf = await loader.loadAsync(asset.url, onProgress);
  try {
    checkImages();
    const model = inspectModel(gltf.scene, asset);
    gltf.scene.traverse((object) => {
      if (!object.isMesh) return;
      object.castShadow = materialsOf(object).every((material) => !material.transparent);
      object.receiveShadow = true;
    });
    return { root: gltf.scene, ...model };
  } catch (error) {
    disposeModel(gltf.scene);
    throw error;
  }
}

export const loadApache = (onProgress) => loadAsset('apache', onProgress);

// Display animation only. This is not an engine-speed or flight simulation.
export function advanceRotors(model, seconds) {
  if (!Number.isFinite(seconds) || seconds <= 0) return;
  const delta = Math.min(seconds, 0.05);
  const motions = model.motions ?? ASSETS.apache.motions.map((motion) => ({ ...motion, object: model[motion.key] }));
  for (const { object, axis, speed } of motions) object.rotation[axis] = (object.rotation[axis] + delta * speed) % (Math.PI * 2);
}

export function wireframeController(materials) {
  const original = new Map([...materials].map((material) => [material, material.wireframe]));
  return (enabled) => original.forEach((wireframe, material) => { material.wireframe = enabled ? true : wireframe; });
}

export function disposeModel(root) {
  const geometry = new Set(), materials = new Set(), textures = new Set();
  root.traverse((object) => {
    if (!object.isMesh) return;
    geometry.add(object.geometry);
    materialsOf(object).forEach((material) => { if (material?.isMaterial) materials.add(material); });
  });
  materials.forEach((material) => Object.values(material).forEach((value) => { if (value?.isTexture) textures.add(value); }));
  geometry.forEach((value) => value.dispose());
  materials.forEach((value) => value.dispose());
  textures.forEach((value) => { value.source?.data?.close?.(); value.dispose(); });
}
