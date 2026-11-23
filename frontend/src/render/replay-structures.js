import { Group, Vector3 } from 'three';
import { STRUCTURES } from '../sim/config/index.js';
import { createStructureModel } from './structure-model.js';
import { replayMotion } from './replay-motion.js';
import { labelLift } from './structure-view.js';
import { TRUE_UNIT, drawnUnit } from './system-parts.js';
import { asSymbol, symbolScale, symbolSprite } from './symbols.js';
import { hexCss, setText } from './labels.js';
import { view } from './view.js';
import { carrierViews, structureAnchor } from './carrier-views.js';

// Own views survive a live vehicle's removal and use recorded transforms. The
// legacy path can still inspect old position-less snapshots of surviving units.
export function createReplayStructures(parent, labels, assets) {
  const objects = new Map();
  function drop(id, object) {
    object.model.dispose(); object.label.remove(); parent.remove(object.holder);
    object.symbol.material.dispose(); object.symbol.geometry.dispose(); objects.delete(id);
  }
  return {
    show(records, live, camera, time) {
      const seen = new Set(), states = [];
      const candidates = records.flatMap(record => {
        const original = live.find(s => s.nodeId === record.id);
        const baseline = STRUCTURES[record.visual?.id] ?? original?.def;
        if (!baseline) return [];
        return [{ ...record, nodeId: record.id, def: { ...baseline, ...(record.visual ?? {}) }, original }];
      });
      const carriers = carrierViews(candidates, view.eye);
      for (const candidate of candidates) {
        const { original, def, ...record } = candidate;
        const recorded = [record.x, record.y, record.z].every(Number.isFinite);
        if (!recorded && !original) continue;
        const pos = recorded ? new Vector3(record.x, record.y, record.z) : original.pos.clone();
        const s = { ...record, nodeId: record.id, def, pos,
          point: Number.isFinite(record.pointAz) ? { az: record.pointAz } : null };
        const key = JSON.stringify(record.visual ?? { id: def.id, vehicle: def.vehicle, mount: def.mount });
        seen.add(record.id);
        let object = objects.get(record.id);
        if (object && object.key !== key) { drop(record.id, object); object = null; }
        if (!object) {
          const holder = new Group(), model = createStructureModel(def, assets);
          const symbol = symbolSprite(`friend:${def.kind}`, 15); symbol.position.y = .5;
          holder.name = `replay-structure:${record.id}`; holder.add(model.group, symbol); parent.add(holder);
          object = { key, holder, model, symbol, label: labels.make('', hexCss(def.color), 'slabel') };
          objects.set(record.id, object);
        }
        const unit = drawnUnit(), symbols = asSymbol(unit / TRUE_UNIT);
        const { renderHull, hidden } = carriers.get(candidate);
        object.holder.position.copy(pos);
        object.model.sync({ s, camera, unit, real: 0, renderHull,
          visible: !symbols && !hidden, selected: false });
        for (const handle of object.model.handles) replayMotion(handle, time, record.wheelTravelMetres ?? 0);
        if (object.model.parts.spin) object.model.parts.spin.rotation.y = time * 2.2 % (Math.PI * 2);
        if (s.target != null) {
          const beamOrigin = new Vector3();
          if (object.model.emitterPosition(beamOrigin)) s.beamOrigin = beamOrigin;
        }
        object.symbol.visible = symbols && renderHull; object.symbol.scale.setScalar(symbolScale());
        setText(object.label, `${record.short ?? original?.short ?? def.short} · ${record.mode}${record.trackShort ? ' ▸ ' + record.trackShort : ''}`);
        const anchor = structureAnchor(s);
        labels.place(object.label, anchor.x, pos.y + labelLift(def), anchor.z, view.labels);
        states.push(s);
      }
      for (const [id, object] of objects) if (!seen.has(id)) drop(id, object);
      return states;
    },
    hide() { for (const object of objects.values()) object.label.style.display = 'none'; },
    clear() { for (const [id, object] of objects) drop(id, object); },
  };
}
