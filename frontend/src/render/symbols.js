// NATO map symbols after APP-6(D) / MIL-STD-2525D, as counter-drone displays show at map range, where a true-size model is
// under a pixel and one drawn many times life size reads as a toy. Each symbol is drawn once to a canvas and its texture shared.
// A key is 'affiliation:icon', or 'friend:infantry:echelon' for a group of soldiers. friend is our land equipment (a circle); hostile, unknown and pending are air (open at the
// bottom); unseen is the hostile frame in grey, for a drone no sensor has.

import * as THREE from 'three';
import { VIEW_HEIGHT, view } from './view.js';

// A model drawn more than this many times life size gives way to its symbol: a system's from about 1.5 km of zoom, while at a few
// hundred metres it is 2 to 4 times life size and keeps its model.
const SYMBOL_OVER = 12;
export const SYMBOL_PX = 36; // how big a symbol is drawn on the screen, in pixels
// Whether something drawn this many times life size is shown as its symbol: only with map symbols switched on, and never in the
// ground view, where everything is near.
export const asSymbol = (timesLife) => view.symbols && !view.eye && timesLife > SYMBOL_OVER;

const S = 64, K = 0.38; // the canvas, and its pixels per unit of the 200 x 200 box the standard draws symbols in
const FILL = { friend: '#80e0ff', 'friendly-air': '#80e0ff', neutral: '#80dfaa', hostile: '#ff8080', unknown: '#ffff80', pending: '#ffff80', unseen: '#8a94a3' };
const TEXT = { radar: 'RAD', rf: 'RF', camera: 'EO', acoustic: 'ACU', jammer: 'EW', gun: 'GUN', laser: 'LSR' }; // text icons, where no glyph is standard

const hostileAir = (g) => { g.moveTo(45, 150); g.lineTo(45, 70); g.lineTo(100, 20); g.lineTo(155, 70); g.lineTo(155, 150); };
const unknownAir = (g) => {
  g.moveTo(65, 150); g.bezierCurveTo(10, 150, 15, 60, 65, 60);
  g.bezierCurveTo(65, 10, 135, 10, 135, 60); g.bezierCurveTo(185, 60, 190, 150, 135, 150);
};
const UAV = [[-45, -19], [0, 4], [45, -19], [45, -5], [0, 20], [-45, -5]];
const ROTOR = [[-36, -12], [36, 12], [36, -12], [-36, 12]]; // the rotary-wing bow tie
const MISSILE = [[0, -44], [8, -30], [8, 18], [20, 34], [-20, 34], [-8, 18], [-8, -30]];
const AIRCRAFT = [[-5, -36], [5, -36], [8, -7], [37, 12], [37, 20], [7, 9], [6, 29], [17, 36], [-17, 36], [-6, 29], [-7, 9], [-37, 20], [-37, 12], [-8, -7]];
const shape = (g, y, pts) => { g.beginPath(); for (const [a, b] of pts) g.lineTo(100 + a, y + b); g.fill(); };

// A friendly land unit: the rectangle frame, and the echelon above it (APP-6 amplifier B): a team is a slashed circle, a section
// two dots, a platoon three.
export const ECHELON_MARK = { fireteam: 'team', section: 2, platoon: 3 };
function drawUnit(g, aff, echelon) {
  const k = 0.34;
  g.setTransform(k, 0, 0, k, S / 2 - 100 * k, S / 2 - 92 * k);
  g.lineWidth = 8; g.lineJoin = 'round'; g.strokeStyle = '#000'; g.fillStyle = FILL[aff];
  g.fillRect(25, 62, 150, 100); g.strokeRect(25, 62, 150, 100);
  g.beginPath(); g.moveTo(25, 62); g.lineTo(175, 162); g.moveTo(175, 62); g.lineTo(25, 162); g.stroke(); // infantry: crossed rifles
  const mark = ECHELON_MARK[echelon];
  g.fillStyle = '#000';
  if (mark === 'team') {
    g.lineWidth = 7; g.beginPath(); g.arc(100, 34, 15, 0, Math.PI * 2); g.stroke();
    g.beginPath(); g.moveTo(80, 54); g.lineTo(120, 14); g.stroke();
  } else if (mark) {
    for (let i = 0; i < mark; i++) { g.beginPath(); g.arc(100 + (i - (mark - 1) / 2) * 32, 36, 11, 0, Math.PI * 2); g.fill(); }
  }
}
// The echelon a group of this many soldiers is drawn as: a fire team of about four, a section of about eight, a platoon above that.
export const echelonFor = (count) => (count <= 5 ? 'fireteam' : count <= 12 ? 'section' : 'platoon');

function draw(g, aff, icon, echelon) {
  if (icon === 'infantry') { drawUnit(g, aff, echelon); return; }
  const land = aff === 'friend', y = land ? 86 : 95; // where the icon sits: the circle's middle, or low in an air frame's
  g.setTransform(K, 0, 0, K, S / 2 - 100 * K, S / 2 - 86 * K);
  g.lineWidth = 8; g.lineJoin = 'round'; g.strokeStyle = '#000'; g.fillStyle = FILL[aff];
  g.beginPath();
  if (land) g.arc(100, 86, 60, 0, Math.PI * 2);
  else if (aff === 'neutral') { g.moveTo(45, 150); g.lineTo(45, 30); g.lineTo(155, 30); g.lineTo(155, 150); }
  else if (aff === 'friendly-air') { g.moveTo(40, 150); g.lineTo(40, 90); g.arc(100, 90, 60, Math.PI, 0); g.lineTo(160, 150); }
  else (aff === 'hostile' || aff === 'unseen' ? hostileAir : unknownAir)(g);
  g.fill();
  if (aff === 'pending') g.setLineDash([16, 12]);
  g.stroke();
  g.fillStyle = '#000';
  if (icon === 'rotary') { shape(g, y - 20, ROTOR); shape(g, y + 16, UAV); }
  else if (icon === 'uav' || icon === 'interceptor') shape(g, y, UAV);
  else if (icon === 'missile') shape(g, y, MISSILE);
  else if (icon === 'aircraft') shape(g, y, AIRCRAFT);
  else { g.font = 'bold 42px sans-serif'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(TEXT[icon] ?? '?', 100, y + 2); }
}

