// The names of notable buildings on a real map, a little above each one, so Parliament or the Ministry of Defence can be found.
// Letters are a fixed size in metres, so a name is easy to read near its building and fades to a speck from across the city.

import * as THREE from 'three';

export const MAX_LABELS = 150; // each name is its own small picture
// Past REACH_M names pile into an unreadable heap. Closer than GAP_M to a nearer name, or GAP_SHARE of its own distance from the
// site (far names look smaller and closer together), a name would overlap it.
export const REACH_M = 1500, GAP_M = 60, GAP_SHARE = 0.15;
const LETTER_M = 14, ABOVE_M = 12, PX = 48;

// The names to draw, biggest building first (a palace before a statue or a pub), then nearest the site: none past REACH_M or too
// close to one already chosen, at most MAX_LABELS. sizeOf(landmark) gives its building's footprint.
export function nearbyLandmarks(landmarks = [], sizeOf = () => 0) {
  const chosen = [], size = new Map(landmarks.map((l) => [l, sizeOf(l)]));
  const near = landmarks.filter((l) => Math.hypot(l.x, l.z) <= REACH_M)
    .sort((a, b) => size.get(b) - size.get(a) || Math.hypot(a.x, a.z) - Math.hypot(b.x, b.z));
  for (const l of near) {
    if (chosen.length >= MAX_LABELS) break;
    const gap = Math.max(GAP_M, GAP_SHARE * Math.hypot(l.x, l.z));
    if (chosen.every((c) => Math.hypot(c.x - l.x, c.z - l.z) >= gap)) chosen.push(l);
  }
  return chosen;
}

function nameTexture(text) {
  const canvas = globalThis.document?.createElement('canvas'), g = canvas?.getContext('2d');
  if (!g) return { texture: new THREE.Texture(), aspect: 1 }; // no canvas outside a browser, and no 2D context in tests: a blank label
  const font = `600 ${PX}px system-ui`;
  g.font = font;
  canvas.width = Math.ceil(g.measureText(text).width) + PX / 2; canvas.height = PX * 1.4;
  g.font = font; g.textAlign = 'center'; g.textBaseline = 'middle'; g.lineJoin = 'round'; // canvas text, never HTML: names come from the pack
  g.lineWidth = PX / 6; g.strokeStyle = 'rgba(0,0,0,0.8)'; g.fillStyle = '#fff';
  g.strokeText(text, canvas.width / 2, canvas.height / 2); g.fillText(text, canvas.width / 2, canvas.height / 2);
  const texture = new THREE.CanvasTexture(canvas);
  texture.colorSpace = THREE.SRGBColorSpace;
  return { texture, aspect: canvas.width / canvas.height };
}

// u: metres to scene units. Each label stands over the tallest drawn point of its building.
export function landmarkLabels(data, u) {
  const group = new THREE.Group();
  const footprint = ({ x, z }) => { const b = data.buildingAt(x, z, 0); return b ? b.w * b.d : 0; };
  for (const { text, x, z } of nearbyLandmarks(data.landmarks, footprint)) {
    const { texture, aspect } = nameTexture(String(text));
    const label = new THREE.Sprite(new THREE.SpriteMaterial({ map: texture, transparent: true, depthWrite: false }));
    const b = data.buildingAt(x, z, 0);
    label.center.set(0.5, 0);
    label.position.set(u(x), u(data.groundAt(x, z) + (b ? b.h : 0) + ABOVE_M), u(z));
    label.scale.set(u(LETTER_M * 1.4 * aspect), u(LETTER_M * 1.4), 1);
    label.userData.landmark = text;
    group.add(label);
  }
  return group;
}
