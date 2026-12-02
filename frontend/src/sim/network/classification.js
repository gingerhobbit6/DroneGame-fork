// Sensor naming for drones and traffic. Ground truth is consulted only by this
// measurement model; the fusion/tasking code receives its fallible reports.
import { rand } from '../rng.js';
import { MISTAKEN } from '../config/traffic.js';
import { IDENTIFY_PX, airframeConfidence, pixelsOn } from '../camera-model.js';
import { classifiesAt } from '../sensor-model.js';
import { LIBRARIES, libraryKnows } from '../rf-model.js';
import { clamp } from '../world.js';
import { round } from './core.js';

export function createClassification(ctx, random = rand) {
  function takenFor(s, d, range, reach, sure = false) {
    const truth = d.def.kind ?? 'UAV';
    if (sure || !ctx.confusion?.()) return { kind: truth, wrong: false };
    const minds = (s.minds ??= new WeakMap()), was = minds.get(d);
    if (!was || range < was.at * .6) minds.set(d, { at: range, wrong: random() < MISTAKEN * clamp(range / Math.max(reach, 1), 0, 1) });
    if (!minds.get(d).wrong) return { kind: truth, wrong: false };
    return { kind: truth !== 'UAV' ? 'UAV' : d.def.size >= 2 ? 'Aircraft' : 'Bird', wrong: true };
  }
  return function classification(s, d, range, reach) {
    const id = s.def.kind || s.def.id;
    const sub = (type, c, level, inner) => ({ type, confidence: round(c, 2), level, ...(inner ? { sub_class: [inner] } : {}) });
    if (!d) return [{ type: 'Unknown', confidence: .4 }];
    const notDrone = (kind, c, identified = false) => {
      const name = identified && d.def.kind === kind ? d.def.label : kind === 'Bird' ? 'Bird' : 'Aircraft';
      return kind === 'Bird' ? [{ type: 'Animal', confidence: round(c, 2), sub_class: [sub('Bird', c, 1, sub(name, c, 2))] }]
        : [{ type: 'Air Vehicle', confidence: .95, sub_class: [sub('Crewed aircraft', c, 1, sub(name, c, 2))] }];
    };
    const airframe = d.neutral ? d.def.seenAs : d.def.airframe;
    if (id === 'camera') {
      const px = pixelsOn(reach, range), named = airframeConfidence(px);
      const seen = named && takenFor(s, d, range, reach, px >= IDENTIFY_PX);
      if (seen && seen.kind !== 'UAV') return notDrone(seen.kind, seen.wrong ? named * .6 : named, px >= IDENTIFY_PX);
      const model = px >= IDENTIFY_PX && !d.neutral ? sub(d.def.label ?? d.def.name, .9, 3) : null;
      return [{ type: 'Air Vehicle', confidence: .95, sub_class: [sub('UAV', .9, 1, named ? sub(airframe, seen?.wrong ? named * .6 : named, 2, model) : null)] }];
    }
    if (id === 'acoustic') return [{ type: 'Air Vehicle', confidence: .7, sub_class: [sub('UAV', .6, 1)] }];
    if (id === 'rf') {
      if (!LIBRARIES[s.def.library].knows) return [{ type: 'Unknown', confidence: .5 }];
      const model = d.def.protocol === 'commercial' ? sub(d.def.label ?? d.def.name, .9, 3) : null;
      return [{ type: 'Air Vehicle', confidence: .85, sub_class: [sub('UAV', .8, 1, libraryKnows(s.def, d.def) ? sub(d.def.airframe, .9, 2, model) : null)] }];
    }
    if (classifiesAt(s.def, range, reach)) {
      const seen = takenFor(s, d, range, reach);
      if (seen.kind !== 'UAV') return notDrone(seen.kind, seen.wrong ? .45 : .7);
      return [{ type: 'Air Vehicle', confidence: .8, sub_class: [sub('UAV', .7, 1, sub(airframe, seen.wrong ? .45 : .6, 2))] }];
    }
    return [{ type: 'Air Vehicle', confidence: .7, sub_class: [sub('UAV', .55, 1)] }];
  };
}
