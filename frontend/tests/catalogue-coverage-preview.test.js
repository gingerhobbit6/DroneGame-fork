import { describe, expect, it } from 'vitest';
import { ASSETS, ASSET_GROUPS, assetForLocation, getAsset } from '../src/asset-preview/catalogue.js';
import { STRUCTURES } from '../src/sim/config/systems.js';
import { AIRCRAFT_IDS, MOUNTED_SYSTEM_IDS, SYSTEM_IDS, EQUIPMENT_IDS, PATROL_IDS, EXPECTED_MODEL_IDS, ADDITIONAL_MOUNTED_IDS, NEW_CARRIER_IDS } from './preview-roster.js';

describe('complete researched model catalogue', () => {
  it('covers every drone, system and carrier, plus crewed aircraft and projectile bodies', () => {
    expect(AIRCRAFT_IDS).toHaveLength(42);
    expect(MOUNTED_SYSTEM_IDS).toHaveLength(19);
    expect(SYSTEM_IDS).toHaveLength(50);
    expect(EQUIPMENT_IDS).toHaveLength(31);
    expect(PATROL_IDS).toHaveLength(10);
    expect(Object.keys(ASSETS).sort()).toEqual(EXPECTED_MODEL_IDS);
    expect(new Set(EXPECTED_MODEL_IDS).size).toBe(112);
  });

  it('groups every model once and keeps carrier-only models separate from mounted systems', () => {
    expect(ASSET_GROUPS.flatMap(({ entries }) => entries.map(({ id }) => id)).sort()).toEqual(EXPECTED_MODEL_IDS);
    expect(Object.values(ASSETS).filter(({ patrolVehicle }) => patrolVehicle).map(({ id }) => id).sort()).toEqual(PATROL_IDS);
    expect(Object.values(ASSETS).filter(({ mountedSystem }) => mountedSystem).map(({ id }) => id).sort()).toEqual(SYSTEM_IDS);
    expect(ASSET_GROUPS.find(({ label }) => label === 'Vehicles').entries.map(entry => entry.id).sort()).toEqual(PATROL_IDS);
    expect(ASSET_GROUPS.find(({ label }) => label === 'Sensors').entries).toHaveLength(17);
    expect(ASSET_GROUPS.find(({ label }) => label === 'Ground systems').entries).toHaveLength(33);
  });

  it.each(SYSTEM_IDS)('selects the existing game ID %s through a trusted local path', (id) => {
    expect(Object.hasOwn(STRUCTURES, id)).toBe(true);
    expect(assetForLocation('/drones.html', `?asset=${id}&url=https://outside.invalid/file.glb`)).toBe(getAsset(id));
    expect(getAsset(id).url).toBe(`/assets/${id}/${id}.glb`);
  });

  it.each(NEW_CARRIER_IDS)('selects new carrier %s without changing its gameplay catalogue', (id) => {
    const asset = getAsset(id);
    expect(assetForLocation('/drones.html', `?asset=${id}&url=https://outside.invalid/file.glb`)).toBe(asset);
    expect(asset.url).toBe(`/assets/${id}/${id}.glb`);
    expect(asset.patrolVehicle).toBe(true);
    expect(asset.mountedSystem).toBe(false);
    expect(asset.motions).toHaveLength(id === 'boxer' ? 8 : 4);
    expect(asset.motions.every(({ name, axis }) => name.startsWith('wheel_') && axis === 'x')).toBe(true);
  });

  it('labels representative carriers and generic equipment explicitly', () => {
    const representative = Object.values(ASSETS).filter(({ representativeCarrier, representativeSystem }) => representativeCarrier || representativeSystem);
    expect(representative.length).toBeGreaterThan(1);
    for (const asset of representative) {
      expect(`${asset.title} ${asset.subtitle}`).toMatch(/representative|generic|comparable/i);
      if (asset.representativeCarrier) expect(asset.subtitle).toMatch(/representative/i);
    }
  });

  it('distinguishes the new ground-system export category from the existing vehicle exports', () => {
    for (const id of ADDITIONAL_MOUNTED_IDS) expect(getAsset(id).exportCategory).toBe('ground-system');
    for (const id of EQUIPMENT_IDS) expect(getAsset(id).exportCategory).toBe('equipment');
    for (const id of [...PATROL_IDS, 'gun_skyranger', 'gun_gepard', 'missile_hvm', 'missile_skysabre']) expect(getAsset(id).exportCategory).toBe('vehicle');
  });

  it.each([...ADDITIONAL_MOUNTED_IDS, ...NEW_CARRIER_IDS])('has finite authored frames and a usable detail camera for %s', (id) => {
    const asset = getAsset(id);
    expect(asset.dimensions.every(value => Number.isFinite(value) && value > 0)).toBe(true);
    for (const { position, target } of Object.values(asset.views)) expect([...position, ...target].every(Number.isFinite)).toBe(true);
    const detail = asset.views.detail;
    const distance = Math.hypot(...detail.position.map((value, axis) => value - detail.target[axis]));
    expect(distance).toBeGreaterThan(asset.minDistance); expect(distance).toBeLessThan(asset.maxDistance);
  });

  it.each(MOUNTED_SYSTEM_IDS)('keeps %s equipment static and exposes only genuine wheel pivots', (id) => {
    const asset = getAsset(id);
    expect(asset.group).toBe('Ground systems');
    for (const motion of asset.motions) {
      expect(motion.name).toMatch(/^wheel_/);
      expect(motion.axis).toBe('x');
    }
    expect(asset.control).toBe(asset.motions.length ? 'Spin wheels' : '');
  });
});
