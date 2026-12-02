// The pack editor's catalogue filters: a system's type, which patrol can carry a system, its size and its price in pounds.

import { describe, expect, it } from 'vitest';
import { MOUNTS, ON_FOOT, PATROL_TYPES, STRUCTURES, TOOLBAR, carriesMount, escortCarries } from '../src/sim/config/index.js';
import { GBP_PER_USD } from '../src/sim/economy.js';
import { CARRIERS, NO_FILTER, PRICE_BANDS, TYPES, carriedBy, chosen, filterSystems, isFiltered, matches, toggle } from '../src/ui/account/pack-filter.js';

const ALL = TOOLBAR.flatMap((g) => g.classes);
const only = (change) => filterSystems(ALL, { ...NO_FILTER, ...change });

describe('pack filters', () => {
  it('lets everything through with no filter', () => {
    expect(isFiltered(NO_FILTER)).toBe(false);
    expect(filterSystems(ALL, NO_FILTER)).toEqual(ALL);
  });

  it('offers the two patrols a pack can field and a fixed mount', () => {
    expect(CARRIERS.map((c) => c.id)).toEqual(['dismounted', 'mounted', 'fixed']);
    expect(CARRIERS[0].name).toBe('Dismounted patrol');
  });

  it('gives a dismounted patrol the soldiers’ hand-held kit and what a THeMIS takes', () => {
    const got = only({ carrier: 'dismounted' });
    for (const id of ON_FOOT.foot.takes) expect(got).toContain(id);
    for (const id of got) expect(ON_FOOT.foot.takes.includes(id) || carriesMount('themis', id)).toBe(true); // a position on the THeMIS (shared/vehicle-mounts.json)
    expect(got).toEqual(ALL.filter((id) => PATROL_TYPES.dismounted.takes.some((c) => escortCarries(c, id))));
    expect(got).toContain('rf_s'); // light, on a THeMIS
    expect(carriedBy('radar_a800', 'dismounted')).toBe(false);
  });

  it('gives a mounted patrol everything its vehicles take, and no soldier’s gun', () => {
    const got = only({ carrier: 'mounted' });
    expect(got).toEqual(ALL.filter((id) => Object.hasOwn(MOUNTS, id) && !['gun_shotgun', 'gun_droneround'].includes(id)));
    expect(carriedBy('radar_giraffe', 'mounted')).toBe(true);
    expect(carriedBy('gun_shotgun', 'mounted')).toBe(false); // fired on foot
    expect(carriedBy('rf_chuyka', 'mounted')).toBe(true); // light enough for any vehicle
  });

  it('counts as fixed only what nothing can carry', () => {
    const fixed = only({ carrier: 'fixed' });
    expect(fixed).toContain('laser'); // radars now have vehicle positions; a laser has none
    expect(fixed).not.toContain('rf_chuyka');
    for (const id of fixed) expect(CARRIERS.filter((c) => c.id !== 'fixed').some((c) => carriedBy(id, c.id))).toBe(false);
    // every system rides with a patrol or is fixed
    for (const id of ALL) expect(CARRIERS.some((c) => carriedBy(id, c.id))).toBe(true);
  });

  it('filters by any of the chosen types, as the catalogue groups them', () => {
    expect(TYPES.map((t) => t.id)).toEqual(TOOLBAR.map((g) => g.kind));
    expect(TYPES.find((t) => t.id === 'rf').name).toBe('RF detector');
    const group = (kind) => TOOLBAR.find((g) => g.kind === kind).classes;
    expect(only({ types: ['rf'] })).toEqual(group('rf'));
    expect(only({ types: ['rf', 'jammer'] })).toEqual([...group('rf'), ...group('jammer')]);
    expect(only({ types: ['gun'] })).toContain('missile_paladin'); // listed with the guns
    expect(only({ types: ['rf'], carrier: 'dismounted', bands: ['u10k'] })).toEqual(['rf_chuyka', 'rf_s']);
  });

  it('filters by any of the chosen sizes', () => {
    expect(only({ sizes: ['S'] }).every((id) => STRUCTURES[id].size === 'S')).toBe(true);
    const sm = only({ sizes: ['S', 'M'] });
    expect(sm.length).toBe(only({ sizes: ['S'] }).length + only({ sizes: ['M'] }).length);
    expect(sm).not.toContain('radar_giraffe');
  });

  it('bands prices in pounds, each from its min to short of its max', () => {
    const band = (id) => ({ ...NO_FILTER, bands: [id] });
    expect(matches('radar_s', band('u10k'), 1e4 / GBP_PER_USD - 1)).toBe(true); // £9,999.25
    expect(matches('radar_s', band('u10k'), 1e4 / GBP_PER_USD)).toBe(false); // £10,000 is the next band
    expect(matches('radar_s', band('10k'), 1e4 / GBP_PER_USD)).toBe(true);
    expect(matches('radar_s', band('1m'), 2e6)).toBe(true); // $2M is £1.5M
    // the bands cover every price once
    for (const id of ALL) {
      const gbp = STRUCTURES[id].cost * GBP_PER_USD;
      expect(PRICE_BANDS.filter((b) => gbp >= b.min && gbp < b.max)).toHaveLength(1);
    }
    expect(only({ bands: ['u10k', '10k'] }).length).toBe(only({ bands: ['u10k'] }).length + only({ bands: ['10k'] }).length);
  });

  it('uses the price it is given, so a line’s settings count', () => {
    const f = { ...NO_FILTER, bands: ['1m'] };
    expect(filterSystems(['rf_chuyka'], f)).toEqual([]);
    expect(filterSystems(['rf_chuyka'], f, () => 5e6)).toEqual(['rf_chuyka']);
  });

  it('combines carrier, size and price', () => {
    const got = only({ carrier: 'mounted', sizes: ['M'], bands: ['250k'] });
    expect(got.length).toBeGreaterThan(0);
    for (const id of got) {
      expect(carriedBy(id, 'mounted')).toBe(true);
      expect(STRUCTURES[id].size).toBe('M');
      expect(STRUCTURES[id].cost * GBP_PER_USD).toBeGreaterThanOrEqual(2.5e5);
    }
    expect(got).toContain('radar_a400');
  });

  it('turns one carrier on at a time, and sizes and bands on and off', () => {
    let f = toggle(NO_FILTER, 'carrier', 'dismounted');
    expect(f.carrier).toBe('dismounted');
    expect(toggle(f, 'carrier', 'mounted').carrier).toBe('mounted');
    expect(toggle(f, 'carrier', 'dismounted').carrier).toBe(null);
    f = toggle(toggle(f, 'sizes', 'S'), 'sizes', 'M');
    expect(f.sizes).toEqual(['S', 'M']);
    expect(toggle(f, 'sizes', 'S').sizes).toEqual(['M']);
    expect(isFiltered(toggle(NO_FILTER, 'bands', '1m'))).toBe(true);
    expect(toggle(NO_FILTER, 'types', 'rf').types).toEqual(['rf']);
    expect(chosen(NO_FILTER)).toBe(0);
    expect(chosen({ types: ['rf', 'gun'], carrier: 'mounted', sizes: ['S'], bands: [] })).toBe(4);
    expect(NO_FILTER).toEqual({ types: [], carrier: null, sizes: [], bands: [] }); // not changed in place
  });
});
