import { describe, expect, it } from 'vitest';
import { BoxGeometry, CylinderGeometry, Group, Mesh, MeshStandardMaterial, PerspectiveCamera, Vector3 } from 'three';
import { ASSETS, assetForLocation } from '../src/asset-preview/catalogue.js';
import { advanceRotors, inspectModel } from '../src/asset-preview/model.js';
import { fitViewPosition, groundPlacement } from '../src/asset-preview/stage.js';
import { REAL_DRONES } from '../src/sim/config/real-drones.js';
import { EXTRA_REAL_DRONES } from '../src/sim/config/real-drones-extra.js';
import { PATROL_VEHICLES } from '../src/sim/config/patrol.js';
import { STRUCTURES } from '../src/sim/config/systems.js';

const systemIds = ['gun_skyranger', 'gun_gepard', 'missile_hvm', 'missile_skysabre'];
const addedIds = ['shahed131', 'mohajer6', 'ababil2', 'hilux', 'patria', 'mule', ...systemIds];

function modelFor(asset) {
  const root = new Group(), body = new Mesh(new BoxGeometry(...asset.dimensions), new MeshStandardMaterial());
  body.position.fromArray(asset.centre); root.add(body);
  asset.motions.forEach(({ name }, index) => {
    const pivot = new Group(); pivot.name = name;
    pivot.position.set((index % 2 ? -1 : 1) * asset.dimensions[0] * 0.4, asset.centre[1], (index - 1) * 0.2);
    const part = new Mesh(new BoxGeometry(0.1, 0.02, 0.02), body.material);
    part.position.x = 0.02; pivot.add(part); root.add(pivot);
  });
  return root;
}

describe('Iranian aircraft and patrol vehicle coverage', () => {
  it('covers every Iranian aircraft in the game, including the existing Shahed-136', () => {
    const expected = Object.entries({ ...REAL_DRONES, ...EXTRA_REAL_DRONES }).filter(([, entry]) => entry.origin === 'Iran').map(([id]) => id).sort();
    expect(Object.values(ASSETS).filter((entry) => entry.origin === 'Iran').map(({ id }) => id).sort()).toEqual(expected);
    expect(ASSETS.shahed136.study).toBe('03');
  });

  it('retains all patrol vehicles configured in this checkout', () => {
    for (const id of Object.keys(PATROL_VEHICLES)) {
      expect(assetForLocation('/drones.html', `?asset=${id}`).patrolVehicle).toBe(true);
    }
    expect(assetForLocation('/drones.html', '?asset=themis')).toBe(ASSETS.mule);
  });

  it('covers the four selected mounted systems using their existing game IDs', () => {
    for (const id of systemIds) {
      expect(Object.hasOwn(STRUCTURES, id)).toBe(true);
      expect(ASSETS[id].mountedSystem).toBe(true);
      expect(ASSETS[id].group).toBe('Ground systems');
    }
  });

  it.each(addedIds)('selects %s through the fixed catalogue path', (id) => {
    expect(assetForLocation('/drones.html', `?asset=${id}`)).toBe(ASSETS[id]);
    expect(ASSETS[id].url).toBe(`/assets/${id}/${id}.glb`);
  });
});

