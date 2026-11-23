import { Group, Vector3 } from 'three';
import { WORLD } from '../sim/config/index.js';
import { airframeDef } from '../sim/config/crewed.js';
import { view } from './view.js';
import { drawScale } from './drone-models.js';
import { droneTemplate } from './models.js';
import { createModelVisual } from './model-visual.js';
import { replayMotion } from './replay-motion.js';
import { hexCss, setStyle } from './labels.js';
import { asSymbol, droneTagHeight, styleDrone, symbolSprite } from './symbols.js';

export function createReplayAircraft(parent, labels, assets) {
  const objects = new Map(), at = new Vector3();
  function drop(uid, object) {
    object.detail.dispose(); parent.remove(object.group); object.label.remove();
    for (const sprite of [object.symbol]) {
      sprite.material.dispose(); sprite.geometry.dispose();
    }
    objects.delete(uid); // procedural models share the live templates' resources
  }
  function make(drone, def) {
    const group = new Group(), model = droneTemplate(drone.type, false).clone();
    const symbol = symbolSprite('hostile:uav', 16);
    group.name = `replay-aircraft:${drone.u}`;
    group.add(model, symbol); parent.add(group);
    const object = { type: drone.type, group, model, symbol,
      detail: createModelVisual(group, assets), label: labels.make(def.label, hexCss(def.color), 'dlabel') };
    objects.set(drone.u, object);
    return object;
  }
  return {
    show(drones, camera, time) {
      const seen = new Set();
      for (const drone of drones) {
        const def = airframeDef(drone.type);
        if (!def) continue; // an obsolete type in an older recording remains readable
        seen.add(drone.u);
        let object = objects.get(drone.u);
        if (object && object.type !== drone.type) { drop(drone.u, object); object = null; }
        object ??= make(drone, def);
        at.set(drone.x, drone.y, drone.z);
        const distance = camera.position.distanceTo(at);
        const scale = drawScale(def, view.eye ? distance : view.zoom), symbol = asSymbol(scale * WORLD.metresPerUnit);
        object.group.visible = view.truth; object.group.position.copy(at);
        object.group.rotation.y = drone.ry; object.group.scale.setScalar(scale);
        object.model.rotation.z = drone.bank ?? 0;
        styleDrone(object, def, drone.tracked, symbol, scale, drone.allegiance);
        const handle = object.detail.sync({ id: drone.type, position: at, camera, scale,
          enabled: view.truth && !symbol, seconds: 0,
          selected: view.drone?.uid === drone.u });
        if (handle) {
          object.model.visible = false;
          handle.root.rotation.z = drone.bank ?? 0;
          replayMotion(handle, time);
        }
        labels.place(object.label, drone.x, drone.y + Math.max(droneTagHeight(def, symbol, scale, distance), .004 * view.zoom),
          drone.z, view.truth && view.labels);
        setStyle(object.label, 'opacity', drone.tracked ? '1' : '0.5');
      }
      for (const [uid, object] of objects) if (!seen.has(uid)) drop(uid, object);
    },
    hide() { for (const object of objects.values()) { object.detail.release(); object.label.style.display = 'none'; } },
    clear() { for (const [uid, object] of objects) drop(uid, object); },
  };
}
