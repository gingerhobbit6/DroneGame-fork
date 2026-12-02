import { hashSeed, mulberry32 } from './rng.js';
import { cleanTraffic, trafficProblem, trafficIsOff, TRAFFIC_LIMIT } from './config/traffic.js';
import { TRAFFIC_TYPES } from './config/crewed.js';
import { WORLD } from './config/world.js';
import { trafficRoutes, routeClosed } from './traffic-routes.js';
import { spawnTraffic } from './traffic-flight.js';
import { terrainState } from './terrain.js';
import { designLocked } from './lock.js';
import { removeDrone } from './drones.js';

const delay = (rng, rate) => Math.max(1, -Math.log(Math.max(1e-12, 1 - rng())) * 3600 / rate);

export function resetTraffic(w) { w.traffic = null; w.trafficUid = 0; }

export function setTraffic(w, value) {
  if (designLocked(w)) return 'Airspace is locked once the first wave starts';
  const problem = trafficProblem(value);
  if (problem) return problem;
  for (const d of [...w.drones]) if (d.traffic) removeDrone(w, d);
  w.state.traffic = cleanTraffic(value); resetTraffic(w);
  return null;
}

function schedule(w) {
  const routes = trafficRoutes(w.state.traffic, terrainState.data.R);
  return routes.map(route => {
    const rng = mulberry32(hashSeed(`${w.state.seed}:air-route:${route.id}`));
    return { route, rng, next: w.state.time + (route.ratePerHour ? delay(rng, route.ratePerHour) : Infinity), sequence: 0 };
  });
}

// Each route owns an independent stream. A bird, a missed/capped arrival or a
// combat random draw cannot shift the scheduled arrivals on another route.
export function updateTraffic(w) {
  if (!w.state.started || w.state.over || trafficIsOff(w.state.traffic)) return;
  w.traffic ??= schedule(w);
  for (const item of w.traffic) {
    const { route, rng } = item;
    while (item.next <= w.state.time) {
      const at = item.next, sequence = ++item.sequence;
      const type = route.types[Math.floor(rng() * route.types.length)];
      item.next += delay(rng, route.ratePerHour);
      const traffic = w.drones.filter(d => d.traffic && !d.dead);
      // Cancel an arrival instead of queueing it. Closed routes never release a backlog.
      if (routeClosed(route, at) || routeClosed(route, w.state.time) || traffic.length >= TRAFFIC_LIMIT
        || traffic.filter(d => d.traffic.routeId === route.id).length >= route.maxActive) continue;
      spawnTraffic(w, route, type, `${route.id}:${sequence}`, at, -(++w.trafficUid));
    }
  }
}

// An explicit preview, restricted to preparation/sandbox. It is logged like any
// other command, creates a real sensor-detectable transit and does not alter rates.
export function previewTraffic(w, type) {
  if (!w.state.started || designLocked(w)) return 'Preview aircraft before the first wave or in the sandbox';
  if (!Object.hasOwn(TRAFFIC_TYPES, type)) return 'Choose an aircraft from the catalogue';
  if (w.drones.filter(d => d.traffic).length >= TRAFFIC_LIMIT) return 'The air-traffic limit has been reached';
  const def = TRAFFIC_TYPES[type], c = w.state.zoneCentre, m = WORLD.metresPerUnit;
  const civil = type === 'boeing747' || type === 'dauphin', bird = type === 'bird';
  const route = { id: 'preview', types: [type], ratePerHour: 0, maxActive: 8,
    altitudeM: type === 'boeing747' ? 10000 : def.model === 'plane' ? 1500 : bird ? 80 : 200,
    altitudeReference: type === 'boeing747' ? 'msl' : 'agl',
    waypoints: [[c.x * m - 1800, -c.z * m], [c.x * m + 1800, -c.z * m]], closed: [],
    allegiance: civil || bird ? 'neutral' : 'friendly', mission: bird ? 'bird' : civil ? 'civilian' : 'military', clearance: !bird };
  const uid = -(++w.trafficUid);
  const d = spawnTraffic(w, route, type, `preview:${-uid}`, w.state.time, uid);
  if (!d) return 'That preview route cannot clear this terrain';
  w.emit('trafficPreview', d);
  w.emit('toast', `${def.name} transit added. Use the truth overlay to inspect it.`);
  return null;
}
