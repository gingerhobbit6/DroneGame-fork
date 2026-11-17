// Building outlines: the true shape of each building a real map draws, where a box would not do. A pack's outlines section holds them,
// written by tools/mapbuild/mapbuild/outlines.py, which describes the layout. A building's first ring is its outer wall and the rest
// are its courtyards. Corners are tenths of a metre east and south of the building's own x and z.

const HEAD = 12;
const MAX_CORNERS = 1024; // a building: London's largest has 323, and working out a roof can cost the square of its corners
const damaged = () => new Error('This pack has unreadable building outlines.');

// Checks a pack's outlines section, which is untrusted, against the buildings its features list (`rows`, already checked themselves).
// Returns { ringStart, cornerStart, xy }: building n has rings ringStart[n] to ringStart[n + 1], and ring r has corners cornerStart[r] to cornerStart[r + 1].
export function readOutlines(bytes, rows) {
  if (bytes.length < HEAD || bytes.byteOffset % 4) throw damaged();
  const [count, rings, corners] = new Uint32Array(bytes.buffer, bytes.byteOffset, 3);
  const ringsAt = HEAD + count + (count % 2);
  if (count !== rows.length || bytes.length !== ringsAt + 2 * rings + 4 * corners) throw damaged(); // sizes before anything is read by them
  const perBuilding = bytes.subarray(HEAD, HEAD + count);
  const perRing = new Uint16Array(bytes.buffer, bytes.byteOffset + ringsAt, rings);
  const xy = new Int16Array(bytes.buffer, bytes.byteOffset + ringsAt + 2 * rings, 2 * corners);
  const ringStart = new Uint32Array(count + 1), cornerStart = new Uint32Array(rings + 1);
  let ring = 0, corner = 0; // plain numbers, checked as they grow: a sum kept in the 32-bit arrays could wrap round to a total that looks right
  for (let n = 0; n < count; n++) {
    const first = corner;
    ringStart[n] = ring;
    for (const end = ring + perBuilding[n]; ring < end; ring++) {
      if (ring >= rings || perRing[ring] < 3 || corner + perRing[ring] > corners) throw damaged();
      cornerStart[ring] = corner;
      corner += perRing[ring];
    }
    if (corner - first > MAX_CORNERS) throw damaged();
    // no corner outside the building's box, give or take a metre of rounding: a box is at most MAX_SIDE across (world-pack.js), and placing
    // looks for a building only as far out as its box reaches
    const reach = Math.hypot(rows[n][2], rows[n][3]) * 5 + 10; // tenths of a metre
    for (let i = 2 * first; i < 2 * corner; i += 2) if (!(Math.hypot(xy[i], xy[i + 1]) <= reach)) throw damaged();
  }
  if (ring !== rings || corner !== corners) throw damaged();
  ringStart[count] = ring;
  cornerStart[rings] = corner;
  return { ringStart, cornerStart, xy };
}

// Whether a point in metres is inside a building's outline, or within `gap` metres of one of its walls. A point in a courtyard is outside.
export function onOutline(o, b, x, z, gap = 0) {
  const px = (x - b.x) * 10, pz = (z - b.z) * 10, near = gap * gap * 100;
  let inside = false;
  for (let r = o.ringStart[b.o]; r < o.ringStart[b.o + 1]; r++) {
    const from = o.cornerStart[r], to = o.cornerStart[r + 1];
    for (let i = from, j = to - 1; i < to; j = i++) {
      const ax = o.xy[2 * i], az = o.xy[2 * i + 1], ex = o.xy[2 * j] - ax, ez = o.xy[2 * j + 1] - az;
      if ((az > pz) !== (az + ez > pz) && px < ax + (ex * (pz - az)) / ez) inside = !inside; // crossings of a line east from the point: odd is inside
      if (gap) {
        const t = Math.min(1, Math.max(0, ((px - ax) * ex + (pz - az) * ez) / (ex * ex + ez * ez || 1)));
        if ((px - ax - t * ex) ** 2 + (pz - az - t * ez) ** 2 <= near) return true;
      }
    }
  }
  return inside;
}