const textures = new Map(); // key -> texture, shared by every sprite showing it
// The symbol as a picture for the page, such as a card: a data URL, or null where nothing can be drawn (tests).
export function symbolPicture(key) {
  const t = texture(key);
  try { return t.userData.drawn ? t.image.toDataURL() : null; } catch { return null; }
}
function texture(key) {
  let t = textures.get(key);
  if (!t) {
    const c = globalThis.document?.createElement('canvas'); // none outside a browser, and no 2D context in tests: the texture stays blank
    const g = c && (c.width = c.height = S, c.getContext('2d'));
    if (g) draw(g, ...key.split(':'));
    t = c ? new THREE.CanvasTexture(c) : new THREE.Texture();
    t.userData.drawn = !!g;
    t.colorSpace = THREE.SRGBColorSpace;
    textures.set(key, t);
  }
  return t;
}

// A symbol that keeps its size on the screen and reads over the ground. Its owner disposes its material and geometry, never the texture.
export function symbolSprite(key, renderOrder) {
  const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: texture(key), sizeAttenuation: false, depthTest: false, depthWrite: false }));
  s.geometry = s.geometry.clone(); // its own quad, so freeing a view never frees the one every sprite shares
  s.renderOrder = renderOrder;
  s.userData.symbol = key;
  return s;
}

export function setSymbol(s, key) {
  if (s.userData.symbol === key) return;
  s.material.map = texture(key);
  s.userData.symbol = key;
}

// A fused track's symbol: pending while tentative, unknown until a camera names the airframe, then hostile.
export const trackSymbol = (tr) => (tr.status === 'tentative' ? 'pending:uav' : tr.neutral ? 'neutral:aircraft'
  : tr.airframe && tr.airframe !== 'Unknown' ? `hostile:${tr.airframe === 'Multirotor' ? 'rotary' : 'uav'}` : 'unknown:uav');
// A true drone's symbol: hostile once a sensor has it, grey while none does.
export const droneSymbol = (def, tracked, allegiance) => {
  const nonCombat = allegiance === 'neutral' || allegiance === 'friendly';
  const affiliation = !tracked ? 'unseen' : allegiance === 'friendly' ? 'friendly-air' : allegiance === 'neutral' ? 'neutral' : 'hostile';
  return `${affiliation}:${def.airframe === 'Multirotor' || def.model === 'heli' ? 'rotary' : nonCombat ? 'aircraft' : 'uav'}`;
};

// The scale that draws a symbol px pixels tall under a parent drawn `parent` times its size.
export const symbolScale = (px = SYMBOL_PX, parent = 1) => (px * VIEW_HEIGHT) / (globalThis.innerHeight || 768) / parent;

// The same drawing for the live view and the replay. A drone shows as its model, in its own paint whether a sensor has it or
// not (its name tag is fainter while none does), or with map symbols on and zoomed out as its symbol.
export function styleDrone(o, def, tracked, symbol, k, allegiance) {
  o.model.visible = !symbol; o.symbol.visible = symbol;
  if (!symbol) return;
  setSymbol(o.symbol, droneSymbol(def, tracked, allegiance));
  o.symbol.material.opacity = tracked ? 1 : 0.85; // grey already says no sensor has it: fainter than this was lost against the hills
  o.symbol.scale.setScalar(symbolScale(SYMBOL_PX, k));
}
// How far above a drone its name tag goes, clear of what is drawn; dist is how far the camera is from it.
export const droneTagHeight = (def, symbol, k, dist) => (symbol ? symbolScale(SYMBOL_PX * 0.75) * dist : def.size * k * 0.7);

// A track's symbol is smaller while tentative, darker while coasting, and faded unless tracks are highlighted. It shows with map
// symbols on, or with the truth overlay off, when nothing else marks the track; otherwise the track is its error ring and name tag.
export function styleTrack(sprite, tr, highlight) {
  sprite.visible = view.symbols || !view.truth;
  if (!sprite.visible) return;
  setSymbol(sprite, trackSymbol(tr));
  sprite.material.color.setScalar(tr.status === 'coasting' ? 0.55 : 1);
  sprite.material.opacity = highlight ? 1 : 0.55;
  sprite.scale.setScalar(symbolScale(tr.status === 'tentative' ? SYMBOL_PX * 0.75 : SYMBOL_PX));
}
// A track's name tag: a tentative one shows only while tracks are highlighted.
export const trackTagShown = (tr, highlight) => highlight || tr.status !== 'tentative';
export const trackTagOpacity = (tr, highlight) => (highlight ? (tr.status === 'tentative' ? '0.55' : '1') : (tr.status === 'tentative' ? '0.4' : '0.75'));
