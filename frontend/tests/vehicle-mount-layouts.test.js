import { describe, expect, it } from 'vitest';
import { MOUNTS, PATROL_VEHICLES, STRUCTURES, VEHICLE_MOUNTS, carrierCounts, carries,
  defaultSlot, mountFits, mountLoadoutProblem, mountSettings, mountsOf, slotFor, slotsFor } from '../src/sim/config/index.js';

const assignment = (slot, system, settings) => ({ slot, system, ...(settings ? { settings } : {}) });

describe('researched game vehicle layouts', () => {
  it('covers every carrier and keeps known equipment in distinct named positions', () => {
    expect(Object.keys(VEHICLE_MOUNTS).sort()).toEqual(Object.keys(PATROL_VEHICLES).sort());
    for (const [vehicle, profile] of Object.entries(VEHICLE_MOUNTS)) {
      expect(profile.slots.length).toBeGreaterThanOrEqual(2);
      expect(profile.slots.length).toBeLessThanOrEqual(4);
      expect(new Set(profile.slots.map(slot => slot.id)).size).toBe(profile.slots.length);
      for (const slot of profile.slots) {
        expect(slot.position).toHaveLength(3);
        expect(slot.position.every(Number.isFinite)).toBe(true);
        expect(slot.height).toBeGreaterThan(slot.position[1]);
        expect(slot.maxHeight).toBeGreaterThanOrEqual(slot.height);
        for (const system of slot.allowed) {
          expect(STRUCTURES[system]).toBeDefined();
          expect(MOUNTS[system]).toBeDefined();
          expect(carries(vehicle, system)).toBe(true);
          if (slot.role === 'sensor') expect(STRUCTURES[system].role).toBe('sensor');
        }
      }
    }
  });

  it('provides a usable fully occupied modest loadout for every carrier', () => {
    for (const [vehicle, { slots }] of Object.entries(VEHICLE_MOUNTS)) {
      const mounts = slots.map(slot => assignment(slot.id, slot.role === 'light' ? 'gun_s' : slot.id === 'primary' ? 'jammer_s' : 'camera_s'));
      expect(mountLoadoutProblem(vehicle, mounts)).toBeNull();
    }
  });

  it('reserves clearance for large launchers and turrets without shrinking them', () => {
    expect(mountLoadoutProblem('boxer', [assignment('primary', 'gun_skyranger')])).toBeNull();
    expect(mountLoadoutProblem('boxer', [assignment('primary', 'gun_skyranger'), assignment('sensor_front', 'camera_s')])).toMatch(/reserves/);
    expect(mountLoadoutProblem('patria', [assignment('primary', 'missile_rr'), assignment('sensor_front', 'camera_s')])).toBeNull();
    expect(mountLoadoutProblem('patria', [assignment('primary', 'missile_rr'), assignment('sensor_rear', 'camera_s')])).toMatch(/reserves/);
    expect(mountFits('boxer', 'sensor_left', 'radar_l')).toBe(false);
  });

  it('limits compact radars to one panel and keeps Jackal’s second weapon restricted', () => {
    expect(mountLoadoutProblem('hilux', [assignment('sensor_front', 'radar_s', { panels: 1 })])).toBeNull();
    expect(mountLoadoutProblem('hilux', [assignment('sensor_front', 'radar_s', { panels: 4 })])).toMatch(/at most 1/);
    expect(mountFits('jackal', 'light', 'gun_s')).toBe(true);
    expect(mountFits('jackal', 'light', 'missile_s')).toBe(false);
    expect(mountFits('jackal', 'light', 'gun_50')).toBe(false);
  });

  it('applies swept primary reservations only to equipment in the primary position', () => {
    expect(mountLoadoutProblem('hilux', [assignment('sensor_front', 'radar_s'), assignment('sensor_rear', 'rf_s')])).toBeNull();
    expect(mountLoadoutProblem('hilux', [assignment('primary', 'radar_s'), assignment('sensor_rear', 'rf_s')])).toMatch(/reserves/);
  });

  it('retains civilian conversion restrictions and former single-device fits', () => {
    for (const vehicle of ['van', 'lorry']) {
      for (const system of ['gun_s', 'gun_hmg', 'missile_s', 'missile_rr']) expect(carries(vehicle, system)).toBe(false);
      for (const system of ['rf', 'jammer', 'interceptor']) expect(carries(vehicle, system)).toBe(true);
    }
    expect(carries('lorry', 'radar_giraffe')).toBe(true);
    expect(carries('van', 'radar_giraffe')).toBe(false);
    expect(defaultSlot('mule', 'gun_hmg')).toBe('primary');
    expect(mountsOf({ vehicle: 'hilux', system: 'rf' })).toEqual([assignment('primary', 'rf')]);
  });

  it('rejects unknown, duplicate, empty and malformed loadouts', () => {
    for (const [vehicle, mounts] of [
      ['constructor', [assignment('primary', 'rf')]], ['hilux', []],
      ['hilux', [assignment('constructor', 'rf')]], ['hilux', [assignment('primary', 'constructor')]],
      ['hilux', [assignment('primary', 'rf'), assignment('primary', 'camera_s')]],
      ['hilux', [assignment('primary', 'rf', [])]],
      ['hilux', [{ slot: 'primary', system: 'rf', coordinate: [0, 0, 0] }]],
      ['hilux', [null]], ['hilux', Array(5).fill(assignment('primary', 'rf'))],
    ]) expect(mountLoadoutProblem(vehicle, mounts)).toEqual(expect.any(String));
    expect(slotsFor('__proto__')).toEqual([]);
    expect(slotFor('hilux', 'toString')).toBeNull();
  });

  it('uses physical slot heights and panel limits independently of generic stand settings', () => {
    const slot = slotFor('hilux', 'sensor_front');
    expect(mountSettings('hilux', slot.id, 'camera_s')).toMatchObject({ mount: slot.height });
    expect(mountSettings('hilux', slot.id, 'camera_s', { mount: 25 })).toMatchObject({ mount: slot.maxHeight });
    expect(mountSettings('hilux', slot.id, 'radar_s', { mount: NaN, panels: 4 })).toMatchObject({ mount: slot.height, panels: 1 });
    expect(mountSettings('hilux', slot.id, 'camera_s', { mount: -20 }).mount).toBeCloseTo(slot.position[1] + .1);
  });

  it('counts shared carriers once and keeps ungrouped legacy vehicles independent', () => {
    const structures = [
      { def: { vehicle: 'hilux', carrierId: 'c1' } }, { def: { vehicle: 'hilux', carrierId: 'c1' } },
      { def: { vehicle: 'hilux', carrierId: 'c2' }, escort: true },
      { def: { vehicle: 'mule' } }, { def: { vehicle: 'mule' } }, { def: { id: 'rf' } },
    ];
    expect(carrierCounts(structures)).toEqual({ hilux: 2, themis: 2 });
    expect(carrierCounts(structures, s => !s.escort)).toEqual({ hilux: 1, themis: 2 });
  });
});
