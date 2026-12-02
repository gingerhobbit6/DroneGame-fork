// Map packs from outside Great Britain and Estonia are on UTM, with the zone folded into the easting (grids.js).

import { describe, expect, it } from 'vitest';
import { gridFor, gridRef, isEstonian, isUtm, onGrid, toLatLon, toUtmGrid, utmZoneOf } from '../src/sim/grids.js';
import { parseWorldId, worldId } from '../src/sim/world-pack.js';

const IVANPAH = { lat: 35.557, lon: -115.468 }; // the Mojave, in zone 11

describe('UTM positions', () => {
  it('carry their zone in the easting, and come back to the same place', () => {
    const { e, n } = toUtmGrid(11)(IVANPAH.lat, IVANPAH.lon);
    expect(isUtm(e)).toBe(true);
    expect(utmZoneOf(e)).toBe(11);
    expect(onGrid(e, n)).toBe(true);
    const back = toLatLon(e, n);
    expect(back.lat).toBeCloseTo(IVANPAH.lat, 6);
    expect(back.lon).toBeCloseTo(IVANPAH.lon, 6);
  });

  it('are never taken for Estonian or British ones, however far north', () => {
    const { e, n } = toUtmGrid(35)(64.5, 25.5); // Finland: a northing in Estonia's range
    expect(n).toBeGreaterThan(6000000);
    expect(isEstonian(n, e)).toBe(false);
    expect(isEstonian(6500000, 650000)).toBe(true); // an Estonian one still is
    expect(isUtm(484000)).toBe(false);
  });

  it('read out as MGRS, and keep their zone a little past its edge', () => {
    const { e, n } = toUtmGrid(11)(IVANPAH.lat, IVANPAH.lon);
    expect(gridRef(e, n)).toMatch(/^11S [A-Z]{2} \d{3} \d{3}$/);
    const past = gridFor(n, e)(IVANPAH.lat, -113.9); // just into zone 12, on zone 11's grid
    expect(utmZoneOf(past.e)).toBe(11);
  });

  it('make a world id the game can read back', () => {
    const { e, n } = toUtmGrid(11)(IVANPAH.lat, IVANPAH.lon);
    const e0 = Math.round(e / 20) * 20, n0 = Math.round(n / 20) * 20;
    expect(parseWorldId(worldId('a'.repeat(32), e0, n0))).toEqual({ hash: 'a'.repeat(32), e0, n0 });
  });
});
