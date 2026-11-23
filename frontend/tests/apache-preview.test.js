import { describe, expect, it, vi } from 'vitest';
import { BoxGeometry, Group, Mesh, MeshStandardMaterial, Texture, Vector3 } from 'three';
import { advanceRotors, disposeModel, inspectModel, wireframeController } from '../src/asset-preview/model.js';
import { fitViewPosition, framingScale, VIEWS } from '../src/asset-preview/stage.js';

function aircraft() {
  const root = new Group();
  root.add(new Mesh(new BoxGeometry(5, 3, 12), new MeshStandardMaterial()));
  const main = new Group(), tail = new Group();
  main.name = 'main_rotor'; tail.name = 'tail_rotor';
  root.add(main, tail);
  return { root, main, tail };
}

describe('Apache asset inspection', () => {
  it('reports rendered triangles, dimensions and the two named moving assemblies', () => {
    const { root, main, tail } = aircraft();
    const result = inspectModel(root);
    expect(result.triangles).toBe(12);
    expect(result.size.toArray()).toEqual([5, 3, 12]);
    expect(result.materialCount).toBe(1);
    expect(result.main).toBe(main);
    expect(result.tail).toBe(tail);
  });

  it('rejects a missing rotor instead of silently showing a broken animation', () => {
    const { root, tail } = aircraft();
    root.remove(tail);
    expect(() => inspectModel(root)).toThrow('missing a named moving assembly');
  });

  it('rejects non-finite mesh data and transforms before computing camera bounds', () => {
    const { root } = aircraft();
    const mesh = root.children[0];
    mesh.geometry.attributes.position.setX(0, NaN);
    expect(() => inspectModel(root)).toThrow('Invalid model geometry');
    mesh.geometry.attributes.position.setX(0, 1);
    root.position.x = Infinity;
    expect(() => inspectModel(root)).toThrow('Invalid model transform');
  });

  it('rejects an asset exported in the wrong scale', () => {
    const { root } = aircraft();
    root.scale.setScalar(1000);
    expect(() => inspectModel(root)).toThrow('Invalid model dimensions');
  });
});

describe('Apache display controls', () => {
  it('turns the rotors on their agreed axes without changing aircraft placement', () => {
    const model = aircraft();
    model.root.position.set(1, 2, 3);
    advanceRotors(model, 1 / 60);
    expect(model.main.rotation.y).toBeCloseTo(24 / 60);
    expect(model.tail.rotation.x).toBeCloseTo(-38 / 60);
    expect(model.main.rotation.x).toBe(0);
    expect(model.tail.rotation.y).toBe(0);
    expect(model.root.position.toArray()).toEqual([1, 2, 3]);
  });

  it('bounds a stalled frame and ignores invalid or negative time', () => {
    const model = aircraft();
    advanceRotors(model, 10);
    expect(model.main.rotation.y).toBeCloseTo(1.2);
    advanceRotors(model, NaN);
    advanceRotors(model, -1);
    expect(model.main.rotation.y).toBeCloseTo(1.2);
  });

  it('restores the original material modes after wireframe inspection', () => {
    const solid = new MeshStandardMaterial(), lines = new MeshStandardMaterial({ wireframe: true });
    const toggle = wireframeController(new Set([solid, lines]));
    toggle(true);
    expect(solid.wireframe).toBe(true);
    toggle(false);
    expect(solid.wireframe).toBe(false);
    expect(lines.wireframe).toBe(true);
  });

  it('releases shared geometry, materials and texture data only once', () => {
    const { root } = aircraft();
    const mesh = root.children[0];
    const close = vi.fn();
    const texture = new Texture({ close });
    mesh.material.map = texture;
    root.add(new Mesh(mesh.geometry, mesh.material));
    const disposeGeometry = vi.spyOn(mesh.geometry, 'dispose');
    const disposeMaterial = vi.spyOn(mesh.material, 'dispose');
    const disposeTexture = vi.spyOn(texture, 'dispose');
    disposeModel(root);
    expect(disposeGeometry).toHaveBeenCalledTimes(1);
    expect(disposeMaterial).toHaveBeenCalledTimes(1);
    expect(disposeTexture).toHaveBeenCalledTimes(1);
    expect(close).toHaveBeenCalledTimes(1);
  });
});

describe('Apache portrait framing', () => {
  it.each(['quarter', 'side', 'front'])('preserves horizontal coverage for %s on a narrow phone', (name) => {
    const aspect = 393 / 852, target = new Vector3().fromArray(VIEWS[name].target);
    const desktop = fitViewPosition(name, 1).sub(target);
    const phone = fitViewPosition(name, aspect).sub(target);
    expect(phone.length() * aspect).toBeCloseTo(desktop.length());
    expect(phone.clone().normalize().distanceTo(desktop.clone().normalize())).toBeCloseTo(0);
    expect(phone.length()).toBeLessThan(42 * framingScale(aspect));
  });

  it('keeps the composed desktop positions and intentional cockpit crop', () => {
    expect(fitViewPosition('quarter', 16 / 9).toArray()).toEqual(VIEWS.quarter.position);
    expect(fitViewPosition('detail', 393 / 852).toArray()).toEqual(VIEWS.detail.position);
  });
});
