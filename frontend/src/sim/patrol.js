// Patrol routes and their independently tasked equipment. Named vehicle mounts
// and soldiers carrying hand-held systems share one deterministic formation.
import { COMMS, ESCORT_CARRIERS, MAX_ESCORTS, MAX_ESCORT_GAP, MAX_ESCORT_SIDE, MAX_FOOT_BEARERS,
  MAX_ON_FOOT, MAX_ON_VEHICLE, MOUNTS, ON_FOOT, PATROL, PATROL_TYPES, STRUCTURES, WORLD,
  escortCarries, mountLoadoutProblem, mountsOf, vehicleId } from './config/index.js';
import { SITE_POS, hereU, u } from './units.js';
import { buyTerminal, money } from './economy.js';
import { addStructure, removeStructure, wireFusion, wireNode } from './laydown.js';
import { nextPlatform } from './sharing.js';
import { designLocked } from './lock.js';
import { addGroup, cleanCount } from './people.js';
import { FORMATIONS, placeIn, soldierSpot } from './formation.js';
import { legEnds, pointAt, routeProblem, widthProblem } from './route.js';
import { cleanSettings, unitCost } from './unit-config.js';
import { cleanMounts, inventoryProblem, nextCarrierId } from './vehicle-loadouts.js';

export { MAX_WAYPOINTS, routeProblem } from './route.js';
const FOOT = PATROL.foot;
export const DEFAULT_PLAN = { width: 200, formation: 'file', type: 'mixed', spacing: FOOT.spacing };
const full = plan => ({ ...DEFAULT_PLAN, spacing: FOOT.spacing, ...plan });

// Validate before charging or replacing any equipment in the current column.
export function columnProblem(column, type = 'mixed') {
  if (!Array.isArray(column)) return 'Choose the vehicles for the patrol';
  const foot = column.filter(e => e?.vehicle === 'foot'), takes = PATROL_TYPES[type]?.takes;
  if (!takes) return 'Choose a dismounted or a mounted patrol';
  if (column.length - foot.length > MAX_ESCORTS) return `A patrol takes ${MAX_ESCORTS} vehicles at most`;
  if (foot.length > MAX_FOOT_BEARERS) return `${MAX_FOOT_BEARERS} soldiers at most can carry systems`;
  const placed = foot.filter(e => e.soldier != null).map(e => e.soldier);
  if (new Set(placed).size < placed.length) return 'Each soldier has one place in the list';
  for (const row of column) {
    const vehicle = vehicleId(row?.vehicle), carrier = Object.hasOwn(ESCORT_CARRIERS, vehicle ?? '') && ESCORT_CARRIERS[vehicle];
    if (!carrier) return 'Choose a vehicle for each place in the column';
    if (!takes.includes(vehicle)) return `A ${PATROL_TYPES[type].name.toLowerCase()} patrol does not take a ${carrier.name}`;
    if (row.mounts != null && (row.system != null || row.also != null)) return 'Choose either legacy systems or a mounting loadout';
    if (row.also != null && (!Array.isArray(row.also) || row.also.length > MAX_ON_VEHICLE - 1)) return `A vehicle carries ${MAX_ON_VEHICLE} systems at most`;
    const mounts = mountsOf(row);
    if (row.settings != null && (vehicle !== 'foot' || !Array.isArray(row.settings) || row.settings.length !== mounts.length
      || row.settings.some(value => !value || typeof value !== 'object' || Array.isArray(value)))) return 'Choose settings for each hand-held system';
    if (vehicle === 'foot') {
      if (row.mounts != null || !mounts.length || mounts.length > MAX_ON_FOOT) return `A soldier on foot carries ${MAX_ON_FOOT} systems at most`;
      if (row.soldier != null && !(Number.isInteger(row.soldier) && row.soldier >= 0 && row.soldier < cleanCount(FOOT.groupSize))) return 'Choose a soldier in the patrol';
      for (const { system } of mounts) if (!escortCarries(vehicle, system)) return `${carrier.name} cannot carry the ${STRUCTURES[system]?.name ?? 'system'}`;
    } else {
      if (row.soldier != null) return 'Only a soldier on foot has a formation place';
      for (const { system } of mounts) if (!escortCarries(vehicle, system)) {
        return MOUNTS[system] ? `${carrier.name} cannot carry the ${STRUCTURES[system]?.name ?? 'equipment'}`
          : `${STRUCTURES[system]?.name ?? 'That equipment'} cannot ride on a vehicle`;
      }
      const problem = mountLoadoutProblem(vehicle, mounts);
      if (problem) return problem;
    }
    if (!Number.isFinite(row.gap) || Math.abs(row.gap) > MAX_ESCORT_GAP) return `Keep each vehicle within ${MAX_ESCORT_GAP} m of the people`;
    if (row.side != null && !(Number.isFinite(row.side) && Math.abs(row.side) <= MAX_ESCORT_SIDE)) return `Keep each vehicle within ${MAX_ESCORT_SIDE} m to the side`;
  }
  return null;
}

