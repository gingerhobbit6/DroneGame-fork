// Templates own GPU resources; instances only own their object hierarchy.
import { Box3, Group, MeshStandardMaterial, Object3D, Vector3 } from 'three';
import { checkedEquipment, instantiateEquipment } from './equipment-parts.js';
import { checkedMounting } from './mounted-payload.js';

const materialsOf = mesh => [].concat(mesh.material ?? []);
const MAX_TRIANGLES = 32000, MAX_MESHES = 128;

function checkedEmitter(scene, articulation) {
  const emitter = articulation?.emitter;
  if (emitter == null) return null;
  if (!['beam', 'launch', 'gun'].includes(emitter.kind) || !Array.isArray(emitter.position) || emitter.position.length !== 3
    || !emitter.position.every(value => Number.isFinite(value) && Math.abs(value) <= 120)
    || (emitter.node !== null && (typeof emitter.node !== 'string' || !emitter.node || emitter.node !== articulation.head || !scene.getObjectByName(emitter.node)))) {
    throw new Error('Invalid runtime emitter anchor.');
  }
  return { node: emitter.node, position: [...emitter.position], kind: emitter.kind };
}

export function disposeAssetScene(scene, extraMaterials = [], externalTextures = new Set()) {
  const geometries = new Set(), materials = new Set(extraMaterials), textures = new Set(), images = new Set();
  scene?.traverse(node => {
    if (node.geometry) geometries.add(node.geometry);
    materialsOf(node).forEach(material => { if (material?.isMaterial) materials.add(material); });
  });
  for (const material of materials) for (const value of Object.values(material)) if (value?.isTexture && !externalTextures.has(value)) textures.add(value);
  for (const texture of textures) { images.add(texture.source?.data); texture.dispose(); }
  for (const image of images) image?.close?.();
  for (const material of materials) material.dispose();
  for (const geometry of geometries) geometry.dispose();
}

function memoryBytes(scene) {
  const arrays = new Set(), sources = new Set();
  let bytes = 0;
  scene.traverse(node => {
    if (!node.isMesh) return;
    for (const attr of [...Object.values(node.geometry.attributes), node.geometry.index].filter(Boolean)) {
      const array = attr.isInterleavedBufferAttribute ? attr.data.array : attr.array;
      if (!arrays.has(array)) { arrays.add(array); bytes += array.byteLength; }
    }
    for (const material of materialsOf(node)) for (const value of Object.values(material)) {
      if (!value?.isTexture || sources.has(value.source)) continue;
      sources.add(value.source);
      const data = value.source.data;
      bytes += (data?.width ?? 512) * (data?.height ?? 512) * 4 * 4 / 3;
    }
  });
  return Math.ceil(bytes);
}

