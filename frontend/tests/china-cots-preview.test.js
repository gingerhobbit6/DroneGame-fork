import { describe, expect, it } from 'vitest';
import { Box3, BoxGeometry, Group, Mesh, MeshStandardMaterial, PerspectiveCamera, Vector3 } from 'three';
import { ASSETS, assetForLocation } from '../src/asset-preview/catalogue.js';
import { advanceRotors, inspectModel } from '../src/asset-preview/model.js';
import { fitViewPosition, groundPlacement } from '../src/asset-preview/stage.js';
import { REAL_DRONES } from '../src/sim/config/real-drones.js';
import { EXTRA_REAL_DRONES } from '../src/sim/config/real-drones-extra.js';
import { COTS_DRONES } from '../src/sim/config/real-drones-cots.js';

const origins = ['China', 'Commercial off the shelf'];
const additions = Object.values(ASSETS).filter((asset) => origins.includes(asset.origin));
const game = { ...REAL_DRONES, ...EXTRA_REAL_DRONES, ...COTS_DRONES };

function aircraft(asset) {
  const root = new Group(), body = new Mesh(new BoxGeometry(...asset.dimensions), new MeshStandardMaterial());
  body.position.fromArray(asset.centre); root.add(body);
  asset.motions.forEach(({ name }, index) => {
    const pivot = new Group(); pivot.name = name;
    pivot.position.set((index % 2 ? -1 : 1) * asset.dimensions[0] * 0.2, asset.centre[1], (index < 2 ? 1 : -1) * asset.dimensions[2] * 0.2);
    const blade = new Mesh(new BoxGeometry(0.05, 0.005, 0.01), body.material);
    blade.position.x = 0.025;
    pivot.add(blade); root.add(pivot);
  });
  return root;
}

describe('Chinese and commercial aircraft study coverage', () => {
  it.each(origins)('covers the game’s complete %s roster', (origin) => {
    const expected = Object.entries(game).filter(([, value]) => value.origin === origin).map(([id]) => id).sort();
    expect(additions.filter((asset) => asset.origin === origin).map(({ id }) => id).sort()).toEqual(expected);
  });

  it.each(additions.map(({ id }) => id))('routes %s through a fixed local asset path', (id) => {
    expect(assetForLocation('/drones.html', `?asset=${id}&url=https://external.invalid/model.glb`)).toBe(ASSETS[id]);
    expect(ASSETS[id].url).toBe(`/assets/${id}/${id}.glb`);
    expect(ASSETS[id].href).toBe(`/drones.html?asset=${id}`);
  });
});

describe('additional moving assemblies', () => {
  it('requires six distinct Agras pivots and preserves each authored phase on its vertical axis', () => {
    const root = aircraft(ASSETS.agrast30), model = inspectModel(root, ASSETS.agrast30);
    expect(model.motions.map(({ name }) => name)).toEqual(['rotor_1', 'rotor_2', 'rotor_3', 'rotor_4', 'rotor_5', 'rotor_6']);
    expect(new Set(model.motions.map(({ object }) => object)).size).toBe(6);
    const starts = model.motions.map(({ object }, index) => {
      object.rotation.set(0.15, 0.3 + index * 0.2, 0.25);
      return object.rotation.clone();
    });
    advanceRotors(model, 0.02);
    model.motions.forEach(({ object, axis, speed }, index) => {
      expect(axis).toBe('y');
      expect(object.rotation.y).toBeCloseTo(starts[index].y + speed * 0.02);
      expect(object.rotation.x).toBe(starts[index].x); expect(object.rotation.z).toBe(starts[index].z);
    });
    root.remove(model.rotor_6);
    expect(() => inspectModel(root, ASSETS.agrast30)).toThrow('missing a named moving assembly');
  });

  it('animates Skywalker’s nose propeller and four lift rotors on their different axes', () => {
    const root = aircraft(ASSETS.skywalker), model = inspectModel(root, ASSETS.skywalker);
    expect(model.motions).toHaveLength(5);
    expect(model.motions.map(({ axis }) => axis)).toEqual(['z', 'y', 'y', 'y', 'y']);
    advanceRotors(model, 1 / 60);
    for (const { object, axis, speed } of model.motions) {
      expect(object.rotation[axis]).toBeCloseTo(speed / 60);
      for (const other of ['x', 'y', 'z'].filter((value) => value !== axis)) expect(object.rotation[other]).toBe(0);
    }
    root.remove(model.propeller);
    expect(() => inspectModel(root, ASSETS.skywalker)).toThrow('missing a named moving assembly');
  });

  it.each(additions.map(({ id }) => id))('uniformly resizes %s and its pivot offsets exactly once', (id) => {
    const asset = ASSETS[id], root = aircraft(asset), world = new Group();
    world.position.set(4, 1, -3); world.add(root); world.updateMatrixWorld(true);
    const initial = inspectModel(root, asset);
    const offsets = initial.motions.map(({ object }) => object.position.clone());
    for (const factor of [0.2, 1, 2.5]) {
      root.scale.setScalar(factor); world.updateMatrixWorld(true);
      const scaled = inspectModel(root, asset);
      expect(scaled.size.distanceTo(initial.size.clone().multiplyScalar(factor))).toBeLessThan(1e-8);
      scaled.motions.forEach(({ object }, index) => {
        const expected = offsets[index].clone().multiplyScalar(factor).add(world.position);
        expect(object.getWorldPosition(new Vector3()).distanceTo(expected)).toBeLessThan(1e-8);
        expect(object.scale.toArray()).toEqual([1, 1, 1]);
        expect(object.children[0].scale.toArray()).toEqual([1, 1, 1]);
      });
      advanceRotors(scaled, 0.02); world.updateMatrixWorld(true);
      for (const { object } of scaled.motions) {
        expect([...object.getWorldPosition(new Vector3()), ...object.quaternion].every(Number.isFinite)).toBe(true);
      }
    }
  });
});

