// Drones launched on demand, for the demo's dev tools: at once or on a timetable, from a given direction or a random one. They are
// queued in simulation time, so pause and speed apply, and devLaunch is a logged command, so a run that used it still replays.

import { DRONES } from './config/index.js';
import { rand } from './rng.js';
import { spawnDrone } from './drones.js';

export const DEV_MAX = 200; // drones in one call

// plan: [{ type, t: seconds from now, bearing: a scene angle in radians, or null for a random direction }]. Returns why not, or null.
export function devLaunch(w, plan) {
  const { state } = w;
  if (!state.started || state.over) return 'Open a map first';
  if (!Array.isArray(plan)) return 'Nothing to launch';
  for (const p of plan.slice(0, DEV_MAX)) {
    if (!Object.hasOwn(DRONES, p?.type)) continue;
    const bearing = Number.isFinite(p.bearing) ? p.bearing : rand() * Math.PI * 2;
    state.devQueue.push({ t: state.devTime + Math.max(0, Number(p.t) || 0), type: p.type, bearing, jitter: 0, dist: rand(), altFrac: rand() });
  }
  state.devQueue.sort((a, b) => a.t - b.t);
  return null;
}

export function updateDevLaunches(w, dt) {
  const { state } = w;
  if (!state.devQueue?.length) { state.devTime = 0; return; } // a world made without the dev tools has no queue
  state.devTime += dt;
  while (state.devQueue.length && state.devQueue[0].t <= state.devTime) { const q = state.devQueue.shift(); spawnDrone(w, q.type, q.bearing, q); }
}
