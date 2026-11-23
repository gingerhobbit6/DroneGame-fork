import { MILITARY_AIRCRAFT, TRAFFIC_TYPES } from './crewed.js';

export const TRAFFIC_PROFILES = {
  off: { label: 'Off', description: 'No ordinary civilian flights. Birds and selected military transits are separate.' },
  civilian: { label: 'Civilian', description: 'Open civilian corridors with occasional helicopters and high-altitude airliners.' },
  'grey-zone': { label: 'Grey zone', description: 'Reduced civilian traffic and an intermittent corridor closure.' },
  wartime: { label: 'Wartime', description: 'Ordinary civilian airspace is closed. Authorised emergency flights are optional.' },
  custom: { label: 'Custom', description: 'Use the routes and rates specified for this scenario.' },
};
export const TRAFFIC_INTENSITIES = { sparse: 'Sparse', typical: 'Typical', busy: 'Busy' };
export const trafficDefaults = () => ({ version: 1, profile: 'off', intensity: 'sparse', birds: false, military: [], exceptions: false, routes: [] });
export const TRAFFIC_LIMIT = 24;
export const MISTAKEN = .25; // illustrative edge-of-range classification error, not a measured sensor figure
const plain = v => !!v && typeof v === 'object' && !Array.isArray(v);
const finite = (v, low, high) => typeof v === 'number' && Number.isFinite(v) && v >= low && v <= high;
const keysOnly = (v, allowed) => Object.keys(v).every(k => allowed.includes(k));
const names = (v, allowed, max) => Array.isArray(v) && v.length <= max && new Set(v).size === v.length && v.every(id => allowed.includes(id));

export function routeProblem(r) {
  if (!plain(r) || !keysOnly(r, ['id', 'types', 'ratePerHour', 'maxActive', 'altitudeM', 'altitudeReference', 'waypoints', 'closed', 'allegiance', 'mission', 'clearance'])) return 'Invalid air route fields';
  if (typeof r.id !== 'string' || !/^[A-Za-z0-9_-]{1,32}$/.test(r.id)) return 'Give each air route a short unique ID';
  if (!names(r.types, Object.keys(TRAFFIC_TYPES), 8) || !r.types.length) return 'Choose a supported aircraft type';
  if (!finite(r.ratePerHour, 0, 60) || !Number.isInteger(r.maxActive) || !finite(r.maxActive, 1, 8)) return 'Air routes allow 0-60 flights/hour and 1-8 simultaneous flights';
  if (!finite(r.altitudeM, 20, 14000) || !['agl', 'msl'].includes(r.altitudeReference)) return 'Use a finite altitude from 20 to 14,000 metres with AGL or MSL';
  if (!Array.isArray(r.waypoints) || r.waypoints.length < 2 || r.waypoints.length > 16
    || !r.waypoints.every(p => Array.isArray(p) && p.length === 2 && p.every(v => finite(v, -100000, 100000)))) return 'Air routes need 2-16 finite metre coordinates';
  if (r.waypoints.some((p, i) => i && Math.hypot(p[0] - r.waypoints[i - 1][0], p[1] - r.waypoints[i - 1][1]) < 50)) return 'Separate consecutive air waypoints by at least 50 metres';
  if (!Array.isArray(r.closed ?? []) || (r.closed ?? []).length > 16
    || !(r.closed ?? []).every(p => Array.isArray(p) && p.length === 2 && p.every(v => finite(v, 0, 86400)) && p[1] > p[0])) return 'Closures need bounded start/end simulation seconds';
  if (!['neutral', 'friendly'].includes(r.allegiance) || !['civilian', 'military', 'emergency', 'bird'].includes(r.mission)) return 'Choose a route mission and allegiance';
  if (r.clearance !== undefined && typeof r.clearance !== 'boolean') return 'Clearance must be on or off';
  if (r.types.includes('boeing747') && (r.altitudeReference !== 'msl' || r.altitudeM < 6000)) return 'Airliners require an MSL cruise route at or above 6,000 metres';
  return null;
}

export function trafficProblem(value) {
  if (value == null || ['none', 'birds', 'busy'].includes(value)) return null;
  if (!plain(value) || !keysOnly(value, ['version', 'profile', 'intensity', 'birds', 'military', 'exceptions', 'routes'])) return 'Invalid air-traffic settings';
  const c = { ...trafficDefaults(), ...value };
  if (c.version !== 1 || !Object.hasOwn(TRAFFIC_PROFILES, c.profile) || !Object.hasOwn(TRAFFIC_INTENSITIES, c.intensity)) return 'Unknown airspace profile or intensity';
  if (typeof c.birds !== 'boolean' || typeof c.exceptions !== 'boolean' || !names(c.military, MILITARY_AIRCRAFT, 6)) return 'Invalid birds or military transit setting';
  if (!Array.isArray(c.routes) || c.routes.length > 8 || (c.profile !== 'custom' && c.routes.length)) return 'Custom airspace accepts at most eight routes';
  if (new Set(c.routes.map(r => r?.id)).size !== c.routes.length) return 'Air-route IDs must be unique';
  for (const route of c.routes) { const problem = routeProblem(route); if (problem) return problem; }
  return null;
}

export function cleanTraffic(value) {
  const c = trafficDefaults();
  if (value === 'birds') return { ...c, birds: true };
  if (value === 'busy') return { ...c, profile: 'civilian', intensity: 'busy', birds: true };
  if (value == null || value === 'none' || trafficProblem(value)) return c;
  return { ...c, ...value, military: [...(value.military ?? [])], routes: (value.routes ?? []).map(r => ({
    ...r, clearance: r.clearance ?? false, types: [...r.types], waypoints: r.waypoints.map(p => [...p]), closed: (r.closed ?? []).map(p => [...p]),
  })) };
}
export const trafficIsOff = c => !c || c.profile === 'off' && !c.birds && !c.military.length;
export const trafficEnabled = c => !trafficIsOff(c);
