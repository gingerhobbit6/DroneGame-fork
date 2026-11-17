// Building outlines on a real map: reading the pack's section, which is untrusted, what counts as standing on a building, and what is drawn.

import { describe, expect, it } from 'vitest';
import * as THREE from 'three';
import { decodePack } from '../src/api/pack-store.js';
import { onOutline, readOutlines } from '../src/sim/outlines.js';
import { cutWorld, worldId } from '../src/sim/world-pack.js';
import { createSimulation } from '../src/sim/simulation.js';
import { terrainState } from '../src/sim/terrain.js';
import { buildWorldView } from '../src/render/terrain-view.js';
import { CENTRE, COURTYARD, encodeOutlines, encodePack } from './support/fixture-pack.js';

// the fixture's first building, 40 m by 30 m at -1000, 1000, round a courtyard; its second is outside the world
const shaped = async (shapes = [COURTYARD, null]) => (await decodePack(await encodePack({ outlines: encodeOutlines(shapes) }))).pack;
const X = -1000, Z = 1000;

describe('reading the outlines section', () => {
  const box = (w, d) => [0, 0, w, d, 8, 0], TWO = [box(40, 30), box(10, 10)];
  it('finds each building its rings and corners', () => {
    const o = readOutlines(encodeOutlines([null, COURTYARD, [[[0, 0], [5, 0], [0, 5.5]]]]), [box(10, 10), box(40, 30), box(12, 12)]);
    expect([...o.ringStart]).toEqual([0, 0, 2, 3]);
    expect([...o.cornerStart]).toEqual([0, 4, 8, 11]);
    expect([...o.xy.subarray(16)]).toEqual([0, 0, 50, 0, 0, 55]); // tenths of a metre
  });

  const good = () => encodeOutlines([COURTYARD, null]);
  const with32 = (at, value) => { const b = good(); new DataView(b.buffer).setUint32(at, value, true); return b; };
  // 65,538 rings of 65,535 corners each come to 65,534 more than 2 to the 32, so a 32-bit sum of them says 65,534, which is what the pack claims
  const wrapping = () => {
    const rows = Array.from({ length: 258 }, () => box(1000, 1000)), at = 12 + 258, b = new Uint8Array(at + 2 * 65538 + 4 * 65534), view = new DataView(b.buffer);
    [258, 65538, 65534].forEach((count, i) => view.setUint32(4 * i, count, true));
    b.fill(255, 12, 12 + 257); b[12 + 257] = 3;
    for (let r = 0; r < 65538; r++) view.setUint16(at + 2 * r, 65535, true);
    return [b, rows];
  };
  const ringOf = (corners) => Array.from({ length: corners }, (_, i) => [Math.cos(i) * 10, Math.sin(i) * 10]);
  it.each([
    ['for another number of buildings', good(), [...TWO, box(10, 10)]],
    ['cut short', good().subarray(0, 40), TWO],
    ['shorter than its own counts', good().subarray(0, 8), TWO],
    ['with more rings than it holds', with32(4, 3), TWO],
    ['with more corners than it holds', with32(8, 2 ** 31), TWO],
    ['whose buildings claim other rings than it has', (() => { const b = good(); b[12] = 1; b[13] = 0; return b; })(), TWO],
    ['with a ring of two corners', (() => { const b = good(); new DataView(b.buffer).setUint16(14, 2, true); new DataView(b.buffer).setUint16(16, 6, true); return b; })(), TWO],
    ['with a corner outside its building\'s box', (() => { const b = good(); new DataView(b.buffer).setInt16(18, 300, true); return b; })(), TWO],
    ['whose corner counts wrap round to the total it claims', ...wrapping()],
    ['with more corners in a building than any real one', encodeOutlines([[ringOf(1025)]]), [box(40, 40)]],
  ])('refuses one %s', (_, bytes, rows) => { expect(() => readOutlines(bytes, rows)).toThrow(/outlines/); });

  it('takes a building of as many corners as the limit', () => {
    expect(readOutlines(encodeOutlines([[ringOf(1024)]]), [box(40, 40)]).cornerStart[1]).toBe(1024);
  });

  it('takes a pack with none, and one where no building needs an outline', async () => {
    expect((await decodePack(await encodePack())).pack.outlines).toBeUndefined();
    const w = cutWorld(await shaped([null, null]), CENTRE.east, CENTRE.north);
    expect(w.buildings[0].o).toBeUndefined();
    expect(w.onBuilding(X, Z)).toBe(true);
  });

  it('refuses a pack whose outlines are damaged or oversized, whatever it says', async () => {
    await expect(decodePack(await encodePack({ outlines: encodeOutlines([COURTYARD]) }))).rejects.toThrow(/outlines/); // the features list two buildings
    const lying = (h) => { h.sections.find((s) => s.name === 'outlines').rawLength = 17 * 1024 * 1024; };
    await expect(decodePack(await encodePack({ outlines: encodeOutlines([COURTYARD, null]), change: lying }))).rejects.toThrow(/unreasonable size/);
  });
});

