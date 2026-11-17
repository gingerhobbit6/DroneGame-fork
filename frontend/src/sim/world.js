// The world the rules play on: grids of ground height, trees, buildings and cover, and the questions asked of them. It does not
// care where the grids came from. Coordinates are metres in scene axes: x is east, z is south (north is -z), y is height.
//
// grids: { N (points per side), cell (m), R (m from the centre to an edge), ground Float32Array, canopy, bldg and cover Uint8Arrays }

import { TERRAIN, COMMS } from './config/index.js';
import { onOutline } from './outlines.js';

export const clamp = (x, a, b) => Math.min(Math.max(x, a), b);
const WALL_GAP = 1; // metres a system must stand clear of a wall

// Mark a building on the grids, clearing any trees under it.
export function rasterBox({ N, cell, R, canopy, bldg, cover }, b) {
  const i0 = Math.floor((b.x - b.w / 2 + R) / cell), i1 = Math.ceil((b.x + b.w / 2 + R) / cell);
  const j0 = Math.floor((b.z - b.d / 2 + R) / cell), j1 = Math.ceil((b.z + b.d / 2 + R) / cell);
  for (let j = clamp(j0, 0, N - 1); j <= clamp(j1, 0, N - 1); j++) {
    for (let i = clamp(i0, 0, N - 1); i <= clamp(i1, 0, N - 1); i++) {
      const k = j * N + i;
      bldg[k] = Math.max(bldg[k], Math.min(255, Math.round(b.h)));
      canopy[k] = 0; cover[k] = 2;
    }
  }
}

// Cell towers: a few masts on high ground, spread out around the site, picked from random candidates above minGround.
export function pickMasts({ N, cell, R, ground }, rng, minGround) {
  const towers = [];
  const candidates = Array.from({ length: 60 }, () => {
    const a = rng() * Math.PI * 2, d = 3500 + rng() * 3500;
    const x = Math.cos(a) * d, z = Math.sin(a) * d;
    return { x, z, h: ground[clamp(Math.round((z + R) / cell), 0, N - 1) * N + clamp(Math.round((x + R) / cell), 0, N - 1)] };
  }).filter((c) => c.h > minGround).sort((a, b) => b.h - a.h);
  for (const c of candidates) {
    if (towers.length >= COMMS.towers) break;
    if (towers.every((t) => Math.hypot(t.x - c.x, t.z - c.z) > 3000)) towers.push({ x: c.x, z: c.z, ground: c.h });
  }
  return towers;
}

// Can a camera, laser, gun or eye see along a line of sight los() traced? Through a little canopy, but not much.
export const clearSight = (r) => r.clear && r.canopy <= TERRAIN.opticalCanopyTol;

// A roof lifts a sensor or jammer over the buildings round it: in a city one at street level sees almost nothing (in the London
// run of 11 November 2026, 12% of the time a drone was in range, against 58% from the nearest roof). Small and medium ones can be
// carried up; launchers, guns, lasers, anything large and anything on a vehicle stay on the ground. A game rule.
export const canRoof = (def) => (def.role === 'sensor' || def.kind === 'jammer') && def.size !== 'L' && !def.vehicle && def.id !== 'perimeter';
// How far above the ground, in metres, this system stands at a point of this world: the roof's height where it may stand on one.
export const roofOn = (world, def, xm, zm) => (canRoof(def) ? world.roofAt(xm, zm) : 0);

