// Buildings a real map gives a true outline: walls from the ground under each corner up to a flat roof, with the courtyards left open.
// A building part may start above the ground (`base`, a tower's spire or a walkway) and rise to a point (`roof` metres of it).
// One mesh for each 3 km square, so the view skips the squares that are out of sight.

import * as THREE from 'three';

const TILE = 3000, SUNK = 1; // metres: walls start a little below the ground, so a slope shows no gap under them

// u: metres to scene units. palette: a building takes the colour its place in data.buildings gives it, as the boxes do.
export function outlineMeshes(data, u, palette) {
  const o = data.outlines, tiles = new Map();
  data.buildings.forEach((b, n) => {
    if (b.o === undefined) return;
    const key = `${Math.floor(b.x / TILE)},${Math.floor(b.z / TILE)}`;
    if (!tiles.has(key)) tiles.set(key, []);
    tiles.get(key).push(n);
  });
  // flat shading works the light out from each face, so corners are shared and need no normals; both sides, as rings wind either way
  const material = new THREE.MeshLambertMaterial({ vertexColors: true, flatShading: true, side: THREE.DoubleSide });
  const colour = new THREE.Color(), meshes = [];
  for (const list of tiles.values()) {
    const cornersOf = (b) => o.cornerStart[o.ringStart[b.o + 1]] - o.cornerStart[o.ringStart[b.o]];
    const total = list.reduce((sum, n) => sum + cornersOf(data.buildings[n]), 0);
    const points = list.reduce((sum, n) => sum + (data.buildings[n].roof > 0), 0); // a pointed roof's tip is one more vertex
    const position = new Float32Array((2 * total + points) * 3), tint = new Uint8Array((2 * total + points) * 3), index = [];
    let corner = 0, tip = 2 * total; // each corner has two vertices: 2 * corner at the eaves, and the next one at the foot
    for (const n of list) {
      const b = data.buildings[n], here = data.groundAt(b.x, b.z), first = corner, rings = [];
      const eaves = u(here + b.h - (b.roof || 0)), foot = b.base > 0 ? u(here + b.base) : null;
      colour.setHex(palette[n % palette.length]);
      const rgb = [Math.round(colour.r * 255), Math.round(colour.g * 255), Math.round(colour.b * 255)];
      for (let r = o.ringStart[b.o]; r < o.ringStart[b.o + 1]; r++) {
        const ring = [], from = o.cornerStart[r], count = o.cornerStart[r + 1] - from, start = corner;
        for (let i = 0; i < count; i++, corner++) {
          const x = b.x + o.xy[2 * (from + i)] / 10, z = b.z + o.xy[2 * (from + i) + 1] / 10;
          position.set([u(x), eaves, u(z), u(x), foot ?? Math.min(eaves, u(data.groundAt(x, z) - SUNK)), u(z)], corner * 6);
          tint.set(rgb, corner * 6); tint.set(rgb, corner * 6 + 3);
          ring.push(new THREE.Vector2(x, z));
          const next = start + ((i + 1) % count);
          index.push(2 * corner, 2 * corner + 1, 2 * next, 2 * corner + 1, 2 * next + 1, 2 * next); // the wall to the next corner
        }
        rings.push(ring);
      }
      // the roof: the outer wall's ring with the courtyards cut out. Its corners are numbered in the order the rings came
      const faces = THREE.ShapeUtils.triangulateShape(rings[0], rings.slice(1));
      if (b.roof > 0) { // up from each eave of the outer wall to a tip over the middle of its corners
        const outer = rings[0], mid = outer.reduce((m, p) => m.add(p), new THREE.Vector2()).divideScalar(outer.length);
        position.set([u(mid.x), u(here + b.h), u(mid.y)], tip * 3); tint.set(rgb, tip * 3);
        outer.forEach((_, i) => index.push(2 * (first + i), 2 * (first + ((i + 1) % outer.length)), tip));
        tip++;
      } else for (const face of faces) index.push(...face.map((k) => 2 * (first + k)));
      if (foot !== null) for (const face of faces) index.push(...face.map((k) => 2 * (first + k) + 1)); // its underside, seen from below
    }
    const geometry = new THREE.BufferGeometry();
    geometry.setAttribute('position', new THREE.BufferAttribute(position, 3));
    geometry.setAttribute('color', new THREE.BufferAttribute(tint, 3, true));
    geometry.setIndex(index);
    meshes.push(new THREE.Mesh(geometry, material));
  }
  return meshes;
}
