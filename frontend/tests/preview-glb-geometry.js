import { expect } from 'vitest';
import { Matrix4, PerspectiveCamera, Texture, Vector3 } from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { disposeModel, inspectModel } from '../src/asset-preview/model.js';
import { fitViewPosition, groundPlacement } from '../src/asset-preview/stage.js';

function assertFraming(root, asset) {
  const point = new Vector3(), matrix = new Matrix4();
  for (const aspect of [16 / 9, 393 / 852]) for (const view of ['quarter', 'side', 'front', 'top']) {
    const camera = new PerspectiveCamera(42, aspect, 0.001, 1000);
    camera.position.copy(fitViewPosition(view, aspect, asset)); camera.lookAt(...asset.views[view].target); camera.updateMatrixWorld(true);
    const projection = new Matrix4().multiplyMatrices(camera.projectionMatrix, camera.matrixWorldInverse);
    let maximumX = 0, maximumY = 0;
    root.traverse((object) => {
      if (!object.isMesh) return;
      matrix.multiplyMatrices(projection, object.matrixWorld);
      const position = object.geometry.getAttribute('position');
      for (let index = 0; index < position.count; index++) {
        point.fromBufferAttribute(position, index).applyMatrix4(matrix);
        maximumX = Math.max(maximumX, Math.abs(point.x)); maximumY = Math.max(maximumY, Math.abs(point.y));
      }
    });
    expect(maximumX, `${asset.id} ${view} horizontal framing at ${aspect}`).toBeLessThan(1);
    expect(maximumY, `${asset.id} ${view} vertical framing at ${aspect}`).toBeLessThan(1);
  }
}

function assertMovingClearance(root, asset, model) {
  const floorY = asset.groundToModel ? groundPlacement(model.bounds, asset.scale, model.sweptMinY).floorY : -0.025 * asset.scale;
  const starts = model.motions.map(({ object }) => object.rotation.clone()), meshes = new Set();
  for (const { object } of model.motions) object.traverse((child) => { if (child.isMesh) meshes.add(child); });
  let lowest = model.bounds.min.y;
  const point = new Vector3();
  for (let phase = 0; phase < 16; phase++) {
    model.motions.forEach(({ object, axis }, index) => { object.rotation[axis] = starts[index][axis] + phase * Math.PI / 8; });
    root.updateMatrixWorld(true);
    for (const mesh of meshes) {
      const position = mesh.geometry.getAttribute('position');
      for (let index = 0; index < position.count; index++) {
        point.fromBufferAttribute(position, index).applyMatrix4(mesh.matrixWorld);
        lowest = Math.min(lowest, point.y);
      }
    }
  }
  model.motions.forEach(({ object }, index) => object.rotation.copy(starts[index]));
  root.updateMatrixWorld(true);
  expect(lowest, `${asset.id} moving parts clear the floor`).toBeGreaterThan(floorY);
  expect(model.sweptMinY).toBeLessThanOrEqual(lowest + 1e-6);
}

function assertUniformScaling(root, asset, initial) {
  const original = root.scale.clone(), origin = root.getWorldPosition(new Vector3());
  const pivots = initial.motions.map(({ object }) => object.getWorldPosition(new Vector3()));
  for (const factor of [0.25, 2]) {
    root.scale.copy(original).multiplyScalar(factor);
    const scaled = inspectModel(root, asset);
    expect(scaled.size.distanceTo(initial.size.clone().multiplyScalar(factor))).toBeLessThan(1e-5);
    expect(scaled.sweptMinY).toBeCloseTo(origin.y + (initial.sweptMinY - origin.y) * factor, 5);
    scaled.motions.forEach(({ object }, index) => {
      const expected = pivots[index].clone().sub(origin).multiplyScalar(factor).add(origin);
      const actual = object.getWorldPosition(new Vector3());
      expect([...actual, ...object.quaternion].every(Number.isFinite)).toBe(true);
      expect(actual.distanceTo(expected)).toBeLessThan(1e-5);
    });
  }
  root.scale.copy(original); root.updateMatrixWorld(true);
}

export async function assertGeneratedGeometry(bytes, asset, triangles) {
  // Exercise the production loader and real geometry without browser image APIs.
  // The calling test separately verifies every embedded image buffer.
  const loader = new GLTFLoader().register(() => ({ name: 'TEST_EMBEDDED_IMAGES', loadTexture: async () => new Texture() }));
  const { scene } = await loader.parseAsync(bytes.buffer.slice(bytes.byteOffset, bytes.byteOffset + bytes.byteLength), '');
  try {
    const model = inspectModel(scene, asset);
    expect(model.triangles).toBe(triangles);
    assertFraming(scene, asset);
    assertMovingClearance(scene, asset, model);
    assertUniformScaling(scene, asset, model);
  } finally { disposeModel(scene); }
}
