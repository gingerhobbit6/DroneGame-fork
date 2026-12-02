import { describe, expect, it } from 'vitest';
import { STRUCTURES } from '../src/sim/config/index.js';
import { PROJECTILE_ASSETS, PROJECTILE_MODEL_IDS } from '../src/asset-preview/catalogue-projectiles.js';
import { ASSETS, assetForLocation } from '../src/asset-preview/catalogue.js';

describe('flying projectile artwork is separate from launcher artwork', () => {
  it('covers every missile and interceptor currently in the game', () => {
    const guided = Object.values(STRUCTURES).filter(def => ['missile', 'interceptor'].includes(def.kind)).map(def => def.id).sort();
    expect(Object.keys(PROJECTILE_MODEL_IDS).sort()).toEqual(guided);
    expect(new Set(Object.values(PROJECTILE_MODEL_IDS)).size).toBe(10);
    for (const [effector, id] of Object.entries(PROJECTILE_MODEL_IDS)) {
      expect(id).not.toBe(effector);
      expect(ASSETS[id]).toBe(PROJECTILE_ASSETS[id]);
      expect(assetForLocation('/drones.html', `?asset=${id}&url=https://outside.invalid/model.glb`)).toBe(ASSETS[id]);
      expect(ASSETS[id].url).toBe(`/assets/${id}/${id}.glb`);
    }
  });

  it('uses the correct propeller axes and keeps missile bodies static', () => {
    for (const id of ['camm', 'amraam', 'starstreak', 'lmm', 'coyote2', 'frankenburg_mk1']) {
      expect(ASSETS[id].motions).toEqual([]);
      expect(ASSETS[id].exportCategory).toBe('projectile');
    }
    for (const id of ['sting', 'p1sun']) {
      expect(ASSETS[id].motions).toHaveLength(4);
      expect(ASSETS[id].motions.every(motion => motion.axis === 'z')).toBe(true);
    }
    expect(ASSETS.dronehunter.motions).toHaveLength(6);
    expect(ASSETS.dronehunter.motions.every(motion => motion.axis === 'y')).toBe(true);
    expect(ASSETS.merops.motions).toHaveLength(1);
    expect(ASSETS.merops.motions[0].axis).toBe('z');
  });
});
