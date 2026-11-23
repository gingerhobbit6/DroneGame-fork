// @vitest-environment jsdom
import * as THREE from 'three';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { createSimulation } from '../src/sim/simulation.js';
import { createPeopleViews } from '../src/render/people-view.js';
import { SOLDIER_PARTS } from '../src/render/soldier-template.js';
import { selectSoldierSlots } from '../src/render/soldier-selection.js';
import { view } from '../src/render/view.js';
import { u } from '../src/sim/units.js';
import { groundU } from '../src/render/terrain-view.js';

const labels = { make: () => document.createElement('div'), place() {} };
const template = () => ({ parts: SOLDIER_PARTS.map(part => ({ ...part, geometry: new THREE.BoxGeometry(.1, .1, .1) })),
  material: new THREE.MeshBasicMaterial(), triangles: 84, dispose: vi.fn() });
const settle = async () => { for (let i = 0; i < 6; i++) await Promise.resolve(); };
let sim, scene, people, camera, time;
beforeEach(() => {
  sim = createSimulation(); sim.commands.reset('clear'); sim.state.started = true;
  scene = new THREE.Scene(); camera = new THREE.PerspectiveCamera();
  camera.position.set(20, groundU(20, 20) + u(2), 20 + u(4));
  time = 1000; vi.spyOn(performance, 'now').mockImplementation(() => time);
  view.zoom = u(20); view.soldierDetail = true; view.soldierManpacks = false; view.replayCasualties = null;
});
afterEach(() => { people?.dispose(); people = null; vi.restoreAllMocks(); view.replayCasualties = null; });
function sync(n = 1) { for (let i = 0; i < n; i++) { time += 50; people.sync(); } }
function visibleInstances(name) {
  const mesh = scene.getObjectByName(name), matrix = new THREE.Matrix4(); let visible = 0;
  for (let i = 0; i < mesh.count; i++) { mesh.getMatrixAt(i, matrix); if (matrix.determinant() !== 0) visible++; }
  return visible;
}
function matrix(name, at = 0) { const result = new THREE.Matrix4(); scene.getObjectByName(name).getMatrixAt(at, result); return result; }

describe('bounded soldier selection', () => {
  it('keeps nearest slots with stable ties and rejects out-of-range people', () => {
    const placed = new Float32Array(5 * 6);
    [9, 1, 1, 4, 50].forEach((x, i) => { placed[i * 6] = x; });
    expect(selectSoldierSlots(placed, 5, { x: 0, y: 0, z: 0 }, 10, 3)).toEqual([1, 2, 3]);
    expect(selectSoldierSlots(placed, 5, null, 10)).toEqual([]);
    expect(selectSoldierSlots(placed, 5, { x: NaN, y: 0, z: 0 }, 10)).toEqual([]);
  });
});