describe('standing on a building', () => {
  it('goes by its true outline: the courtyard and the street are free, the wings and a metre from a wall are not', async () => {
    const w = cutWorld(await shaped(), CENTRE.east, CENTRE.north), [b] = w.buildings;
    expect(b).toMatchObject({ x: X, z: Z, o: 0 });
    expect(w.onBuilding(X, Z)).toBe(false); // the middle of the courtyard
    expect(w.onBuilding(X + 15, Z)).toBe(true); // the east wing
    expect(w.buildingAt(X + 15, Z)).toBe(b);
    expect(w.onBuilding(X + 9.5, Z)).toBe(true); // in the courtyard, within a metre of the wall
    expect(w.onBuilding(X + 20.5, Z)).toBe(true); // outside, within a metre of the wall
    expect(w.onBuilding(X + 22, Z)).toBe(false);
    expect(w.onBuilding(X - 18, Z + 16.5)).toBe(false); // inside the turned box the building had before, but past its real wall
    expect(w.indoors(b, X, Z)).toBe(false);
    expect(w.indoors(b, X + 15, Z)).toBe(true);
  });

  it('is solid wherever it is drawn, though the 20 m grid marked nothing there, but only in a pack with outlines', async () => {
    const pack = await shaped(), old = (await decodePack(await encodePack())).pack;
    pack.grids.bldg.fill(0);
    old.grids.bldg.fill(0);
    expect(cutWorld(pack, CENTRE.east, CENTRE.north).onBuilding(X + 15, Z)).toBe(true);
    expect(cutWorld(old, CENTRE.east, CENTRE.north).onBuilding(X + 15, Z)).toBe(false); // as it was when laydowns were made on it
  });

  it('keeps the box for a pack made before outlines', async () => {
    const w = cutWorld((await decodePack(await encodePack())).pack, CENTRE.east, CENTRE.north);
    expect(w.onBuilding(X, Z)).toBe(true);
    expect(w.indoors(w.buildings[0], X, Z)).toBe(true);
  });

  it('tests a point against an outline wherever the building is', () => {
    const o = readOutlines(encodeOutlines([[[[5, -5], [15, -5], [15, 5], [5, 5]]]]), [[0, 0, 40, 40, 8, 0]]);
    expect(onOutline(o, { x: 100, z: -50, o: 0 }, 110, -50)).toBe(true);
    expect(onOutline(o, { x: 100, z: -50, o: 0 }, 100, -50)).toBe(false);
  });

  it('puts a group in a building under its roof, not in its courtyard', async () => {
    const pack = await shaped(), sim = createSimulation({ seed: '1', terrainSeed: '1' });
    sim.registerPack(pack);
    expect(sim.commands.deploy('1', worldId(pack.hash, CENTRE.east, CENTRE.north))).toBeNull();
    expect(sim.commands.placePeople(X / 20, Z / 20, 5, 'building')).toMatch(/Click on a building/); // the courtyard
    expect(sim.commands.placePeople((X + 15) / 20, Z / 20, 60, 'building')).toBeNull();
    const [g] = sim.people, data = terrainState.data;
    for (let i = 0; i < g.count; i++) expect(data.indoors(data.buildings[0], g.spots[i * 2] * 20, g.spots[i * 2 + 1] * 20)).toBe(true);
    sim.commands.reset('clear');
    sim.commands.deploy('1', '1');
  });
});

describe('drawing', () => {
  it('gives an outlined building walls and a roof with the courtyard open, and leaves the rest as boxes', async () => {
    const pack = await decodePack(await encodePack({ outlines: encodeOutlines([COURTYARD, null, null]), features: { buildings: [[X, Z, 40, 30, 9, 0.5], [27900, 27900, 10, 10, 8, 0], [500, 500, 10, 10, 8, 0]] } }));
    const w = cutWorld(pack.pack, CENTRE.east, CENTRE.north);
    const { scenery } = buildWorldView(new THREE.Scene(), w, new THREE.MeshStandardMaterial());
    const boxes = scenery.find((m) => m.isInstancedMesh && m.geometry.type === 'BoxGeometry'), walls = scenery.filter((m) => m.isMesh && !m.isInstancedMesh);
    expect(boxes.count).toBe(1);
    expect(boxes.geometry.index.count).toBe(30); // five faces: no underside
    expect(walls).toHaveLength(1);
    const { position, color } = walls[0].geometry.attributes, index = walls[0].geometry.index;
    expect(position.count).toBe(16); // eight corners, each on the roof and on the ground
    expect(color.count).toBe(16);
    expect(index.count).toBe(8 * 6 + 8 * 3); // a wall of two triangles from each corner, and a ring of eight triangles for the roof
    expect(Math.max(...index.array)).toBeLessThan(16);
    const metres = 20, roof = (w.groundAt(X, Z) + 9) / metres;
    for (let v = 0; v < 16; v += 2) {
      expect(position.getY(v)).toBeCloseTo(roof, 5);
      expect(position.getY(v + 1)).toBeLessThan(roof);
      expect(Math.abs(position.getX(v) * metres - X)).toBeLessThanOrEqual(20.001);
    }
  });
});
