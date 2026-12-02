import { TRAFFIC_TYPES } from './config/crewed.js';

// All rates, caps, corridor layouts and heights here are authored scenario
// choices. They are not estimates of traffic over a real conflict.
const RATES = { sparse: 2, typical: 8, busy: 24 };
const route = (id, types, ratePerHour, maxActive, altitudeM, altitudeReference, waypoints, mission = 'civilian', closed = []) => ({
  id, types, ratePerHour, maxActive, altitudeM, altitudeReference, waypoints, mission, closed,
  allegiance: mission === 'military' ? 'friendly' : 'neutral', clearance: mission !== 'bird',
});

export function trafficRoutes(config, radius = 35000) {
  const r = Math.max(500, radius * .96), westEast = [[-r, r * .22], [r, r * .22]];
  const southNorth = [[r * -.18, -r], [r * -.18, r]];
  const out = config.profile === 'custom' ? config.routes.map(r => ({ ...r })) : [];
  const rate = RATES[config.intensity] * (config.profile === 'grey-zone' ? .25 : 1);
  if (['civilian', 'grey-zone'].includes(config.profile)) {
    const closed = config.profile === 'grey-zone' ? [[900, 1800]] : [];
    out.push(route('builtin:airliner', ['boeing747'], rate * .65, 2, 10500, 'msl', westEast, 'civilian', closed));
    out.push(route('builtin:helicopter', ['dauphin'], rate * .35, 2, 350, 'agl', southNorth, 'civilian', closed));
  }
  if (config.exceptions && config.profile === 'wartime') out.push(route('builtin:emergency', ['dauphin'], .5, 1, 450, 'agl', southNorth, 'emergency'));
  for (const type of config.military) {
    const helicopter = TRAFFIC_TYPES[type].model === 'heli';
    out.push(route(`builtin:military-${type}`, [type], 1, 1, helicopter ? 300 : 8000, helicopter ? 'agl' : 'msl', westEast, 'military'));
  }
  if (config.birds) out.push(route('builtin:birds', ['bird'], 6, 4, 80, 'agl', [[-r, -r * .12], [r, -r * .12]], 'bird'));
  return out;
}

export const routeClosed = (route, time) => route.closed.some(([start, end]) => time >= start && time < end);

export function trafficEstimate(config, durationSeconds = 1800, radius = 35000) {
  const routes = trafficRoutes(config, radius);
  const horizon = Math.max(0, Math.min(86400, durationSeconds));
  return routes.reduce((sum, r) => {
    const intervals = r.closed.map(([a, b]) => [Math.max(0, a), Math.min(horizon, b)])
      .filter(([a, b]) => b > a).sort((a, b) => a[0] - b[0]);
    let closed = 0, end = 0;
    for (const [a, b] of intervals) { closed += Math.max(0, b - Math.max(a, end)); end = Math.max(end, b); }
    const n = r.ratePerHour * (horizon - closed) / 3600;
    sum[r.mission === 'bird' ? 'birds' : r.mission === 'military' ? 'military' : 'civilian'] += n;
    return sum;
  }, { civilian: 0, military: 0, birds: 0 });
}