describe('production people renderer with detailed soldiers', () => {
  it('retains fallback until ready, replaces each soldier once and restores it on distance/toggle changes', async () => {
    sim.commands.placePeople(20, 20, 20, 'open', 'military');
    sim.commands.placePeople(21, 20, 10, 'open', 'civilian');
    let resolve; const value = template(), load = vi.fn(() => new Promise(done => { resolve = done; }));
    people = createPeopleViews(scene, sim, labels, { camera, loadSoldier: load });
    sync(); await settle();
    expect(visibleInstances('military torso')).toBe(20);
    expect(people.getDetailStats().status).toBe('loading');
    resolve(value); await settle(); sync();
    expect(people.getDetailStats()).toMatchObject({ status: 'ready', count: 20, batches: 6 });
    expect(visibleInstances('military torso')).toBe(0);
    expect(visibleInstances('military legs')).toBe(0);
    expect(visibleInstances('civilian torso')).toBe(10);
    expect(visibleInstances('detailed soldier_torso')).toBe(20);
    view.soldierManpacks = true; sync();
    expect(visibleInstances('detailed soldier_manpack')).toBe(20);
    view.soldierDetail = false; sync();
    expect(visibleInstances('military torso')).toBe(20);
    expect(people.getDetailStats().count).toBe(0);
    view.soldierDetail = true; camera.position.x = u(1000); sync();
    expect(people.getDetailStats().count).toBe(0);
    camera.position.x = 20; sync();
    expect(people.getDetailStats().count).toBe(20);
    expect(load).toHaveBeenCalledTimes(1);
    sim.commands.removePeople(sim.people[0].id); sync();
    expect(people.getDetailStats().count).toBe(0);
  });

  it('caps detail at 128 while preserving the rest of a 500-person group', async () => {
    sim.commands.placePeople(20, 20, 500, 'open', 'military');
    people = createPeopleViews(scene, sim, labels, { camera, loadSoldier: async () => template() });
    sync(); await settle(); sync();
    expect(people.getDetailStats().count).toBe(128);
    expect(visibleInstances('military torso') + visibleInstances('detailed soldier_torso')).toBe(500);
  });

  it('matches fallback casualty and replay matrices and leaves simulation state untouched', async () => {
    sim.commands.placePeople(20, 20, 1, 'open', 'military');
    sim.people[0].hits.push(0); sim.people[0].down[0] = 2;
    const before = JSON.stringify(sim.people);
    people = createPeopleViews(scene, sim, labels, { camera, loadSoldier: async () => template() });
    sync(); const fallback = matrix('military torso');
    await settle(); sync();
    expect(matrix('detailed soldier_torso').elements).toEqual(fallback.elements);
    const tint = new THREE.Color(); scene.getObjectByName('detailed soldier_torso').getColorAt(0, tint);
    expect(tint.getHex()).toBe(0x3a2424);
    view.replayCasualties = [0]; sync();
    expect(matrix('detailed soldier_torso').elements).not.toEqual(fallback.elements);
    view.replayCasualties = null; sync();
    expect(matrix('detailed soldier_torso').elements).toEqual(fallback.elements);
    expect(JSON.stringify(sim.people)).toBe(before);
  });

  it('uses existing cover poses for both detailed and fallback parts', async () => {
    sim.commands.placePeople(20, 20, 1, 'open', 'military');
    people = createPeopleViews(scene, sim, labels, { camera, loadSoldier: async () => template() });
    sync(); await settle(); sync();
    const standing = matrix('detailed soldier_torso');
    const drone = sim.spawnDrone('fw', 0, { jitter: 0, altFrac: .5 }); drone.pos.set(20, groundU(20, 20) + u(20), 20);
    sync(30);
    const covered = matrix('detailed soldier_torso');
    expect(Math.abs(covered.elements[5])).toBeLessThan(Math.abs(standing.elements[5]) * .5);
    view.soldierDetail = false; sync();
    const original = matrix('military torso');
    expect(original.elements.every(Number.isFinite)).toBe(true);
    expect(Math.abs(original.elements[5])).toBeLessThan(Math.abs(standing.elements[5]) * .5);
  });

  it('walks with the production patrol and keeps the two leg poses separate', async () => {
    expect(sim.commands.setPatrol([[10,10],[30,10],[30,30],[10,30]])).toBeNull();
    sim.commands.enterSandbox();
    const g = sim.getPatrol().group, initial = [g.x,g.z];
    camera.position.set(g.x,groundU(g.x,g.z)+u(2),g.z+u(4));
    people = createPeopleViews(scene,sim,labels,{camera,loadSoldier:async () => template()});
    sync(); await settle();
    for (let i=0;i<40;i++) {sim.run(1);sync();}
    expect([g.x,g.z]).not.toEqual(initial);
    const left = matrix('detailed soldier_leg_l'), right=matrix('detailed soldier_leg_r');
    expect(left.elements.every(Number.isFinite)).toBe(true);
    expect(left.elements).not.toEqual(right.elements);
    expect(people.getDetailStats().count).toBeGreaterThan(0);
  });

  it('keeps figures when loading fails and disposes a late successful load', async () => {
    sim.commands.placePeople(20, 20, 2, 'open', 'military');
    people = createPeopleViews(scene, sim, labels, { camera, loadSoldier: async () => { throw new Error('Offline'); } });
    sync(); await settle(); sync();
    expect(people.getDetailStats().status).toBe('failed');
    expect(visibleInstances('military torso')).toBe(2);
    people.dispose();
    let resolve; const value = template();
    people = createPeopleViews(scene, sim, labels, { camera, loadSoldier: () => new Promise(done => { resolve = done; }) });
    sync(); await settle(); people.dispose(); resolve(value); await settle();
    expect(value.dispose).toHaveBeenCalledTimes(1);
    expect(scene.getObjectByName('detailed soldier_torso')).toBeUndefined();
  });
});