describe('size-aware studio placement', () => {
  it.each([0.2, 1, 2.5])('keeps longitudinal blades above the floor at every phase after resizing by %s', (factor) => {
    const root = new Group(), material = new MeshStandardMaterial();
    const body = new Mesh(new BoxGeometry(0.2, 0.1, 0.6), material);
    body.position.y = 0.7; root.add(body);
    const pivot = new Group(); pivot.name = 'propeller'; pivot.position.set(0, 0.7, -0.3); pivot.rotation.z = 0.37;
    const blade = new Mesh(new BoxGeometry(0.32, 0.008, 0.02), material);
    blade.position.x = 0.025; blade.rotation.set(0.1, 0.2, 0.3); pivot.add(blade); root.add(pivot);
    root.position.set(1, 3, -2); root.scale.setScalar(factor);
    const model = inspectModel(root, ASSETS.ch901);
    const placement = groundPlacement(model.bounds, ASSETS.ch901.scale * factor, model.sweptMinY);
    for (let phase = 0; phase < Math.PI * 2; phase += Math.PI / 16) {
      pivot.rotation.z = phase; root.updateMatrixWorld(true);
      const position = blade.geometry.getAttribute('position');
      for (let index = 0; index < position.count; index++) {
        const point = new Vector3().fromBufferAttribute(position, index).applyMatrix4(blade.matrixWorld);
        expect(point.y).toBeGreaterThan(placement.floorY);
      }
    }
    expect(placement.lightTarget.toArray()).toEqual(model.bounds.getCenter(new Vector3()).toArray());
  });

  for (const asset of additions) {
    it.each(['quarter', 'side', 'front', 'top'])(`fits ${asset.id} in %s on desktop and portrait`, (name) => {
      for (const aspect of [16 / 9, 393 / 852]) {
        const camera = new PerspectiveCamera(42, aspect, 0.001, 1000);
        camera.position.copy(fitViewPosition(name, aspect, asset));
        camera.lookAt(...asset.views[name].target); camera.updateMatrixWorld(true);
        for (const x of [-1, 1]) for (const y of [-1, 1]) for (const z of [-1, 1]) {
          const point = new Vector3(...[x, y, z].map((sign, axis) => asset.centre[axis] + sign * asset.dimensions[axis] / 2)).project(camera);
          expect(Math.abs(point.x)).toBeLessThan(0.9); expect(Math.abs(point.y)).toBeLessThan(0.9);
        }
      }
    });
  }

  it.each(['mini4pro', 'agrast30', 'wingloong2'])('places the floor and lights from %s bounds, independently of its authoring offset', (id) => {
    const asset = ASSETS[id];
    const bounds = new Box3().setFromCenterAndSize(new Vector3(...asset.centre).addScalar(3), new Vector3(...asset.dimensions));
    const placement = groundPlacement(bounds, asset.scale);
    expect(placement.floorY).toBeLessThan(bounds.min.y);
    expect(bounds.min.y - placement.floorY).toBeCloseTo(0.025 * asset.scale);
    expect(placement.lightTarget.toArray()).toEqual(bounds.getCenter(new Vector3()).toArray());
    expect(asset.groundToModel).toBe(true);
  });
});