function planProblem(plan) {
  const type = PATROL_TYPES[plan?.type];
  if (!type) return 'Choose a dismounted or a mounted patrol';
  if (!(Number.isFinite(plan.spacing) && plan.spacing >= type.spacing[0] && plan.spacing <= type.spacing[1])) return `Keep the spacing between ${type.spacing[0]} and ${type.spacing[1]} m`;
  return widthProblem(plan.width) || (Object.hasOwn(FORMATIONS, plan.formation) ? null : 'Choose a formation');
}

export function savedPatrolProblem(spec, terrain) {
  if (!spec.patrol) return null;
  const plan = full(spec.patrolPlan);
  return (spec.zone ? 'A saved deployment cannot combine a patrol and defended area' : null)
    || routeProblem(spec.patrol, terrain) || columnProblem(spec.patrolColumn ?? FOOT.column, plan.type) || planProblem(plan);
}

function placeAll(w) {
  const p = w.patrol, g = p.group, seen = new Set();
  const rides = p.type === 'mounted' ? p.escorts.filter(({ s }) => {
    if (!w.structures.includes(s) || !s.def.carrierId || seen.has(s.def.carrierId)) return false;
    seen.add(s.def.carrierId); return true;
  }) : [];
  const spot = i => rides.length ? { along: rides[i % rides.length].gap, across: rides[i % rides.length].side } : soldierSpot(p.formation, i, p.spacing);
  for (let i = 0; i < g.count; i++) {
    const { along, across } = spot(i), q = placeIn(p, along, across);
    g.spots[i * 2] = q.x; g.spots[i * 2 + 1] = q.z;
  }
  const lead = placeIn(p, 0, 0);
  g.x = lead.x; g.z = lead.z; g.y = hereU(lead.x, lead.z);
  w.peopleRev++;
  for (const { s, gap, side, soldier, k } of p.escorts) {
    if (!w.structures.includes(s)) continue;
    const at = soldier == null ? { along: gap, across: side } : soldierSpot(p.formation, soldier, p.spacing);
    const along = at.along + (soldier == null ? 0 : k * .8), q = placeIn(p, along, at.across);
    const tangent = pointAt(p, p.dist + p.dir * u(along));
    s.wheelTravelMetres = Number.isFinite(s.wheelTravelMetres)
      ? s.wheelTravelMetres + Math.hypot(q.x - s.pos.x, q.z - s.pos.z) * WORLD.metresPerUnit : 0;
    s.pos.set(q.x, hereU(q.x, q.z), q.z);
    s.heading = Math.atan2(tangent.dx * p.dir, tangent.dz * p.dir);
  }
  w.state.zoneCentre = lead;
}

const fittedIn = row => row.vehicle === 'foot'
  ? mountsOf(row).map(m => ({ ...m, settings: cleanSettings(m.system, { ...m.settings, mount: ON_FOOT.foot.mast }) }))
  : cleanMounts(vehicleId(row.vehicle), mountsOf(row));
export const patrolCost = (column, hasFusionStarlink) => column.flatMap(fittedIn).reduce((sum, m) => sum + unitCost(m.system, m.settings)
  + (STRUCTURES[m.system].networked !== false ? COMMS.starlink.cost : 0), 0) + (hasFusionStarlink ? 0 : COMMS.starlink.cost);

function startPatrol(w, route, column, plan) {
  const [x, z] = route[0];
  const escorts = column.flatMap((row, columnIndex) => {
    const { vehicle, gap, side, soldier } = row, foot = vehicle === 'foot';
    const carrierId = foot ? null : nextCarrierId(w), mounts = fittedIn(row);
    const platform = foot && mounts.length > 1 ? nextPlatform(w) : null;
    const lead = mounts.find(m => m.slot === 'primary') ?? mounts[0];
    return mounts.map((m, k) => {
      const saved = { settings: m.settings, ...(foot ? {} : { vehicle, carrierId, mountSlot: m.slot }) };
      const s = addStructure(w, m.system, x, z, saved);
      s.escort = true;
      if (foot) s.def.vehicle = 'foot';
      if (m !== lead) s.def.rider = true;
      if (platform != null) s.platform = platform;
      w.state.budget -= s.def.cost; w.ledger.capex += s.def.cost;
      if (s.def.networked !== false) wireNode(w, s, 'starlink');
      return { s, gap, side, soldier, k, columnIndex };
    });
  });
  wireFusion(w, 'starlink', true);
  const group = addGroup(w, x, z, cleanCount(FOOT.groupSize), 'open', 'military');
  group.patrol = true;
  w.patrol = {
    route, ends: legEnds(route), ...plan, dist: 0, dir: 1, phase: 'home', wait: 0, homeWave: 0, trips: 0,
    group, escorts, column, halted: false, fix: null,
  };
  placeAll(w);
}