export function prepareAssetTemplate(scene, spec) {
  let grey;
  try {
    scene.updateMatrixWorld(true);
    let triangles = 0, meshes = 0;
    scene.traverse(node => {
      if (!node.matrixWorld.elements.every(Number.isFinite) || node.isSkinnedMesh) throw new Error('Invalid runtime asset transform.');
      if (!node.isMesh) return;
      meshes++;
      const geometry = node.geometry, position = geometry.getAttribute('position');
      if (!position || position.itemSize !== 3 || !position.count || position.count > MAX_TRIANGLES * 3) throw new Error('Invalid runtime asset geometry.');
      for (const attr of Object.values(geometry.attributes)) {
        if (attr.count !== position.count || attr.itemSize > 4) throw new Error('Mismatched runtime asset attributes.');
        for (let i = 0; i < attr.count; i++) for (let c = 0; c < attr.itemSize; c++) {
          if (!Number.isFinite(attr.getComponent(i, c))) throw new Error('Non-finite runtime asset geometry.');
        }
      }
      const count = geometry.index?.count ?? position.count;
      if (count % 3) throw new Error('Invalid runtime asset triangles.');
      if (geometry.index) for (let i = 0; i < count; i++) {
        const index = geometry.index.getX(i);
        if (!Number.isInteger(index) || index < 0 || index >= position.count) throw new Error('Invalid runtime asset index.');
      }
      triangles += count / 3;
      if (triangles > MAX_TRIANGLES || meshes > MAX_MESHES) throw new Error('Runtime asset exceeds its geometry budget.');
      const materials = materialsOf(node);
      if (!materials.length || materials.some(material => !material?.isMaterial)) throw new Error('Missing runtime asset material.');
      for (const material of materials) {
        const values = [material.opacity, material.roughness, material.metalness, ...(material.color?.toArray() ?? [])].filter(v => v !== undefined);
        if (!values.every(Number.isFinite)) throw new Error('Invalid runtime asset material.');
      }
      node.castShadow = materials.every(material => !material.transparent);
      node.receiveShadow = true;
    });
    if (!meshes || triangles !== spec.triangles || meshes !== spec.meshes) {
      throw new Error(`Runtime asset differs from its registry (${triangles}/${spec.triangles} triangles, ${meshes}/${spec.meshes} meshes).`);
    }
    const bounds = new Box3().setFromObject(scene, true), size = bounds.getSize(new Vector3());
    if (![...size].every(value => Number.isFinite(value) && value > 0 && value < 120)) throw new Error('Invalid runtime asset dimensions.');
    for (const key of ['min', 'max']) {
      if (!Array.isArray(spec[key]) || spec[key].length !== 3 || !spec[key].every(Number.isFinite)
        || bounds[key].distanceTo(new Vector3(...spec[key])) > .01) throw new Error('Runtime asset bounds differ from its registry.');
    }
    for (const motion of spec.motions ?? []) {
      if (!['x', 'y', 'z'].includes(motion.axis) || !Number.isFinite(motion.speed) || !scene.getObjectByName(motion.name)) throw new Error('Missing runtime asset motion pivot.');
    }
    for (const name of [spec.articulation?.head, spec.articulation?.spin].filter(Boolean)) {
      if (!scene.getObjectByName(name)) throw new Error('Missing runtime equipment pivot.');
    }
    if (!Number.isFinite(spec.articulation?.yawOffset ?? 0)) throw new Error('Invalid runtime equipment yaw offset.');
    const equipment = checkedEquipment(scene, spec), emitter = checkedEmitter(scene, spec.articulation);
    checkedMounting(scene, spec);
    const root = new Group(), offset = new Group(), centre = bounds.getCenter(new Vector3());
    if (!equipment) offset.position.set(-centre.x, spec.category === 'vehicle' ? -bounds.min.y : -centre.y, -centre.z);
    offset.add(scene); root.add(offset);
    grey = new MeshStandardMaterial({ color: 0x6b777e, roughness: .85, metalness: .02 });
    let disposed = false;
    const externalTextures = new Set();
    return {
      root, spec, grey, triangles, meshes, bounds, size, emitter, equipment, residentBytes: memoryBytes(scene),
      setEnvironment(texture) {
        if (disposed || !texture?.isTexture) return;
        externalTextures.add(texture);
        const materials = new Set([grey]);
        scene.traverse(node => { if (node.isMesh) materialsOf(node).forEach(material => materials.add(material)); });
        for (const material of materials) { material.envMap = texture; material.envMapIntensity = .4; material.needsUpdate = true; }
      },
      dispose() { if (disposed) return; disposed = true; disposeAssetScene(scene, [grey], externalTextures); },
    };
  } catch (error) { disposeAssetScene(scene, grey ? [grey] : []); throw error; }
}

export function instantiateAsset(template, onRelease, { unseen = false } = {}) {
  const root = template.root.clone(true), spec = template.spec;
  if (unseen) root.traverse(node => { if (node.isMesh) node.material = Array.isArray(node.material) ? node.material.map(() => template.grey) : template.grey; });
  const motions = (spec.motions ?? []).map(motion => {
    const object = root.getObjectByName(motion.name);
    return { ...motion, object, restAngle: object.rotation[motion.axis] };
  });
  const articulation = spec.articulation ?? {};
  const equipment = instantiateEquipment(root, template.equipment);
  let emitter = null;
  if (template.emitter) {
    const anchor = template.emitter;
    emitter = new Object3D(); emitter.name = 'runtime_emitter';
    emitter.position.fromArray(anchor.position); emitter.userData.kind = anchor.kind;
    // A null node uses exported content coordinates, before the centring and
    // grounding wrapper. A named node uses that node's local metre coordinates.
    const parent = anchor.node === null ? root.children[0].children[0] : root.getObjectByName(anchor.node);
    parent.add(emitter);
  }
  const parts = {
    head: equipment?.head ?? (articulation.head ? root.getObjectByName(articulation.head) : null),
    spin: articulation.spin ? root.getObjectByName(articulation.spin) : null,
    yawOffset: articulation.yawOffset ?? 0,
    emitter,
    equipment,
    // These authored assemblies have no extending mast rig. Their metre height
    // remains constant; visual enlargement belongs to the scene adapter.
    raise() {},
  };
  let released = false;
  return { root, spec, motions, parts, release() {
    if (released) return;
    released = true; root.removeFromParent(); onRelease();
  } };
}