export function makeWorld({ seed, N, cell, R, ground, canopy, bldg, cover, buildings, lines, towers, station, geo = null, outlines = null, landmarks = [] }) {
  const at = (i, j) => j * N + i;

  function groundAt(x, z) { // bilinear
    const fx = clamp((x + R) / cell, 0, N - 1.001), fz = clamp((z + R) / cell, 0, N - 1.001);
    const i = Math.floor(fx), j = Math.floor(fz), tx = fx - i, tz = fz - j;
    const a = ground[at(i, j)], b = ground[at(i + 1, j)], c = ground[at(i, j + 1)], d = ground[at(i + 1, j + 1)];
    return (a + (b - a) * tx) * (1 - tz) + (c + (d - c) * tx) * tz;
  }
  const cellOf = (x, z) => at(clamp(Math.round((x + R) / cell), 0, N - 1), clamp(Math.round((z + R) / cell), 0, N - 1));

  // Line of sight between two points (metres). Returns { clear, blocker, canopy } where canopy is the metres of the
  // path inside tree canopy. Trees close to the start (a sensor or weapon) are assumed cleared.
  function los(ax, ay, az, bx, by, bz, endClear = TERRAIN.endClear) {
    const dx = bx - ax, dy = by - ay, dz = bz - az;
    const lenH = Math.hypot(dx, dz);
    const n = Math.max(2, Math.ceil(lenH / cell));
    const step = lenH / n;
    let canopyLen = 0;
    for (let s = 1; s < n; s++) {
      const t = s / n;
      const x = ax + dx * t, z = az + dz * t, y = ay + dy * t;
      const g = groundAt(x, z), k = cellOf(x, z);
      if (y < g + bldg[k]) return { clear: false, blocker: bldg[k] ? 'building' : 'terrain', canopy: canopyLen };
      const c = canopy[k];
      if (c && y < g + c && t * lenH > endClear) canopyLen += step;
    }
    return { clear: true, blocker: null, canopy: canopyLen };
  }

  // Whether a point is on a building, or within a metre of its wall. A real map draws its buildings, so a gap between houses counts
  // as free even though its 20 m grid cell is marked. A pack with outlines draws every building to its true shape, so there a drawn
  // building is solid wherever it stands. An older pack's boxes are not, so a cell the grid left unmarked stays free under them, as
  // it was when laydowns were made on it. Other worlds only have the grid.
  const drawn = geo && buildings.length;
  const onBuilding = (x, z) => (drawn && outlines ? !!buildingAt(x, z) : !!bldg[cellOf(x, z)] && (!drawn || !!buildingAt(x, z)));
  // How high the roof is above the ground at a point, in metres, or 0 where there is none: off a building, or beside one but not
  // under its roof. A real map's building is drawn with a level roof, its height above the ground at its middle, so on a slope the
  // roof is further above the ground at its downhill end: measured so, whatever stands on it stands on the roof that is drawn.
  function roofAt(x, z) {
    if (!onBuilding(x, z)) return 0;
    const b = buildingAt(x, z, 0);
    if (!drawn) return b ? b.h : bldg[cellOf(x, z)];
    return b ? Math.max(1, groundAt(b.x, b.z) + b.h - (b.roof || 0) - groundAt(x, z)) : 0; // a pointed roof's eaves: nothing stands on its slope
  }
  // Buildings filed by 100 m square on first use: a real map can hold half a million, too many to scan for every point asked about.
  // Each is filed under every square its footprint can reach, in list order, so the first match is the one a full scan finds.
  let filed = null;
  const square = (x, z) => (Math.floor(x / 100) + 1000) * 2000 + Math.floor(z / 100) + 1000;
  function fileBuildings() {
    filed = new Map();
    for (const b of buildings) {
      const r = Math.hypot(b.w, b.d) / 2 + WALL_GAP; // an outline never reaches past its box: readOutlines refuses one that does
      for (let x = Math.floor((b.x - r) / 100); x <= Math.floor((b.x + r) / 100); x++) {
        for (let z = Math.floor((b.z - r) / 100); z <= Math.floor((b.z + r) / 100); z++) {
          const k = square(x * 100, z * 100);
          if (!filed.has(k)) filed.set(k, []);
          filed.get(k).push(b);
        }
      }
    }
  }
  // The building at a point, or within `gap` metres of its wall: with no gap, the building whose roof is over the point.
  function buildingAt(x, z, gap = WALL_GAP) {
    if (!filed) fileBuildings();
    return (filed.get(square(x, z)) ?? []).find((b) => {
      if (b.o !== undefined) return onOutline(outlines, b, x, z, gap); // its true shape, so its courtyards and the street beside it are free
      const dx = x - b.x, dz = z - b.z, c = Math.cos(b.angle || 0), s = Math.sin(b.angle || 0);
      return Math.abs(dx * c - dz * s) <= b.w / 2 + gap && Math.abs(dx * s + dz * c) <= b.d / 2 + gap;
    }) || null;
  }

  return {
    seed, N, cell, R, ground, canopy, bldg, cover, buildings, lines, towers, station, geo, // geo: where a real world is on the grid, or null
    outlines, // the true shape of each building that has an `o`, as outlines.js reads them, or null
    landmarks, // { text, x, z }: the names of notable buildings, from a real map's OpenStreetMap buildings
    groundAt, cellOf, los, onBuilding, buildingAt, roofAt,
    indoors: (b, x, z) => b.o === undefined || onOutline(outlines, b, x, z), // whether a point in a building's box is under its roof
    coverAt: (x, z) => cover[cellOf(x, z)],
    canopyAt: (x, z) => canopy[cellOf(x, z)],
    bldgAt: (x, z) => bldg[cellOf(x, z)],
    slope: (x, z) => {
      const e = cell;
      return Math.hypot(groundAt(x + e, z) - groundAt(x - e, z), groundAt(x, z + e) - groundAt(x, z - e)) / (2 * e);
    },
  };
}
