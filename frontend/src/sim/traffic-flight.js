import { Vector3 } from 'three';
import { TRAFFIC_TYPES } from './config/crewed.js';
import { u, clamp, groundM } from './units.js';
import { terrainState } from './terrain.js';

const clearance = 20; // route-safety assumption, not a real flight rule
function routeHeight(route, x, z) {
  if (route.altitudeReference === 'agl') return groundM(x, z) + route.altitudeM;
  // Real map heights are relative to the local datum; generated ground assumes MSL zero.
  return route.altitudeM - (terrainState.data.geo?.H0 ?? 0);
}

export function spawnTraffic(w, route, type, flightId, time, uid) {
  const def = TRAFFIC_TYPES[type], [east, north] = route.waypoints[0], [endEast, endNorth] = route.waypoints[1];
  const pos = new Vector3(u(east), 0, u(-north));
  pos.y = u(routeHeight(route, pos.x, pos.z));
  if (pos.y < u(groundM(pos.x, pos.z) + clearance)) return null;
  const heading = Math.atan2(endEast - east, -(endNorth - north));
  const d = { uid, type, def, pos, launch: pos.clone(), hp: def.hp, evade: def.evade,
    jamResist: 1, jamT: 0, detected: false, dead: false, heading, bank: 0,
    vel: new Vector3(Math.sin(heading), 0, Math.cos(heading)).multiplyScalar(u(def.speed)),
    track: null, neutral: true, allegiance: route.allegiance, mode: 'transit', nav: 0, videoJammed: false,
    traffic: { routeId: route.id, category: route.mission, clearance: route.clearance,
      flightId, altitudeReference: route.altitudeReference },
    flight: { route, waypoint: 1, startedAt: time, previousDistance: Infinity },
  };
  w.drones.push(d);
  w.rec.event('traffic-enter', `${def.name}: ${route.mission} transit`, uid);
  w.emit('trafficEntered', d);
  return d;
}

// Smooth heading changes at route corners. Reaching the final waypoint removes
// the aircraft; traffic never dives onto the defended site or changes attack waves.
export function moveTraffic(w, d, dt) {
  const flight = d.flight, route = flight.route;
  const [east, north] = route.waypoints[flight.waypoint];
  const dx = u(east) - d.pos.x, dz = u(-north) - d.pos.z, distance = Math.hypot(dx, dz);
  const last = flight.waypoint === route.waypoints.length - 1;
  const advance = last ? Math.max(u(20), u(d.def.speed) * dt * 1.5) : u(d.def.speed / Math.max(d.def.turnRate, .01));
  if (distance <= advance || (last && distance > flight.previousDistance && flight.previousDistance < u(100))) {
    if (last) { w.rec.event('traffic-exit', `${d.def.name} left its route`, d.uid); return false; }
    flight.waypoint++; flight.previousDistance = Infinity;
    return moveTraffic(w, d, dt);
  }
  flight.previousDistance = distance;
  const desired = Math.atan2(dx, dz), angle = Math.atan2(Math.sin(desired - d.heading), Math.cos(desired - d.heading));
  const turn = clamp(angle, -d.def.turnRate * dt, d.def.turnRate * dt);
  d.heading += turn;
  const spd = u(d.def.speed) * dt;
  d.pos.x += Math.sin(d.heading) * spd; d.pos.z += Math.cos(d.heading) * spd;
  const want = routeHeight(route, d.pos.x, d.pos.z);
  d.pos.y += clamp(u(want) - d.pos.y, -u(d.def.climbRate) * dt, u(d.def.climbRate) * dt);
  d.bank += ((dt ? -turn / dt * .6 : 0) - d.bank) * Math.min(1, dt * 2);
  if (d.pos.y < u(groundM(d.pos.x, d.pos.z) + clearance) || w.state.time - flight.startedAt > 7200
    || Math.max(Math.abs(d.pos.x), Math.abs(d.pos.z)) > u(120000)) {
    w.rec.event('traffic-exit', `${d.def.name}: route ended for terrain clearance or lifetime limit`, d.uid);
    return false;
  }
  return true;
}

export function trafficIncident(w, d, by) {
  const bird = d.def.kind === 'Bird', friendly = d.allegiance === 'friendly';
  const counter = bird ? 'birdsDown' : friendly ? 'friendlyDown' : 'neutralsDown';
  w.state[counter] = (w.state[counter] ?? 0) + 1;
  const text = `${d.def.name} brought down by ${by}: ${bird ? 'wasted shot' : friendly ? 'friendly aircraft loss' : 'civilian aircraft loss'}, no hostile kill credited`;
  w.rec.event('traffic-hit', text, d.uid);
  w.net.raiseAlert(bird ? 'warning' : 'critical', text, d.pos, bird ? 'DISCRETE_PRIORITY_MEDIUM' : 'DISCRETE_PRIORITY_HIGH');
  w.emit('toast', text); w.emit('trafficIncident', { uid: d.uid, category: d.traffic.category, allegiance: d.allegiance });
}
