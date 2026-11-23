// Detach only an instance's authored device hierarchy. The cached geometry and
// materials remain owned by the asset library, including the hidden old carrier.
import { Box3, Matrix4, Vector3 } from 'three';

export function payloadBounds(node) {
  node.updateWorldMatrix(true, true);
  const inverse = new Matrix4().copy(node.matrixWorld).invert(), transform = new Matrix4();
  const bounds = new Box3(), point = new Vector3();
  node.traverse(object => {
    if (!object.isMesh) return;
    transform.multiplyMatrices(inverse, object.matrixWorld);
    const positions = object.geometry.attributes.position;
    for (let index = 0; index < positions.count; index++) {
      point.fromBufferAttribute(positions, index).applyMatrix4(transform); bounds.expandByPoint(point);
    }
  });
  return bounds;
}

export function checkedMounting(scene, spec) {
  if (!spec.mounting) return null;
  const descriptor = spec.mounting, found = [];
  scene.traverse(node => { if (node.name === descriptor.node) found.push(node); });
  const node = found[0];
  if (spec.category !== 'vehicle' || descriptor.node !== 'equipment_payload' || found.length !== 1
    || node.isMesh || !node.quaternion.equals(node.quaternion.clone().identity())
    || node.scale.toArray().some(value => Math.abs(value - 1) > 1e-6)) throw new Error('Invalid detachable equipment hierarchy.');
  const bounds = payloadBounds(node);
  if (bounds.isEmpty()) throw new Error('Empty detachable equipment.');
  for (const key of ['min', 'max']) {
    const value = descriptor[key];
    if (!Array.isArray(value) || value.length !== 3 || !value.every(Number.isFinite)
      || bounds[key].distanceTo(new Vector3(...value)) > .01) throw new Error('Detachable equipment bounds differ from its registry.');
  }
  return { node: descriptor.node, min: [...descriptor.min], max: [...descriptor.max] };
}

export const canDetachPayload = spec => spec?.category === 'vehicle'
  && !!(spec.mounting || spec.articulation?.head || spec.articulation?.spin);

export function detachPayload(handle) {
  if (handle.parts.payload) return handle.parts.payload;
  const { root, parts, spec } = handle;
  const node = spec.mounting ? root.getObjectByName(spec.mounting.node) : parts.head ?? parts.spin;
  if (!node) return null;
  root.updateMatrixWorld(true);
  const content = root.children[0];
  root.attach(node); // retain the authored axes before resetting its slot origin
  content.visible = false; node.position.set(0, 0, 0);
  const bounds = payloadBounds(node), descendants = new Set(); node.traverse(child => descendants.add(child));
  handle.motions = handle.motions.filter(motion => descendants.has(motion.object));
  parts.payload = { node, minY: bounds.min.y, mast: !spec.mounting && !parts.head && !!parts.spin };
  return parts.payload;
}

export function positionPayload(handle, attachment) {
  const payload = detachPayload(handle);
  if (!payload) return;
  payload.node.position.copy(attachment); payload.node.position.y -= payload.minY;
}
