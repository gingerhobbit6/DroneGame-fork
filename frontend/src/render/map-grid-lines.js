// The grid lines and their labels on the map canvas: the national grid the map is drawn on (British, Estonian or a UTM zone), or MGRS.
// f is the canvas frame map-texture.js makes: { g, west, top, span, size, px (metres to pixels), ts (how much to scale the text) }.

import { gridFor, toLatLon } from '../sim/grids.js';
import { band, fromUtm, squareLetters, toUtm, utmZone } from '../sim/mgrs.js';

function gridLabel(g, text, x, y) {
  g.lineWidth = 4; g.strokeStyle = 'rgba(255,255,255,0.85)'; g.fillStyle = '#0b3ea8';
  g.strokeText(text, x, y); g.fillText(text, x, y);
}
const kmDigits = (v) => String(Math.floor(v / 1000) % 100).padStart(2, '0');

export function paintGrid({ g, west, top, span, size, px, ts = 1 }) {
  const label = (text, x, y) => gridLabel(g, text, x, y);
  g.font = `600 ${16 * ts}px system-ui`; g.textBaseline = 'bottom'; g.lineJoin = 'round';
  for (let e = Math.ceil(west / 1000) * 1000; e <= west + span; e += 1000) {
    g.strokeStyle = 'rgba(30,110,255,0.45)'; g.lineWidth = e % 10000 ? 1.5 : 3;
    g.beginPath(); g.moveTo(px(e - west), 0); g.lineTo(px(e - west), size); g.stroke();
    const n = Math.ceil((top - span) / 1000) * 1000 + 1000;
    for (let v = n; v < top; v += 5000) label(kmDigits(e), px(e - west) + 6, px(top - v));
  }
  for (let n = Math.ceil((top - span) / 1000) * 1000; n <= top; n += 1000) {
    g.strokeStyle = 'rgba(30,110,255,0.45)'; g.lineWidth = n % 10000 ? 1.5 : 3;
    g.beginPath(); g.moveTo(0, px(top - n)); g.lineTo(size, px(top - n)); g.stroke();
    for (let v = Math.ceil(west / 1000) * 1000 + 1000; v < west + span; v += 5000) label(kmDigits(n), px(v - west) + 6, px(top - n) - 2);
  }
  g.textBaseline = 'alphabetic';
}

// MGRS, in the UTM zone of the map's middle, carried across the whole map. Its lines sit at an angle to the national grid the map is
// drawn on, so each goes through points worked out every few km. Each 100 km square is named once, in the middle of what shows of it.
// shortcut: one zone for the whole map, as no pack yet straddles a zone edge; split the lines at the edge if one ever does.
export function paintMgrs(f, data) {
  const { g, west, top, span, px } = f;
  const STEP = 5000, toGrid = gridFor(data.geo.n0, data.geo.e0), zone = utmZone(toLatLon(data.geo.e0, data.geo.n0).lon);
  const at = (e, n) => { const { lat, lon } = fromUtm(zone, e, n), p = toGrid(lat, lon); return [px(p.e - west), px(top - p.n)]; };
  const corners = [[west, top], [west + span, top], [west, top - span], [west + span, top - span]].map(([e, n]) => { const c = toLatLon(e, n); return toUtm(c.lat, c.lon, zone); });
  const e0 = Math.floor(Math.min(...corners.map((c) => c.e)) / 1000) * 1000, e1 = Math.max(...corners.map((c) => c.e));
  const n0 = Math.floor(Math.min(...corners.map((c) => c.n)) / 1000) * 1000, n1 = Math.max(...corners.map((c) => c.n));
  if (![e0, e1, n0, n1].every((v) => Number.isFinite(v) && Math.abs(v) < 10000000) ||
      e1 < e0 || n1 < n0 || e1 - e0 > 150000 || n1 - n0 > 150000) {
    throw new Error('This map has invalid MGRS bounds.');
  }
  const along = (from, to) => { const list = []; for (let v = from; v < to; v += STEP) list.push(v); return [...list, to]; };
  const line = (points) => { g.beginPath(); points.forEach(([x, y], i) => (i ? g.lineTo(x, y) : g.moveTo(x, y))); g.stroke(); };
  g.strokeStyle = 'rgba(30,110,255,0.45)'; // faint enough to read the map through, as on a printed one
  for (let e = e0; e <= e1; e += 1000) { g.lineWidth = e % 10000 ? 1.5 : 3; line(along(n0, n1).map((n) => at(e, n))); }
  for (let n = n0; n <= n1; n += 1000) { g.lineWidth = n % 10000 ? 1.5 : 3; line(along(e0, e1).map((e) => at(e, n))); }
  g.font = `600 ${16 * (f.ts ?? 1)}px system-ui`; g.textBaseline = 'bottom'; g.lineJoin = 'round';
  for (let e = e0; e <= e1; e += 1000) for (let v = Math.ceil(n0 / 5000) * 5000; v < n1; v += 5000) { const [x, y] = at(e, v); gridLabel(g, kmDigits(e), x + 6, y); }
  for (let n = n0; n <= n1; n += 1000) for (let v = Math.ceil(e0 / 5000) * 5000 + 2000; v < e1; v += 5000) { const [x, y] = at(v, n); gridLabel(g, kmDigits(n), x + 6, y - 2); }
  g.font = `700 ${28 * (f.ts ?? 1)}px system-ui`; g.textAlign = 'center'; g.textBaseline = 'middle';
  for (let sx = Math.floor(e0 / 100000) * 100000; sx < e1; sx += 100000) {
    for (let sy = Math.floor(n0 / 100000) * 100000; sy < n1; sy += 100000) {
      const e = (Math.max(sx, e0) + Math.min(sx + 100000, e1)) / 2, n = (Math.max(sy, n0) + Math.min(sy + 100000, n1)) / 2, [x, y] = at(e, n);
      gridLabel(g, `${zone}${band(fromUtm(zone, e, n).lat)} ${squareLetters(zone, e, n)}`, x, y);
    }
  }
  g.textAlign = 'start'; g.textBaseline = 'alphabetic';
}