describe('vehicle and propeller movement contracts', () => {
  it.each([['hilux', 4], ['patria', 6], ['gun_skyranger', 8], ['missile_skysabre', 8]])('turns all %s wheels on local X while preserving initial phases', (id, count) => {
    const root = modelFor(ASSETS[id]), model = inspectModel(root, ASSETS[id]);
    expect(model.motions).toHaveLength(count);
    expect(new Set(model.motions.map(({ object }) => object)).size).toBe(count);
    const starts = model.motions.map(({ object }, index) => {
      object.rotation.set(0.4 + index * 0.15, 0.1, 0.2); return object.rotation.clone();
    });
    advanceRotors(model, 0.02);
    model.motions.forEach(({ object, axis, speed }, index) => {
      expect(axis).toBe('x'); expect(object.rotation.x).toBeCloseTo(starts[index].x + speed * 0.02);
      expect(object.rotation.y).toBe(starts[index].y); expect(object.rotation.z).toBe(starts[index].z);
    });
    root.remove(model.motions[0].object);
    expect(() => inspectModel(root, ASSETS[id])).toThrow('missing a named');
  });

  it.each(['mule', 'gun_gepard', 'missile_hvm'])('keeps tracked %s static without requiring fictional rotors or wheel pivots', (id) => {
    const root = modelFor(ASSETS[id]), model = inspectModel(root, ASSETS[id]);
    expect(model.motions).toEqual([]); advanceRotors(model, 0.02);
    expect(root.rotation.toArray()).toEqual([0, 0, 0, 'XYZ']);
    expect(ASSETS[id].control).toBe('');
  });

  it.each(['shahed131', 'mohajer6', 'ababil2'])('requires and animates the %s rear propeller', (id) => {
    const root = modelFor(ASSETS[id]), model = inspectModel(root, ASSETS[id]);
    expect(model.motions.map(({ name, axis }) => [name, axis])).toEqual([['propeller', 'z']]);
    advanceRotors(model, 0.02);
    expect(model.propeller.rotation.z).not.toBe(0);
    root.remove(model.propeller);
    expect(() => inspectModel(root, ASSETS[id])).toThrow('missing a named');
  });

  it.each(['hilux', 'patria', 'gun_skyranger', 'missile_skysabre'])('resizes %s and all wheel offsets exactly once', (id) => {
    const asset = ASSETS[id], root = modelFor(asset), initial = inspectModel(root, asset);
    const offsets = initial.motions.map(({ object }) => object.position.clone());
    root.scale.setScalar(0.4);
    const resized = inspectModel(root, asset);
    expect(resized.size.distanceTo(initial.size.clone().multiplyScalar(0.4))).toBeLessThan(1e-8);
    resized.motions.forEach(({ object }, index) => {
      expect(object.getWorldPosition(new Vector3()).distanceTo(offsets[index].multiplyScalar(0.4))).toBeLessThan(1e-8);
      expect(object.scale.toArray()).toEqual([1, 1, 1]);
    });
  });

  it('keeps a rotating wheel’s full circumference above the studio floor', () => {
    const root = modelFor(ASSETS.hilux), pivot = root.getObjectByName('wheel_fl');
    const tyre = new Mesh(new CylinderGeometry(0.38, 0.38, 0.2, 24).rotateZ(Math.PI / 2), new MeshStandardMaterial());
    pivot.clear(); pivot.position.y = 0.38; pivot.add(tyre);
    const model = inspectModel(root, ASSETS.hilux), placement = groundPlacement(model.bounds, ASSETS.hilux.scale, model.sweptMinY);
    for (let angle = 0; angle < Math.PI * 2; angle += Math.PI / 8) {
      pivot.rotation.x = angle; root.updateMatrixWorld(true);
      const position = tyre.geometry.getAttribute('position');
      for (let index = 0; index < position.count; index++) {
        expect(new Vector3().fromBufferAttribute(position, index).applyMatrix4(tyre.matrixWorld).y).toBeGreaterThan(placement.floorY);
      }
    }
  });
});

describe('Iranian aircraft and vehicle overview framing', () => {
  for (const id of addedIds) {
    it.each(['quarter', 'side', 'front', 'top'])(`fits ${id} in %s on landscape and portrait screens`, (name) => {
      const asset = ASSETS[id];
      for (const aspect of [16 / 9, 393 / 852]) {
        const camera = new PerspectiveCamera(42, aspect, 0.001, 1000);
        camera.position.copy(fitViewPosition(name, aspect, asset)); camera.lookAt(...asset.views[name].target); camera.updateMatrixWorld(true);
        for (const x of [-1, 1]) for (const y of [-1, 1]) for (const z of [-1, 1]) {
          const point = new Vector3(...[x, y, z].map((sign, axis) => asset.centre[axis] + sign * asset.dimensions[axis] / 2)).project(camera);
          expect(Math.abs(point.x)).toBeLessThan(0.9); expect(Math.abs(point.y)).toBeLessThan(0.9);
        }
      }
    });
  }
});
