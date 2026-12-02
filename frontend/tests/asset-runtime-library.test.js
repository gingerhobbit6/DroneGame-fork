import { Box3, BoxGeometry, Group, Mesh, MeshStandardMaterial, Texture, Vector3 } from 'three';
import { describe, expect, it, vi } from 'vitest';
import { createAssetLibrary } from '../src/render/asset-library.js';
import { prepareAssetTemplate } from '../src/render/asset-instance.js';

const spec = category => ({ url: '/game-assets/example.glb', triangles: 12, meshes: 1,
  min: [2, 0, 2], max: [4, 4, 8], category, motions: [{ name: 'rotor', axis: 'y', speed: 20 }],
  articulation: { head: 'rotor', spin: null, yawOffset: Math.PI } });
const registry = { a: spec('vehicle'), b: spec('aircraft'), c: spec('projectile') };
function template(entry = registry.a) {
  const scene = new Group(), pivot = new Group(); pivot.name = 'rotor';
  const mesh = new Mesh(new BoxGeometry(2, 4, 6), new MeshStandardMaterial());
  mesh.position.set(3, 2, 5); pivot.add(mesh); scene.add(pivot);
  return prepareAssetTemplate(scene, entry);
}
const meshOf = root => root.getObjectByProperty('isMesh', true);
const tick = () => new Promise(resolve => setTimeout(resolve, 0));

