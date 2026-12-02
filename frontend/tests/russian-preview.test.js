import { describe, expect, it } from 'vitest';
import { BoxGeometry, Group, Mesh, MeshStandardMaterial, PerspectiveCamera, Vector3 } from 'three';
import { ASSETS, assetForLocation, getAsset } from '../src/asset-preview/catalogue.js';
import { advanceRotors, inspectModel } from '../src/asset-preview/model.js';
import { fitViewPosition } from '../src/asset-preview/stage.js';
import { REAL_DRONES } from '../src/sim/config/real-drones.js';
import { EXTRA_REAL_DRONES } from '../src/sim/config/real-drones-extra.js';

const DIMENSIONS = {
  geran2: [2.5, 0.8, 3.5], geran3: [2.5, 0.8, 3.5], lancet3: [0.72, 0.72, 1.65],
  molniya2: [1.6, 0.5, 1.6], kvn: [0.85, 0.4, 0.85], gerbera: [2.5, 0.6, 2.375],
};

function aircraft(id) {
  const root = new Group();
  root.add(new Mesh(new BoxGeometry(...DIMENSIONS[id]), new MeshStandardMaterial()));
  for (const { name } of ASSETS[id].motions) {
    const part = new Group(); part.name = name; root.add(part);
  }
  return root;
}

describe('Russian aircraft study coverage', () => {
  it('covers every Russia-origin drone in the game catalogue without reclassifying Shahed', () => {
    const inGame = Object.entries({ ...REAL_DRONES, ...EXTRA_REAL_DRONES }).filter(([, entry]) => entry.origin === 'Russia').map(([id]) => id).sort();
    const inViewer = Object.values(ASSETS).filter((entry) => entry.origin === 'Russia').map(({ id }) => id).sort();
    expect(inViewer).toEqual(inGame);
    expect(ASSETS.shahed136.origin).toBe('Iran');
  });

  it.each(Object.keys(DIMENSIONS))('selects %s only through its trusted catalogue entry', (id) => {
    expect(assetForLocation('/drones.html', `?asset=${id}`)).toBe(ASSETS[id]);
    expect(getAsset(id).url).toBe(`/assets/${id}/${id}.glb`);
  });

  it.each(['__proto__', 'constructor', 'toString', '../../private', 'https://outside.invalid/model.glb', '//outside.invalid/model.glb'])('does not accept %s as an asset location', (value) => {
    expect(assetForLocation('/drones.html', `?asset=${encodeURIComponent(value)}`)).toBe(ASSETS.orlan10);
    expect(() => getAsset(value)).toThrow('Unknown asset');
  });
});

describe('different aircraft moving assemblies', () => {
  it('accepts a jet with no exposed rotating parts and leaves it unchanged', () => {
    const root = aircraft('geran3'), result = inspectModel(root, ASSETS.geran3);
    expect(result.motions).toEqual([]);
    advanceRotors(result, 1 / 60);
    expect(root.rotation.toArray()).toEqual([0, 0, 0, 'XYZ']);
  });

  it('requires both Molniya tractor propellers and spins them on their longitudinal axes', () => {
    const root = aircraft('molniya2'), result = inspectModel(root, ASSETS.molniya2);
    advanceRotors(result, 1 / 60);
    expect(result.propeller_left.rotation.z).toBeCloseTo(32 / 60);
    expect(result.propeller_right.rotation.z).toBeCloseTo(-32 / 60);
    root.remove(result.propeller_right);
    expect(() => inspectModel(root, ASSETS.molniya2)).toThrow('missing a named moving assembly');
  });

  it('requires four distinct KVN rotor pivots and turns only their vertical axes', () => {
    const root = aircraft('kvn'), result = inspectModel(root, ASSETS.kvn);
    expect(new Set(result.motions.map(({ object }) => object)).size).toBe(4);
    advanceRotors(result, 1 / 60);
    for (const { object, speed } of result.motions) {
      expect(object.rotation.y).toBeCloseTo(speed / 60);
      expect(object.rotation.x).toBe(0); expect(object.rotation.z).toBe(0);
    }
    root.remove(result.rotor_fl);
    expect(() => inspectModel(root, ASSETS.kvn)).toThrow('missing a named moving assembly');
  });

  it.each(['kvn', 'molniya2'])('preserves the authored rotor phases and other rotations for %s', (id) => {
    const result = inspectModel(aircraft(id), ASSETS[id]);
    const starts = result.motions.map(({ object, axis }, index) => {
      object.rotation.set(0.15, 0.25, 0.35);
      object.rotation[axis] = 1.3 + index * 0.2;
      return object.rotation.clone();
    });
    advanceRotors(result, 0.02);
    result.motions.forEach(({ object, axis, speed }, index) => {
      expect(object.rotation[axis]).toBeCloseTo(starts[index][axis] + speed * 0.02);
      for (const other of ['x', 'y', 'z'].filter((value) => value !== axis)) expect(object.rotation[other]).toBe(starts[index][other]);
    });
  });
});

describe('Russian aircraft overview framing', () => {
  for (const [id, [width, height, length]] of Object.entries(DIMENSIONS)) {
    it.each(['quarter', 'side', 'front', 'top'])(`keeps ${id} visible in %s on landscape and portrait screens`, (name) => {
      const asset = ASSETS[id];
      for (const aspect of [16 / 9, 393 / 852]) {
        const camera = new PerspectiveCamera(42, aspect, 0.005, 200);
        camera.position.copy(fitViewPosition(name, aspect, asset));
        camera.lookAt(...asset.views[name].target); camera.updateMatrixWorld(true);
        for (const x of [-width / 2, width / 2]) for (const y of [0.7 - height / 2, 0.7 + height / 2]) for (const z of [-length / 2, length / 2]) {
          const point = new Vector3(x, y, z).project(camera);
          expect(Math.abs(point.x)).toBeLessThan(1);
          expect(Math.abs(point.y)).toBeLessThan(1);
        }
      }
    });
  }
});
