import { describe, expect, it } from 'vitest';
import { mountLoadoutProblem, mountsOf, slotFor } from '../src/sim/config/index.js';
import { bearers, carryProblem, fill, giveTo, overPack, packLeft, takeOff } from '../src/ui/patrol-bearers.js';
import { remaining, vehiclesOf } from '../src/ui/account/pack.js';

const plan = { type: 'mounted', formation: 'file', spacing: 40 };
const row = { vehicle: 'hilux', gap: 20, side: 5, mounts: [{ slot: 'primary', system: 'rf_s', settings: { mount: 3, range: 800 } }] };

describe('Freddie patrol planning with named equipment positions', () => {
  it('keeps existing mounted settings when a compact sensor is added or removed', () => {
    const b = bearers([row], plan, 8)[0];
    const next = giveTo([row], b, 'camera_s', { mount: 2.3 });
    expect(next[0].mounts).toEqual([row.mounts[0], { slot: 'sensor_front', system: 'camera_s', settings: { mount: 2.3 } }]);
    const restored = takeOff(next, bearers(next, plan, 8)[0], 1);
    expect(restored).toEqual([row]);
    expect(row.mounts).toHaveLength(1);
  });

  it('keeps remaining equipment in its original named position', () => {
    const mounted = { ...row, mounts: [...row.mounts, { slot: 'sensor_rear', system: 'camera_s', settings: { mount: 2.4 } }] };
    const next = takeOff([mounted], bearers([mounted], plan, 8)[0], 0);
    expect(next[0].mounts).toEqual([mounted.mounts[1]]);
    expect(next[0].mounts[0].slot).toBe('sensor_rear');
  });

  it('accounts for reserved clearance when offering another device', () => {
    const entry = { vehicle: 'themis', mounts: [{ slot: 'primary', system: 'gun_hmg' }], gap: 0 };
    const b = bearers([entry], plan, 8)[0];
    expect(carryProblem(b, 'rf_s')).toMatch(/clearance/);
    expect(giveTo([entry], b, 'rf_s')).toEqual([entry]);
  });

  it('counts a legacy-named carrier once and excludes soldiers from vehicle stock', () => {
    const assets = { systems: [{ id: 'rf_s', count: 2 }, { id: 'camera_s', count: 1 }], vehicles: [{ id: 'mule', count: 2 }], people: [] };
    const structures = [
      { def: { id: 'rf_s', vehicle: 'themis', carrierId: 'carrier-1' } },
      { def: { id: 'camera_s', vehicle: 'themis', carrierId: 'carrier-1' } },
      { def: { id: 'rf_s', vehicle: 'foot', rider: 'soldier-1' } },
    ];
    expect(vehiclesOf(assets)).toEqual({ themis: 2 });
    const left = packLeft(assets, structures);
    expect(left.vehicles).toEqual({ themis: 1 });
    expect(remaining(assets, { structures, people: [] }).vehicles).toEqual([{ id: 'themis', count: 2, left: 1 }]);
  });

  it('fills real positions while preserving pack settings and reports equipment that will not fit', () => {
    const left = packLeft({ systems: [{ id: 'camera_s', count: 3, settings: { mount: 12 } }], vehicles: [{ id: 'mule', count: 1 }] }, []);
    const result = fill(plan, 8, left);
    expect(result.spare).toBe(1);
    expect(result.column).toHaveLength(1);
    expect(mountsOf(result.column[0])).toHaveLength(2);
    expect(mountLoadoutProblem('themis', result.column[0].mounts)).toBeNull();
    for (const mount of result.column[0].mounts) expect(mount.settings.mount).toBe(slotFor('themis', mount.slot).maxHeight);
    expect(overPack(result.column, left)).toEqual([]);
  });

  it('keeps a foot soldier’s kit separate from named vehicle positions', () => {
    const column = [{ vehicle: 'foot', system: 'rf_rfpatrol', soldier: 2, gap: 0 }, row];
    const dismounted = { ...plan, type: 'mixed', spacing: 5 };
    const b = bearers(column, dismounted, 4).find(value => value.key === 's2');
    const next = giveTo(column, b, 'gun_droneround');
    expect(next[0]).toMatchObject({ soldier: 2, system: 'rf_rfpatrol', also: ['gun_droneround'] });
    expect(next[1]).toEqual(row);
  });

  it('keeps a soldier’s settings attached to the retained device when its first device is removed', () => {
    const column = [{ vehicle: 'foot', system: 'rf_rfpatrol', also: ['gun_droneround'], soldier: 1, gap: 0,
      settings: [{ sensitivity: 6 }, { reload: 12 }] }];
    const b = bearers(column, { type: 'dismounted', formation: 'file', spacing: 5 }, 4).find(value => value.key === 's1');
    const next = takeOff(column, b, 0);
    expect(next[0].system).toBe('gun_droneround');
    expect(next[0].settings).toEqual([{ reload: 12 }]);
    expect(column[0].settings).toEqual([{ sensitivity: 6 }, { reload: 12 }]);
  });
});
