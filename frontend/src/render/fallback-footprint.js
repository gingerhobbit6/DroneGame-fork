// Fork equipment without a metre-authored asset uses a bounded visual proxy on
// carriers. These radii are game clearance assumptions, not product dimensions.
import { MOUNTS, SYSTEM_UNIT_M } from '../sim/config/index.js';
import { payloadBounds } from './mounted-payload.js';

const RADIUS_M = { 1: .22, 2: .4, 3: .8 };

export function boundCarrierFallback(head, def) {
  if (!def.vehicle || def.vehicle === 'foot') return;
  const limit = RADIUS_M[MOUNTS[def.id]], bounds = payloadBounds(head);
  if (!limit || bounds.isEmpty()) return;
  const radius = Math.hypot(Math.max(Math.abs(bounds.min.x), Math.abs(bounds.max.x)),
    Math.max(Math.abs(bounds.min.z), Math.abs(bounds.max.z))) * SYSTEM_UNIT_M;
  if (radius > limit) head.scale.multiplyScalar(limit / radius);
}
