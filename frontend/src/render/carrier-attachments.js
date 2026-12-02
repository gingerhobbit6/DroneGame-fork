import { SYSTEM_UNIT_M } from '../sim/config/index.js';

// Visual contact points on the bundled Blender decks, in metres after the
// runtime carrier's grounding/centring. These are artwork measurements, not
// vehicle specifications or mounting-slot capacities. The GLBs remain unchanged.
const attachments = {
  patria: [0, 2.4928324, -1.32], boxer: [0, 2.3799258, -1.87],
  mansv: [0, 1.5157835, -1.10], lorry: [0, 3.5000002, -1.10],
  hilux: [0, .8143415, -1.65], landrover: [0, .8277665, -1.232],
  jackal: [0, 1.2365527, -1.65], foxhound: [0, 2.2982342, -.88],
  van: [0, 2.7303518, -.88], mule: [0, .5093268, 0],
};
Object.values(attachments).forEach(Object.freeze);
export const CARRIER_ATTACHMENTS = Object.freeze(Object.assign(Object.create(null), attachments));

export function alignCarrierSupport(parts, point) {
  const [x, y, z] = point.map(value => value / SYSTEM_UNIT_M);
  if (parts.riser.children.length) {
    // Keep the configured top and its existing zoom compression. Only the pole's
    // lower end changes when the detailed hull replaces the procedural carrier.
    parts.riser.position.set(x, y, z);
    parts.riser.scale.y = Math.max(0, parts.head.position.y - y);
  } else parts.head.position.y = y;
  parts.head.position.x = x; parts.head.position.z = z;
}