describe('scene-owned asset resources', () => {
  it('loads only requested known IDs and deduplicates pending downloads', async () => {
    const load = vi.fn(async (_id, entry) => template(entry));
    const library = createAssetLibrary({ load, registry });
    expect(library.instantiate('a')).toBeNull(); expect(load).not.toHaveBeenCalled();
    await expect(library.request('constructor')).rejects.toThrow('Unknown');
    const first = library.request('a'); expect(library.request('a')).toBe(first);
    await first; expect(load).toHaveBeenCalledTimes(1);
    expect(library.stats()).toMatchObject({ resident: 1, instances: 0 });
    await tick(); expect(library.stats().loading).toBe(0); library.dispose();
  });

  it('shares geometry while keeping moving pivots, grey materials and placement independent', async () => {
    const loaded = template(), dispose = vi.spyOn(loaded, 'dispose');
    const library = createAssetLibrary({ load: async () => loaded, registry }); await library.request('a');
    const first = library.instantiate('a'), second = library.instantiate('a', { unseen: true });
    expect(meshOf(first.root).geometry).toBe(meshOf(second.root).geometry);
    expect(meshOf(first.root).material).not.toBe(meshOf(second.root).material);
    first.parts.head.rotation.y = 1;
    expect(second.parts.head.rotation.y).toBe(0);
    expect(first.parts.yawOffset).toBe(Math.PI);
    expect(first.motions[0]).toMatchObject({ axis: 'y', speed: 20, restAngle: 0 });
    const parent = new Group(); parent.add(first.root); first.release(); first.release();
    expect(parent.children).toHaveLength(0); expect(library.stats().instances).toBe(1); expect(dispose).not.toHaveBeenCalled();
    library.dispose(); expect(dispose).toHaveBeenCalledTimes(1); expect(second.root.parent).toBeNull();
  });

  it('grounds vehicles and centres flying bodies without changing physical dimensions', async () => {
    const library = createAssetLibrary({ load: async (_id, entry) => template(entry), registry });
    await Promise.all([library.request('a'), library.request('b')]);
    const vehicle = library.instantiate('a'), aircraft = library.instantiate('b');
    expect(vehicle.root.children[0].position.toArray()).toEqual([-3, -0, -5]);
    expect(aircraft.root.children[0].position.toArray()).toEqual([-3, -2, -5]);
    const ground = new Box3().setFromObject(vehicle.root), flight = new Box3().setFromObject(aircraft.root);
    expect(ground.min.y).toBe(0); expect(flight.getCenter(new Vector3()).toArray()).toEqual([0, 0, 0]);
    expect(ground.getSize(new Vector3()).toArray()).toEqual([2, 4, 6]);
    expect(vehicle.root.scale.toArray()).toEqual([1, 1, 1]);
    expect(vehicle.spec.max.map((v, i) => v - vehicle.spec.min[i])).toEqual([2, 4, 6]);
    library.dispose();
  });

  it('caps instances and evicts idle templates without invalidating held ones', async () => {
    const made = new Map();
    const library = createAssetLibrary({ registry, maxResident: 2, maxInstances: 1, load: async (id, entry) => {
      const value = template(entry); vi.spyOn(value, 'dispose'); made.set(id, value); return value;
    } });
    await library.request('a'); const held = library.instantiate('a');
    expect(library.instantiate('a')).toBeNull();
    await library.request('b'); await tick(); await library.request('c');
    expect(made.get('b').dispose).toHaveBeenCalledOnce(); expect(made.get('a').dispose).not.toHaveBeenCalled();
    expect(library.stats().ids.sort()).toEqual(['a', 'c']);
    held.release(); expect(library.instantiate('c')).not.toBeNull(); library.dispose();
  });

  it('waits for a resident slot rather than exceeding the model or load limit', async () => {
    const complete = new Map(), load = vi.fn((id, entry) => new Promise(resolve => complete.set(id, () => resolve(template(entry)))));
    const library = createAssetLibrary({ registry, load, maxResident: 1, concurrency: 1 });
    const first = library.request('a'), second = library.request('b'); await tick();
    expect(load).toHaveBeenCalledTimes(1); complete.get('a')(); await first;
    const held = library.instantiate('a'); await tick();
    expect(load).toHaveBeenCalledTimes(1); expect(library.stats().queued).toBe(1);
    held.release(); await tick(); expect(load).toHaveBeenCalledTimes(2);
    complete.get('b')(); await second; expect(library.stats().resident).toBe(1); library.dispose();
  });

  it('keeps failed loads in fallback until an explicit retry', async () => {
    const load = vi.fn().mockRejectedValueOnce(new Error('404')).mockImplementation(async (_id, entry) => template(entry));
    const library = createAssetLibrary({ registry, load });
    await expect(library.request('a')).rejects.toThrow('404');
    await expect(library.request('a')).rejects.toThrow('404');
    expect(load).toHaveBeenCalledTimes(1); expect(library.instantiate('a')).toBeNull();
    await library.retry('a'); expect(library.instantiate('a')).not.toBeNull(); library.dispose();
  });

  it('aborts outstanding work and disposes a late load without resurrecting the scene', async () => {
    let finish, signal;
    const late = template(); vi.spyOn(late, 'dispose');
    const library = createAssetLibrary({ registry, concurrency: 1, load: (_id, _entry, options) => {
      signal = options.signal; return new Promise(resolve => { finish = resolve; });
    } });
    const active = library.request('a').catch(error => error.message), queued = library.request('b').catch(error => error.message);
    await tick(); library.dispose(); library.dispose(); expect(signal.aborted).toBe(true);
    finish(late); expect(await active).toContain('disposed'); expect(await queued).toContain('disposed');
    expect(late.dispose).toHaveBeenCalledOnce(); expect(library.instantiate('a')).toBeNull();
    await expect(library.request('a')).rejects.toThrow('disposed');
  });

  it('respects resident memory and retries a deferred model after a holder releases', async () => {
    const made = [];
    const library = createAssetLibrary({ registry, maxResidentBytes: 15, load: async (_id, entry) => {
      const value = template(entry); value.residentBytes = 10; vi.spyOn(value, 'dispose'); made.push(value); return value;
    } });
    await library.request('a'); const held = library.instantiate('a');
    expect(await library.request('b')).toBeNull(); expect(made[1].dispose).toHaveBeenCalledOnce();
    expect(library.stats().residentBytes).toBe(10); expect(library.instantiate('b')).toBeNull();
    expect(await library.request('b')).toBeNull(); expect(made).toHaveLength(2);
    held.release(); await library.request('b'); expect(library.instantiate('b')).not.toBeNull(); library.dispose();
  });

  it('uses the scene reflection without taking ownership when an asset is evicted or disposed', async () => {
    const envMap = new Texture(), disposed = vi.fn(); envMap.addEventListener('dispose', disposed);
    const library = createAssetLibrary({ registry, envMap, maxResident: 1, load: async (_id, entry) => template(entry) });
    await library.request('a'); const first = library.instantiate('a');
    expect(meshOf(first.root).material.envMap).toBe(envMap); first.release();
    await tick(); await library.request('b'); const grey = library.instantiate('b', { unseen: true });
    expect(meshOf(grey.root).material.envMap).toBe(envMap);
    expect(disposed).not.toHaveBeenCalled(); library.dispose(); expect(disposed).not.toHaveBeenCalled();
    envMap.dispose(); expect(disposed).toHaveBeenCalledOnce();
  });

  it('keeps each visual emitter attached to its own aimed head through scene transforms', async () => {
    const entry = { ...registry.a, articulation: { ...registry.a.articulation,
      emitter: { node: 'rotor', position: [3, 2, 8], kind: 'gun' } } };
    const value = template(entry), positions = meshOf(value.root).geometry.attributes.position.array.slice();
    const library = createAssetLibrary({ registry: { a: entry }, load: async () => value }); await library.request('a');
    const first = library.instantiate('a'), second = library.instantiate('a');
    expect(first.parts.emitter.parent).toBe(first.parts.head);
    expect(first.parts.emitter.getWorldPosition(new Vector3()).toArray()).toEqual([0, 2, 3]);
    first.root.position.set(10, 1, -4); first.root.scale.setScalar(.5); first.root.rotation.y = Math.PI / 2;
    let point = first.parts.emitter.getWorldPosition(new Vector3());
    expect(point.distanceTo(new Vector3(11.5, 2, -4))).toBeLessThan(1e-9);
    first.parts.head.rotation.y = Math.PI / 2;
    point = first.parts.emitter.getWorldPosition(new Vector3());
    expect(point.distanceTo(new Vector3(6, 2, -6.5))).toBeLessThan(1e-9);
    expect(second.parts.emitter.getWorldPosition(new Vector3()).toArray()).toEqual([0, 2, 3]);
    expect(meshOf(value.root).geometry.attributes.position.array).toEqual(positions);
    library.dispose();
  });

  it('normalises fixed emitters with the original GLB content, without attaching them to the head', async () => {
    const entry = { ...registry.a, articulation: { ...registry.a.articulation,
      emitter: { node: null, position: [3, 4, 8], kind: 'launch' } } };
    const library = createAssetLibrary({ registry: { a: entry }, load: async () => template(entry) }); await library.request('a');
    const handle = library.instantiate('a'); handle.parts.head.rotation.y = 1;
    expect(handle.parts.emitter.getWorldPosition(new Vector3()).toArray()).toEqual([0, 4, 3]);
    expect(handle.parts.emitter.userData.kind).toBe('launch'); library.dispose();
  });

  it.each([
    { node: 'absent', position: [0, 0, 0], kind: 'beam' },
    { node: null, position: [0, NaN, 0], kind: 'beam' },
    { node: null, position: [0, Infinity, 0], kind: 'beam' },
    { node: null, position: [0, 1000, 0], kind: 'beam' },
    { node: null, position: [0, 0], kind: 'beam' },
    { node: null, position: [0, 0, 0], kind: 'unknown' },
    { position: [0, 0, 0], kind: 'beam' },
  ])('rejects invalid emitter metadata before instantiation: %j', emitter => {
    expect(() => template({ ...registry.a, articulation: { emitter } })).toThrow('emitter');
  });
});
