import { afterEach, describe, expect, it, vi } from 'vitest';
import { BoxGeometry, Group, Mesh, MeshStandardMaterial, PerspectiveCamera, Vector3 } from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { ASSETS, assetForLocation, getAsset } from '../src/asset-preview/catalogue.js';
import { advanceRotors, inspectModel, loadAsset, localResourceURL } from '../src/asset-preview/model.js';
import { fitViewPosition, framingScale } from '../src/asset-preview/stage.js';

function drone() {
  const root = new Group(), propeller = new Group();
  root.add(new Mesh(new BoxGeometry(3.1, 0.6, 1.8), new MeshStandardMaterial()));
  propeller.name = 'propeller';
  root.add(propeller);
  return { root, propeller };
}

afterEach(() => vi.restoreAllMocks());

describe('trusted aircraft selection and loading', () => {
  it('keeps Apache URLs stable and gives the drone page a safe default', () => {
    expect(assetForLocation('/apache.html', '?asset=shahed136')).toBe(ASSETS.apache);
    expect(assetForLocation('/drones.html', '')).toBe(ASSETS.orlan10);
    expect(assetForLocation('/drones.html', '?asset=shahed136')).toBe(ASSETS.shahed136);
    expect(assetForLocation('/drones.html', '?asset=https://external.invalid/model.glb')).toBe(ASSETS.orlan10);
    expect(() => getAsset('__proto__')).toThrow('Unknown asset');
  });

  it('loads only the selected catalogue URL and returns its required propeller', async () => {
    const { root, propeller } = drone(), progress = vi.fn();
    const load = vi.spyOn(GLTFLoader.prototype, 'loadAsync').mockResolvedValue({ scene: root });
    const result = await loadAsset('orlan10', progress);
    expect(load).toHaveBeenCalledWith('/assets/orlan10/orlan10.glb', progress);
    expect(result.propeller).toBe(propeller);
    await expect(loadAsset('https://external.invalid/model.glb')).rejects.toThrow('Unknown asset');
    expect(load).toHaveBeenCalledTimes(1);
  });

  it('rejects external resources while permitting local and embedded textures', () => {
    const base = 'http://localhost:5199/drones.html?asset=orlan10';
    expect(localResourceURL('/assets/orlan10/paint.png', base)).toBe('http://localhost:5199/assets/orlan10/paint.png');
    expect(localResourceURL('blob:http://localhost:5199/texture', base)).toBe('blob:http://localhost:5199/texture');
    expect(localResourceURL('data:image/png;base64,AA', base)).toBe('data:image/png;base64,AA');
    expect(() => localResourceURL('//external.invalid/texture.png', base)).toThrow('External model resources');
    expect(() => localResourceURL('blob:https://external.invalid/texture', base)).toThrow('External model resources');
  });

  it('cleans up an invalid material without hiding the original validation failure', async () => {
    const { root } = drone(), mesh = root.children[0];
    mesh.material = null;
    const dispose = vi.spyOn(mesh.geometry, 'dispose');
    vi.spyOn(GLTFLoader.prototype, 'loadAsync').mockResolvedValue({ scene: root });
    await expect(loadAsset('orlan10')).rejects.toThrow('Invalid model material');
    expect(dispose).toHaveBeenCalledTimes(1);
  });
});

describe('drone validation and motion', () => {
  it.each(['orlan10', 'shahed136'])('turns the %s propeller only around its longitudinal axis', (id) => {
    const { root, propeller } = drone();
    const model = inspectModel(root, ASSETS[id]);
    advanceRotors(model, 1 / 60);
    expect(propeller.rotation.z).toBeCloseTo(ASSETS[id].motions[0].speed / 60);
    expect(propeller.rotation.x).toBe(0);
    expect(propeller.rotation.y).toBe(0);
    expect(root.position.toArray()).toEqual([0, 0, 0]);
  });

  it('rejects absent propellers, non-finite materials and drone exports at helicopter scale', () => {
    const { root, propeller } = drone();
    root.remove(propeller);
    expect(() => inspectModel(root, ASSETS.orlan10)).toThrow('missing a named moving assembly');
    root.add(propeller);
    root.children[0].material.roughness = NaN;
    expect(() => inspectModel(root, ASSETS.orlan10)).toThrow('Invalid model material');
    root.children[0].material.roughness = 1;
    root.scale.setScalar(10);
    expect(() => inspectModel(root, ASSETS.orlan10)).toThrow('Invalid model dimensions');
  });
});

describe('drone camera framing', () => {
  for (const [id, dimensions] of [['orlan10', [3.1, 0.6, 1.8]], ['shahed136', [2.5, 0.8, 3.5]]]) {
    it.each(['quarter', 'side', 'front', 'top'])(`fits ${id} in the %s view on desktop and portrait screens`, (name) => {
      const asset = ASSETS[id], [width, height, length] = dimensions;
      for (const aspect of [16 / 9, 393 / 852]) {
        const camera = new PerspectiveCamera(42, aspect, 0.01, 200);
        camera.position.copy(fitViewPosition(name, aspect, asset));
        camera.lookAt(...asset.views[name].target);
        camera.updateMatrixWorld(true);
        for (const x of [-width / 2, width / 2]) for (const y of [0.7 - height / 2, 0.7 + height / 2]) for (const z of [-length / 2, length / 2]) {
          const projected = new Vector3(x, y, z).project(camera);
          expect(Math.abs(projected.x)).toBeLessThan(1);
          expect(Math.abs(projected.y)).toBeLessThan(1);
        }
        expect(camera.position.distanceTo(new Vector3(...asset.views[name].target))).toBeLessThan(asset.maxDistance * framingScale(aspect));
      }
    });
  }

  it('looks at the tractor propeller in front and the pusher propeller behind', () => {
    expect(ASSETS.orlan10.views.detail.target[2]).toBeGreaterThan(0);
    expect(ASSETS.shahed136.views.detail.target[2]).toBeLessThan(0);
    expect(fitViewPosition('detail', 393 / 852, ASSETS.orlan10).toArray()).toEqual(ASSETS.orlan10.views.detail.position);
  });
});
