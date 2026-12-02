// The lite render profile: its choices are pure functions, and with lite off they give the full game's values.

import { describe, expect, it } from 'vitest';
import {
  FULL_MAP, IDLE_BEAT_MS, AFTER_INPUT_MS, LITE_SEGMENTS, createWatchdog, frameDue, keeps, mapSizeFor, needsDraw, particleShare,
  pixelRatio, sameNumbers, sceneryDensity, spawnCount, terrainStride,
} from '../src/render/lite.js';

describe('lite choices', () => {
  it('terrain stride is the full game\'s when lite is off, and coarser (never finer) when on', () => {
    expect(terrainStride(3, 1000, false)).toBe(3);
    expect(terrainStride(3, 4150, false)).toBe(Math.ceil(4149 / 540)); // the full game's own segment cap
    expect(terrainStride(3, 1000, true)).toBe(5);
    expect(terrainStride(3, 4150, true)).toBe(Math.ceil(4149 / LITE_SEGMENTS));
    for (const n of [200, 1000, 2500, 4150]) expect(terrainStride(3, n, true)).toBeGreaterThanOrEqual(terrainStride(3, n, false));
  });

  it('the map canvas is 4096 normally and at first in lite, 2048 once the watchdog steps down, and 1536 at the last level', () => {
    expect(mapSizeFor(false, 2)).toBe(FULL_MAP);
    expect(mapSizeFor(true, 0)).toBe(FULL_MAP);
    expect(mapSizeFor(true, 1)).toBe(2048);
    expect(mapSizeFor(true, 2)).toBe(1536);
    expect(mapSizeFor(true, 9)).toBe(1536);
  });

  it('thins scenery by distance, and not at all with lite off', () => {
    expect(sceneryDensity(0, false)).toBe(1);
    expect(sceneryDensity(5000, false)).toBe(1);
    expect(sceneryDensity(0, true)).toBeCloseTo(0.6);
    expect(sceneryDensity(1500, true)).toBeCloseTo(0.6);
    expect(sceneryDensity(6000, true)).toBeCloseTo(0.15);
    expect(sceneryDensity(99999, true)).toBeCloseTo(0.15);
    expect(sceneryDensity(3000, true)).toBeLessThan(sceneryDensity(2000, true));
  });

  it('keeps the share it is asked for, evenly spread, the same every time', () => {
    for (const d of [0.15, 0.4, 0.6]) {
      let kept = 0;
      for (let i = 0; i < 20000; i++) if (keeps(i, d)) kept++;
      expect(kept / 20000).toBeCloseTo(d, 1);
    }
    expect(Array.from({ length: 1000 }, (_, i) => keeps(i, 1)).every(Boolean)).toBe(true);
    // evenly: no long run of dropped items in a list kept at half
    let run = 0, longest = 0;
    for (let i = 0; i < 5000; i++) { run = keeps(i, 0.5) ? 0 : run + 1; longest = Math.max(longest, run); }
    expect(longest).toBeLessThan(6);
    expect(keeps(123, 0.3)).toBe(keeps(123, 0.3));
  });

  it('effects are a share of the full count in lite and untouched otherwise', () => {
    expect(particleShare(false)).toBe(1);
    expect(particleShare(true)).toBeLessThan(0.5);
    expect(spawnCount(9, false)).toBe(9);
    expect(spawnCount(9, true)).toBeLessThan(9);
    expect(spawnCount(1, true)).toBe(1); // never none: a flash still shows
  });

  it('pixel ratio is 1 in lite, the device\'s up to 2 otherwise', () => {
    expect(pixelRatio(true, 3)).toBe(1);
    expect(pixelRatio(false, 3)).toBe(2);
    expect(pixelRatio(false, 1.25)).toBe(1.25);
  });

  it('a 60 Hz screen draws every second frame in lite, and a 144 Hz screen about every fifth', () => {
    expect(frameDue(16.7, 0)).toBe(false);
    expect(frameDue(33.4, 0)).toBe(true);
    let drawn = 0, last = -1000;
    for (let t = 0; t < 1000; t += 1000 / 144) if (frameDue(t, last)) { drawn++; last = t; }
    expect(drawn).toBeGreaterThanOrEqual(28);
    expect(drawn).toBeLessThanOrEqual(36);
  });
});