export function clearPatrol(w) {
  const p = w.patrol;
  if (!p) return;
  for (const { s } of p.escorts) {
    if (!w.structures.includes(s)) continue;
    w.state.budget += s.def.cost; w.ledger.capex -= s.def.cost;
    if (s.uplink) buyTerminal(w, s.uplink, null);
    removeStructure(w, s);
  }
  const at = w.people.indexOf(p.group);
  if (at >= 0) w.people.splice(at, 1);
  w.peopleRev++; w.patrol = null; w.state.zoneCentre = SITE_POS;
}

export const planOf = p => ({ width: p.width, formation: p.formation, type: p.type, spacing: p.spacing });
const cleanColumn = column => column.map(row => ({
  vehicle: vehicleId(row.vehicle), ...(row.mounts ? { mounts: fittedIn(row) } : { system: row.system, ...(row.also?.length ? { also: [...row.also] } : {}) }),
  gap: row.gap, side: row.side ?? 0, ...(row.soldier != null ? { soldier: row.soldier } : {}),
  ...(row.vehicle === 'foot' && row.settings ? { settings: fittedIn(row).map(m => m.settings) } : {}),
}));

export function setPatrol(w, points, column = w.patrol?.column ?? FOOT.column, given = w.patrol ? planOf(w.patrol) : DEFAULT_PLAN) {
  const plan = full(given);
  if (designLocked(w)) return 'The patrol is locked once the first wave starts';
  const problem = points == null ? null : w.state.zone ? 'Clear the area to defend first: with a patrol, the patrol is what the enemy attacks' : routeProblem(points) || columnProblem(column, plan.type) || planProblem(plan);
  if (problem) return problem;
  if (points == null) { clearPatrol(w); return null; }
  const old = w.patrol?.escorts.map(e => e.s).filter(s => w.structures.includes(s)) ?? [];
  const stock = inventoryProblem(w, column.flatMap(row => mountsOf(row).map(m => m.system)), column.filter(row => row.vehicle !== 'foot').map(row => vehicleId(row.vehicle)), old);
  if (stock) return stock;
  const credit = old.reduce((sum, s) => sum + s.def.cost + (s.uplink ? COMMS[s.uplink].cost : 0), 0);
  const need = patrolCost(column, w.net.fusion.uplinks.has('starlink'));
  if (!w.state.packed && w.state.budget + credit < need) return `Not enough budget for the escort (${money(need)} needed, ${money(w.state.budget + credit)} available after replacing it)`;
  clearPatrol(w);
  startPatrol(w, points.map(([x, z]) => [x, z]), cleanColumn(column), plan);
  return null;
}

// Jammers work on the move; a weapon requiring a shot or dwell halts its crew.
export function updatePatrol(w, dt) {
  const p = w.patrol, { state } = w;
  if (!p || !(state.wave > 0 || state.sandbox)) return;
  p.halted = p.escorts.some(({ s }) => s.task && s.def.fire !== 'jam' && w.structures.includes(s));
  const total = p.ends.at(-1), { dist, dir } = p;
  if (p.phase === 'home' && (state.wave > p.homeWave || state.sandbox)) { p.phase = 'out'; p.dir = 1; w.rec.event('patrol', 'Patrol set out'); }
  if (p.phase === 'end') {
    p.wait -= dt;
    if (p.wait <= 0) { p.phase = 'back'; p.dir = -1; w.rec.event('patrol', 'Patrol heading back'); }
  } else if ((p.phase === 'out' || p.phase === 'back') && !p.halted) {
    const riding = p.type === 'mounted' && p.escorts.some(({ s }) => w.structures.includes(s));
    p.dist += p.dir * u(riding ? FOOT.driveSpeed : FOOT.walkSpeed) * dt;
    if (p.phase === 'out' && p.dist >= total) { p.dist = total; p.phase = 'end'; p.wait = FOOT.endDelay; w.rec.event('patrol', 'Patrol reached the end'); w.emit('toast', `Patrol at the end: back in ${Math.round(FOOT.endDelay)} s`); }
    if (p.phase === 'back' && p.dist <= 0) { p.dist = 0; p.phase = 'home'; p.homeWave = state.wave; p.trips++; w.rec.event('patrol', 'Patrol back at the start'); w.emit('toast', 'Patrol back at the start: it sets out again with the next wave'); }
  }
  if (p.dist !== dist || p.dir !== dir) placeAll(w);
}
