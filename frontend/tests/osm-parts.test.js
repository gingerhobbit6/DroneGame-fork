// OpenStreetMap building parts on a real map: a tower's pointed roof, a part that starts above the ground, and landmark names.

import { describe, expect, it } from 'vitest';
import * as THREE from 'three';
import { decodePack } from '../src/api/pack-store.js';
import { cutWorld } from '../src/sim/world-pack.js';
import { buildWorldView } from '../src/render/terrain-view.js';
import { GAP_M, MAX_LABELS, REACH_M, nearbyLandmarks } from '../src/render/landmark-view.js';
import { CENTRE, encodeOutlines, encodePack } from './support/fixture-pack.js';

const X = -1000, Z = 1000, METRES = 20; // the fixture's ground there is level, 100 m up
const square = (side) => [[[-side / 2, -side / 2], [side / 2, -side / 2], [side / 2, side / 2], [-side / 2, side / 2]]];
const TOWER = [X, Z, 12, 12, 96, 0, 0, 6], WALKWAY = [X + 30, Z, 10, 10, 20, 0, 8, 0], UNSHAPED = [500, 500, 10, 10, 8, 0, 4, 2];
const NAMES = [['Testville', 'Populated Place', 'Large', 10, 10], ['Elizabeth Tower', 'Landmark', '', X, Z], ['Far away', 'Landmark', '', 27900, 27900]];

const packOf = async (buildings = [TOWER, WALKWAY, UNSHAPED], change = () => {}) => (await decodePack(await encodePack({
  outlines: encodeOutlines(buildings.map((_, i) => (i < 2 ? square(10) : null))), features: { buildings, names: NAMES }, change,
}))).pack;

describe('building parts', () => {
  it('reads a part off the ground or with a pointed roof, only from its outline', async () => {
    const w = cutWorld(await packOf(), CENTRE.east, CENTRE.north), [tower, walkway, unshaped] = w.buildings;
    expect(tower).toMatchObject({ o: 0, roof: 6 });
    expect(tower.base).toBeUndefined();
    expect(walkway).toMatchObject({ o: 1, base: 8 });
    expect(unshaped.o === undefined && unshaped.base === undefined && unshaped.roof === undefined).toBe(true); // drawn as a box from the ground
    expect(w.roofAt(X, Z)).toBeCloseTo(90, 5); // the eaves: nothing stands on the spire
  });

  it.each([
    ['whose base and roof come to more than its height', [X, Z, 12, 12, 10, 0, 6, 6]],
    ['with a negative base', [X, Z, 12, 12, 10, 0, -1, 0]],
    ['of seven numbers', [X, Z, 12, 12, 10, 0, 1]],
    ['with a roof that is not a number', [X, Z, 12, 12, 10, 0, 0, 'tall']],
  ])('refuses a pack with a part %s', async (_, row) => {
    await expect(packOf([row, WALKWAY, UNSHAPED])).rejects.toThrow(/unreadable features/);
  });

  it('draws a pointed roof up to a tip, and a raised part from its base with an underside', async () => {
    const w = cutWorld(await packOf(), CENTRE.east, CENTRE.north);
    const { scenery } = buildWorldView(new THREE.Scene(), w, new THREE.MeshStandardMaterial());
    const [walls] = scenery.filter((m) => m.isMesh && !m.isInstancedMesh), { position } = walls.geometry.attributes;
    expect(position.count).toBe(2 * 8 + 1); // two vertices at each of eight corners, and the tower's tip
    const ground = w.groundAt(X, Z), y = (v) => position.getY(v) * METRES;
    expect(y(16)).toBeCloseTo(ground + 96, 3);
    for (let v = 0; v < 8; v += 2) expect(y(v)).toBeCloseTo(ground + 90, 3); // the tower's eaves
    for (let v = 9; v < 16; v += 2) expect(y(v)).toBeCloseTo(ground + 8, 3); // the walkway's foot
    expect(walls.geometry.index.count).toBe(4 * 6 + 4 * 3 + 4 * 6 + 2 * 3 + 2 * 3); // walls and a tip of four faces; walls, roof and underside
  });
});

describe('landmark names', () => {
  it('labels the notable buildings in the world over their tops, and leaves them off the ground picture', async () => {
    const pack = await packOf(), w = cutWorld(pack, CENTRE.east, CENTRE.north);
    expect(w.landmarks).toEqual([{ text: 'Elizabeth Tower', x: X, z: Z }]);
    const scene = new THREE.Scene();
    buildWorldView(scene, w, new THREE.MeshStandardMaterial());
    const labels = [];
    scene.traverse((o) => { if (o.userData.landmark) labels.push(o); });
    expect(labels.map((o) => o.userData.landmark)).toEqual(['Elizabeth Tower']);
    expect(labels[0].position.y * METRES).toBeCloseTo(w.groundAt(X, Z) + 96 + 12, 3);
  });

  it('draws only names near the site, nearer first, and none on top of another', () => {
    const at = (text, x, z) => ({ text, x, z });
    const names = [at('Far', REACH_M + 1, 0), at('Ten', 40, 0), at('Eleven', 10, 30), at('Abbey', 0, 300)];
    expect(nearbyLandmarks(names).map((l) => l.text)).toEqual(['Eleven', 'Abbey']);
    const sizes = { Ten: 900, Eleven: 100, Abbey: 5000 };
    expect(nearbyLandmarks(names, (l) => sizes[l.text] ?? 0).map((l) => l.text)).toEqual(['Abbey', 'Ten']); // the bigger building wins
    expect(nearbyLandmarks([at('Near', 1000, 0), at('Close behind', 1000 + 2 * GAP_M, 0)]).map((l) => l.text)).toEqual(['Near']); // far off, the gap grows
    const many = Array.from({ length: 400 }, (_, i) => at(`n${i}`, (i % 20 - 10) * GAP_M, (Math.floor(i / 20) - 10) * GAP_M));
    expect(nearbyLandmarks(many).length).toBeLessThanOrEqual(MAX_LABELS);
  });

  it('keeps the OpenStreetMap credit with the map', async () => {
    const pack = await packOf(undefined, (h) => { h.credits.osm = 'Buildings © OpenStreetMap contributors'; });
    expect(pack.header.credits.osm).toBe('Buildings © OpenStreetMap contributors');
  });
});
