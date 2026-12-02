// The "lite" look: a render-only profile for a weak laptop (integrated graphics, few cores), switched by view.lite.
// Everything here is about what is drawn, never about the rules, and each choice is a small pure function so it can be tested.
// With lite off every function returns the full game's value, so the full game is unchanged.

import { view } from './view.js';

export const FULL_MAP = 4096; // the map canvas, px a side, in the full game
export const LITE_MAPS = [4096, 2048, 1536]; // by level: lite at the full game's map (13 m a pixel, so the 10 m satellite shows), then scenery off and a 2048 map, then smaller
export const LITE_FPS = 30; // the most frames a second drawn
export const LITE_STRIDE = 5; // the least grid cells between terrain mesh vertices
export const LITE_SEGMENTS = 400; // the most terrain mesh segments a side (the full game allows 540)
export const MAX_LEVEL = 2; // 0 lite, 1 scenery off, 2 and a 1536 px map
export const IDLE_BEAT_MS = 500; // an idle scene is still drawn this often, so nothing the checks miss stays stale for long
export const AFTER_INPUT_MS = 700; // and drawn every frame this long after the player touches the mouse or keys

// Whether the profile is on. view.lite is added to view.js by the demo, so undefined means off.
export const isLite = () => view.lite === true;

// How many grid cells apart the drawn terrain's vertices are. n: grid points a side; base: the full game's meshStride.
export function terrainStride(base, n, lite) {
  const full = Math.max(1, base, Math.ceil((n - 1) / 540));
  return lite ? Math.max(full, LITE_STRIDE, Math.ceil((n - 1) / LITE_SEGMENTS)) : full;
}

// The map canvas size for a lite level, or the full size when lite is off.
export const mapSizeFor = (lite, level = 0) => (lite ? LITE_MAPS[Math.min(Math.max(level, 0), MAX_LEVEL)] : FULL_MAP);

// The share of trees (or houses) kept at a distance (m) from the site: most near the site, falling away to the edge of the world.
// lite off keeps them all.
export function sceneryDensity(distance, lite, { near = 1500, far = 6000, nearKeep = 0.6, farKeep = 0.15 } = {}) {
  if (!lite) return 1;
  const t = Math.min(Math.max((distance - near) / (far - near), 0), 1);
  return nearKeep + (farKeep - nearKeep) * t;
}

// A steady pick of which instances to keep: item i is kept when its share is under the density. The golden-ratio spacing spreads the
// kept ones evenly through the list whatever its order, with no random numbers, so the same world always keeps the same ones.
const GOLDEN = 0.6180339887498949;
export const keeps = (i, density) => density >= 1 || (i * GOLDEN) % 1 < density;

// Particle pools and spawns in lite: a share of the full count (smoke and fire are the costly ones: soft, blended and overlapping).
export const particleShare = (lite) => (lite ? 0.35 : 1);
export const spawnCount = (n, lite) => (lite ? Math.max(1, Math.round(n * particleShare(true))) : n);

// The renderer's pixel ratio: one pixel a pixel in lite, as the browser's own scale is what makes a laptop's screen slow.
export const pixelRatio = (lite, device) => (lite ? 1 : Math.min(device, 2));

// Whether enough time has passed since the last drawn frame to draw another at fps (a little early is fine, so 60 Hz screens give 30).
export const frameDue = (nowMs, lastMs, fps = LITE_FPS) => nowMs - lastMs >= 1000 / fps - 4;

// The picture needs drawing again if anything the checks watch has changed, or the idle beat has come round. Each of `still`'s
// entries is true when that thing has not changed since the last drawn frame.
export function needsDraw({ nowMs, lastMs, inputMs, still, busy }) {
  if (busy) return true;
  if (nowMs - inputMs < AFTER_INPUT_MS) return true;
  if (nowMs - lastMs >= IDLE_BEAT_MS) return true;
  return !still;
}

// Whether two lists of numbers (a camera pose, say) are the same.
export function sameNumbers(a, b) {
  if (!a || !b || a.length !== b.length) return false;
  for (let i = 0; i < a.length; i++) if (a[i] !== b[i]) return false;
  return true;
}

// A silent frame-rate watchdog. frame(dt) is given the seconds since the last drawn frame; when the smoothed rate stays under
// `floor` for `seconds` it steps the level up by one (0 to MAX_LEVEL) and returns the new level, else null. The first `warmup`
// seconds after a start are not counted, as a new world's first frames compile shaders and upload the map. rest() is for a break in
// drawing (the scene was idle, the tab was hidden), which says nothing about how fast frames come.
export function createWatchdog({ floor = 20, seconds = 5, warmup = 2, maxLevel = MAX_LEVEL, smooth = 0.1 } = {}) {
  let level = 0, slow = 0, warm = warmup, avg = 0;
  const restart = () => { slow = 0; avg = 0; warm = warmup; };
  return {
    get level() { return level; },
    get fps() { return avg ? 1 / avg : null; },
    frame(dt) {
      if (!(dt > 0) || dt > 2) { avg = 0; return null; } // a pause or a hidden tab, not a slow frame
      if (warm > 0) { warm -= dt; return null; }
      avg = avg ? avg + (dt - avg) * smooth : dt;
      slow = 1 / avg < floor ? slow + dt : 0;
      if (slow < seconds || level >= maxLevel) return null;
      level++;
      restart();
      return level;
    },
    rest() { avg = 0; },
    restart,
    reset() { level = 0; restart(); },
  };
}