describe('idle frames', () => {
  const base = { nowMs: 10000, lastMs: 9900, inputMs: 0, still: true, busy: false };
  it('skips a still scene, and draws on a change, recent input, busy effects, or the beat', () => {
    expect(needsDraw(base)).toBe(false);
    expect(needsDraw({ ...base, still: false })).toBe(true);
    expect(needsDraw({ ...base, busy: true })).toBe(true);
    expect(needsDraw({ ...base, inputMs: base.nowMs - AFTER_INPUT_MS + 1 })).toBe(true);
    expect(needsDraw({ ...base, inputMs: base.nowMs - AFTER_INPUT_MS })).toBe(false);
    expect(needsDraw({ ...base, lastMs: base.nowMs - IDLE_BEAT_MS })).toBe(true);
  });
  it('compares camera poses', () => {
    expect(sameNumbers([1, 2, 3], [1, 2, 3])).toBe(true);
    expect(sameNumbers([1, 2, 3], [1, 2, 3.0001])).toBe(false);
    expect(sameNumbers(null, [1])).toBe(false);
    expect(sameNumbers([1], [1, 2])).toBe(false);
  });
});

describe('frame-rate watchdog', () => {
  // runs frames of dt seconds for `seconds`, returning the levels it stepped to
  function run(dog, dt, seconds) {
    const steps = [];
    for (let t = 0; t < seconds; t += dt) { const s = dog.frame(dt); if (s !== null) steps.push([Math.round(t), s]); }
    return steps;
  }

  it('stays quiet at 30 fps', () => {
    const dog = createWatchdog();
    expect(run(dog, 1 / 30, 60)).toEqual([]);
    expect(dog.level).toBe(0);
  });

  it('steps down once after 5 slow seconds (after its warm-up), then again after 5 more, then stops', () => {
    const dog = createWatchdog();
    const steps = run(dog, 1 / 12, 40); // 12 fps
    expect(steps.map((s) => s[1])).toEqual([1, 2]);
    expect(steps[0][0]).toBeGreaterThanOrEqual(7); // 2 s warm-up, then 5 s
    expect(steps[0][0]).toBeLessThanOrEqual(8);
    expect(steps[1][0] - steps[0][0]).toBeGreaterThanOrEqual(7); // warms up again after a step, as the change itself hitches
    expect(dog.level).toBe(2);
  });

  it('a short hitch does not step it down', () => {
    const dog = createWatchdog();
    run(dog, 1 / 30, 5);
    run(dog, 1 / 8, 3); // three slow seconds
    run(dog, 1 / 30, 20);
    expect(dog.level).toBe(0);
  });

  it('a slow stretch broken by a good one starts counting again', () => {
    const dog = createWatchdog();
    for (let i = 0; i < 4; i++) { run(dog, 1 / 10, 4); run(dog, 1 / 30, 3); }
    expect(dog.level).toBe(0);
  });

  it('ignores gaps: a long idle frame or a hidden tab is not a slow rate', () => {
    const dog = createWatchdog();
    run(dog, 1 / 30, 5);
    for (let i = 0; i < 100; i++) { expect(dog.frame(30)).toBeNull(); dog.frame(0); dog.frame(NaN); }
    run(dog, 1 / 30, 20);
    expect(dog.level).toBe(0);
  });

  it('can be told of a break with rest(), and put right back with reset()', () => {
    const dog = createWatchdog({ warmup: 0 });
    run(dog, 1 / 10, 6);
    expect(dog.level).toBe(1);
    dog.reset();
    expect(dog.level).toBe(0);
    dog.rest();
    expect(dog.fps).toBeNull();
  });

  it('at a different floor and duration', () => {
    const dog = createWatchdog({ floor: 40, seconds: 2, warmup: 0, maxLevel: 1 });
    expect(run(dog, 1 / 30, 10).map((s) => s[1])).toEqual([1]);
  });
});
