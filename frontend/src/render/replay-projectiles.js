import { ConeGeometry, Group, Mesh, MeshBasicMaterial, Vector3 } from 'three';
import { STRUCTURES, SYSTEM_UNIT_M } from '../sim/config/index.js';
import { PROJECTILE_MODEL_IDS } from '../asset-preview/catalogue-projectiles.js';
import { createModelVisual } from './model-visual.js';
import { replayMotion } from './replay-motion.js';
import { drawnUnit } from './system-parts.js';
import { view } from './view.js';

// Matches the live head-marker budget. A recording never creates an unbounded
// number of detailed models while scrubbing through a long or heavy battle.
export const MAX_REPLAY_PROJECTILES = 256;

export function createReplayProjectiles(parent, assets) {
  const objects = new Map(), direction = new Vector3();
  const geometry = new ConeGeometry(.35, 1.8, 8).rotateX(Math.PI / 2);
  const material = new MeshBasicMaterial({ color: 0xffffff });
  function drop(key, object) {
    object.detail.dispose(); parent.remove(object.group); objects.delete(key);
  }
  return {
    show(rounds, camera, time) {
      const seen = new Set();
      for (const [index, round] of rounds.slice(0, MAX_REPLAY_PROJECTILES).entries()) {
        const key = round.uid ?? `legacy:${index}`;
        seen.add(key);
        let object = objects.get(key);
        if (!object) {
          const group = new Group(), fallback = new Mesh(geometry, material);
          group.name = `replay-projectile:${key}`; group.add(fallback); parent.add(group);
          object = { group, fallback, detail: createModelVisual(group, assets) };
          objects.set(key, object);
        }
        object.group.position.set(round.x, round.y, round.z);
        direction.set(round.vx ?? 0, round.vy ?? 0, round.vz ?? 0);
        if (direction.lengthSq() > 0) object.group.lookAt(direction.add(object.group.position));
        else object.group.rotation.set(0, 0, 0); // legacy position-only records
        const unit = drawnUnit(view.eye ? camera.position.distanceTo(object.group.position) : undefined);
        object.fallback.scale.setScalar(unit * (STRUCTURES[round.type]?.kind === 'interceptor' ? .6 : 1));
        const handle = object.detail.sync({ id: PROJECTILE_MODEL_IDS[round.type], position: object.group.position,
          camera, scale: unit / SYSTEM_UNIT_M, enabled: true, seconds: 0 });
        object.fallback.visible = !handle;
        if (handle) { handle.root.scale.setScalar(unit / SYSTEM_UNIT_M); replayMotion(handle, time); }
      }
      for (const [key, object] of objects) if (!seen.has(key)) drop(key, object);
    },
    hide() { for (const object of objects.values()) object.detail.release(); },
    clear() { for (const [key, object] of objects) drop(key, object); },
    dispose() { this.clear(); geometry.dispose(); material.dispose(); },
  };
}
