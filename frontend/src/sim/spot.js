// Where a system can stand: the checks that depend only on the spot. Placing asks them of the spot clicked, and the placing preview
// of every square round the cursor.

import { BUILD, WORLD } from './config/index.js';
import { terrainState } from './terrain.js';
import { canRoof, hdist, u } from './units.js';
import { REACH_RULES, reachProblem, siteIsFree } from './attack-area.js';
import { inCorridor } from './route.js';
import { hostFor } from './sharing.js';

// Why nothing at all can stand on this ground, or null: off the map, in water, on a building or on ground too steep. A laydown made
// for other ground leaves out what fails this.
export function groundProblem(w, x, z) {
  const xm = x * WORLD.metresPerUnit, zm = z * WORLD.metresPerUnit;
  return reachProblem(w, x, z) || (terrainState.data.onBuilding(xm, zm) && 'There is a building here')
    || (terrainState.data.coverAt(xm, zm) === 4 && 'You cannot build in water') || (terrainState.data.slope(xm, zm) > 0.4 && 'The ground is too steep') || null;
}

// Why this system can't stand at this spot, or null. One that can be carried up (canRoof) may stand on a roof, but not in the metre
// kept clear of a wall, where it would be neither on the roof nor clear of the building.
export function spotProblem(w, x, z, def) {
  const xm = x * WORLD.metresPerUnit, zm = z * WORLD.metresPerUnit, data = terrainState.data;
  if (!siteIsFree(w) && !REACH_RULES.anywhere && Math.hypot(x, z) < u(BUILD.minDist)) return `Too close to the station (minimum ${BUILD.minDist} m)`;
  const far = reachProblem(w, x, z);
  if (far) return far;
  if (w.patrol && !inCorridor(w.patrol, x, z)) return 'With a patrol, systems stand inside its corridor';
  if (data.onBuilding(xm, zm)) {
    if (!canRoof(def)) return 'There is a building here. Only small and medium sensors and jammers can stand on a roof';
    if (!data.roofAt(xm, zm)) return 'Too close to a wall. Stand a metre clear of it, or on the roof';
  }
  if (data.coverAt(xm, zm) === 4) return 'You cannot build in water';
  if (data.slope(xm, zm) > 0.4) return 'The ground is too steep';
  if (w.structures.some((s) => hdist(s.pos, { x, z }) < u(BUILD.spacing)) && !hostFor(w, x, z, def)) return 'Too close to another structure';
  return null;
}
