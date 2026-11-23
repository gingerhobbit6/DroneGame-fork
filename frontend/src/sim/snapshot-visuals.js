// Record only the inputs needed to reconstruct an appearance, never a mutable
// full definition, URL, material or Three.js object from the live simulation.
const FIELDS = ['id', 'vehicle', 'carrierId', 'mountSlot', 'mount', 'modelScale', 'color', 'kind', 'size',
  'arc', 'panels', 'handheld', 'mobile', 'facing'];
const plain = value => typeof value === 'boolean'
  || typeof value === 'string' && value.length <= 80
  || typeof value === 'number' && Number.isFinite(value);

export function visualDefinition(def, previous) {
  const next = Object.fromEntries(FIELDS.filter(key => plain(def[key])).map(key => [key, def[key]]));
  const keys = Object.keys(next);
  return previous && keys.length === Object.keys(previous).length
    && keys.every(key => next[key] === previous[key]) ? previous : next;
}

export function trafficIdentity(drone) {
  if (!drone.traffic) return undefined;
  return Object.fromEntries(['routeId', 'category', 'clearance', 'flightId', 'altitudeReference']
    .filter(key => plain(drone.traffic[key])).map(key => [key, drone.traffic[key]]));
}

export function structureSnapshot(s, net, previous) {
  const track = s.task && net.tracks.get(s.task.trackId);
  const next = {
    id: s.nodeId, short: s.short, mode: s.mode,
    target: s.task?.drone?.uid ?? null, trackShort: track?.short ?? null,
    health: s.health, rounds: s.rounds, storage: s.storage, reload: s.reload, fired: s.fired,
    x: s.pos.x, y: s.pos.y, z: s.pos.z,
    heading: s.heading ?? 0, aim: s.aim ?? 0, pointAz: s.point?.az,
    wheelTravelMetres: s.wheelTravelMetres ?? 0,
    visual: visualDefinition(s.def, previous?.visual),
  };
  return previous && Object.keys(next).every(key => next[key] === previous[key]) ? previous : next;
}
