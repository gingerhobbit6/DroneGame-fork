// A close-range detail layer. Camera/quality never alter simulated size or speed.
import { Frustum, Matrix4, Sphere, Vector3 } from 'three';
import { WORLD } from '../sim/config/index.js';
import { assetSpec } from './asset-library.js';
import { view } from './view.js';

const frustum = new Frustum(), matrix = new Matrix4(), sphere = new Sphere();
const size = new Vector3(), minimum = new Vector3();
export const MODEL_DETAIL_PIXELS = 9;

// Artwork is authored in metres. At map zoom the renderer enlarges objects to
// keep them legible, so use the same scene units per metre for their screen size.
export function modelDetailVisible(spec, position, camera, selected = false, scale = 1 / WORLD.metresPerUnit) {
  if (!spec || !camera || !position || view.modelDetail === false) return false;
  size.fromArray(spec.max).sub(minimum.fromArray(spec.min));
  const radius = size.length() * scale / 2;
  const distance = Math.max(radius, camera.position.distanceTo(position));
  const pixels = radius * 2 * (globalThis.innerHeight || 768)
    / (2 * distance * Math.tan((camera.fov || 55) * Math.PI / 360));
  if (pixels < (selected ? 3 : MODEL_DETAIL_PIXELS)) return false;
  camera.updateMatrixWorld();
  matrix.multiplyMatrices(camera.projectionMatrix, camera.matrixWorldInverse);
  frustum.setFromProjectionMatrix(matrix);
  sphere.center.copy(position); sphere.radius = radius;
  return frustum.intersectsSphere(sphere);
}

export function createModelVisual(parent, assets) {
  let handle = null, currentId = null, currentUnseen = false, nextRequest = 0;
  function release() {
    if (handle) { parent.remove(handle.root); handle.release(); handle = null; }
  }
  return {
    sync({ id, position, camera, scale, enabled = true, unseen = false, seconds = 0, selected = false, wheelTravel = 0 }) {
      const now = performance.now(); // retries also work while replay is paused
      const spec = assetSpec(id);
      if (!assets || !enabled || !modelDetailVisible(spec, position, camera, selected, scale)) { release(); return null; }
      if (id !== currentId || unseen !== currentUnseen) {
        release(); currentId = id; currentUnseen = unseen; nextRequest = 0;
      }
      if (!handle) {
        handle = assets.instantiate(id, { unseen });
        if (handle) { parent.add(handle.root); handle.root.name = `model:${id}`; }
        else if (now >= nextRequest) {
          nextRequest = now + 1000;
          assets.request(id).catch(() => {}); // the existing model remains visible
        }
      }
      if (!handle) return null;
      const height = spec.max[1] - spec.min[1], wheelRadius = Math.max(.15, height * .2);
      for (const motion of handle.motions) {
        const delta = motion.name.startsWith('wheel') ? wheelTravel / wheelRadius : seconds * motion.speed;
        motion.object.rotation[motion.axis] += delta;
      }
      return handle;
    },
    release, dispose: release,
    get handle() { return handle; },
  };
}
