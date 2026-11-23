// Draws the systems: models (or map symbols zoomed out, symbols.js), range rings that follow the ground, laser beams and
// jammer pulses. Views are created and removed to match the simulation's list each frame.

import * as THREE from 'three';
import { DRONES, SYSTEM_UNIT_M, WORLD } from '../sim/config/index.js';
import { coverKey } from '../sim/sensor-model.js';
import { predictRange, usesPath } from '../sim/site-range.js';
import { terrainState } from '../sim/terrain.js';
import { u } from '../sim/units.js';
import { createStructureModel } from './structure-model.js';
import { TRUE_UNIT, drawnUnit } from './system-parts.js';
import { drapedRing } from './terrain-view.js';
import { hexCss, setText } from './labels.js';
import { asSymbol, symbolScale, symbolSprite } from './symbols.js';
import { wideLines } from './wide-lines.js';
import { view } from './view.js';
import { carrierViews, structureAnchor } from './carrier-views.js';

// A real map is bright and busy, so its rings are wider, stronger and darker than on generated ground, or they disappear.
const onRealMap = () => !!terrainState.data.geo;
export const ringThickness = (r) => (onRealMap() ? Math.max(1, r * 0.012) : Math.max(0.6, r * 0.009));
// How far above its system a name tag sits, in scene units: about the top of its model, whose mast is true height up close.
export function labelLift(def) {
  const b = drawnUnit(), mast = (def.mount ?? 0) / SYSTEM_UNIT_M / Math.sqrt(b / TRUE_UNIT);
  return b * (def.modelScale || 1) * Math.max(4.5, mast + 1.5);
}
const ringOpacity = () => (onRealMap() ? 0.8 : 0.55);
const SELECTED_RING_OPACITY = 0.95; // a selected system's ring stands out over the rest, shown even with the rings hidden
const ringColour = (def) => (onRealMap() ? new THREE.Color(def.color).multiplyScalar(0.7) : def.color);
const ringKey = (s) => `${s.def.range}|${s.def.mount}|${coverKey(s.def)}`; // a radar's facing follows what is defended
const _m = new THREE.Vector3();
// A laser's beam is drawn red, a white-hot core in a red glow, though a real one is infrared and unseen; an RF weapon's is a wide faint band.
const LASER_CORE = new THREE.Color(0xffd2c8), LASER_GLOW = new THREE.Color(0xff2a14);
const modelKey = s => [s.def.id, s.def.vehicle, s.def.carrierId, s.def.mountSlot, s.def.mount, s.def.modelScale, s.def.color, s.def.panels, s.def.arc, s.def.handheld].join('|');

const beamParts = (v) => (v.beam ? [v.beam.glow, v.beam.core].filter(Boolean) : []);

export function createStructureViews(scene, sim, labels, { camera, assets } = {}) {
  const views = new Map(); // structure -> view

  function makeRing(s, v) {
    if (v.ringObj) { v.holder.remove(v.ringObj.mesh); v.ringObj.dispose(); }
    const r = u(s.def.range), m = WORLD.metresPerUnit;
    // What this spot really gets against a small drone, with line of sight over the ground, as the placing preview shows.
    const radii = usesPath(s.def) ? Array.from(predictRange(s.def, DRONES.fpv, terrainState.data, s.pos.x * m, s.pos.z * m).first, (metres) => u(metres)) : null;
    v.ringObj = drapedRing(r, ringThickness(r), ringColour(s.def), ringOpacity(), 160, radii);
    v.ringObj.update(s.pos.x, s.pos.z); v.holder.add(v.ringObj.mesh);
    v.ringObj.mesh.visible = view.rings;
    v.ringKey = ringKey(s);
    v.ringAt = { x: s.pos.x, z: s.pos.z };
  }

  // the model shows the mast height and panels, so it is rebuilt when the unit is reconfigured
  function setModel(s, v) {
    if (v.visual) { v.holder.remove(v.model); v.visual.dispose(); }
    v.visual = createStructureModel(s.def, assets);
    v.model = v.visual.group; v.holder.add(v.model); v.modelKey = modelKey(s);
  }

  function create(s) {
    const def = s.def;
    const holder = new THREE.Group();
    holder.position.copy(s.pos);
    scene.add(holder);
    const v = { holder, visual: null, ringObj: null, beam: null, pulse: null, pulseT: (views.size * 0.37) % 1, label: labels.make(s.short, hexCss(def.color), 'slabel') };
    setModel(s, v);
    v.symbol = symbolSprite(`friend:${def.kind}`, 15);
    v.symbol.position.y = 0.5; holder.add(v.symbol);
    makeRing(s, v);
    if (def.fire === 'beam') {
      const rf = !!def.rfBeam;
      v.beam = { glow: wideLines(1, { width: rf ? 12 : 7, opacity: rf ? 0.25 : 0.55, name: 'beam' }), core: rf ? null : wideLines(1, { width: 2, name: 'beam core' }), colour: rf ? new THREE.Color(def.color) : LASER_GLOW };
      for (const w of beamParts(v)) scene.add(w.lines);
    }
    if (def.fire === 'jam') {
      v.pulse = new THREE.Mesh(new THREE.RingGeometry(0.97, 1, 64).rotateX(-Math.PI / 2),
        new THREE.MeshBasicMaterial({ color: def.color, transparent: true, side: THREE.DoubleSide, depthWrite: false }));
      v.pulse.position.y = 0.5; holder.add(v.pulse);
    }
    views.set(s, v);
    return v;
  }

  function dispose(s, v) {
    v.label.remove();
    v.holder.remove(v.model); v.visual.dispose();
    scene.remove(v.holder);
    // the model, ring and pulse all sit under the holder, and buildModel makes new geometry and materials for each system
    v.holder.traverse((o) => { if (o.geometry) { o.geometry.dispose(); o.material.dispose(); } });
    for (const w of beamParts(v)) { scene.remove(w.lines); w.dispose(); }
    views.delete(s);
  }

  function sync(real) {
    const unit = drawnUnit(), symbols = asSymbol(unit / TRUE_UNIT), px = symbolScale();
    const carriers = carrierViews(sim.structures, view.eye);
    const live = new Set(sim.structures);
    for (const [s, v] of views) if (!live.has(s)) dispose(s, v);
    for (const s of sim.structures) {
      const v = views.get(s) || create(s);
      v.holder.visible = true;
      if (s.escort) { // it moves with its patrol: the ring follows, and is re-predicted for the ground every 100 m, at most every 250 ms
        v.holder.position.copy(s.pos); // at high speed a patrol walks 100 m in a frame, and a prediction costs milliseconds
        if (Math.hypot(s.pos.x - v.ringAt.x, s.pos.z - v.ringAt.z) > u(100) && performance.now() - (v.ringMadeAt ?? 0) > 250) { makeRing(s, v); v.ringMadeAt = performance.now(); }
      }
      if (v.ringKey !== ringKey(s)) makeRing(s, v);
      if (v.modelKey !== modelKey(s)) setModel(s, v);
      const selected = s === view.selected;
      const { renderHull, hidden } = carriers.get(s);
      v.visual.sync({ s, camera, unit, real, selected, renderHull, visible: !symbols && !hidden && view.replayT == null });
      v.symbol.visible = symbols && renderHull;
      v.symbol.scale.setScalar(px);
      v.ringObj.mesh.visible = view.rings || selected;
      v.ringObj.mesh.material.opacity = selected ? SELECTED_RING_OPACITY : ringOpacity(); // a real map loaded later needs its stronger rings
      v.label.classList.toggle('selected', selected);
      if (v.pulse) {
        const active = s.mode === 'Jam';
        v.pulse.visible = active;
        if (active) {
          v.pulseT = (v.pulseT + real * 0.5) % 1;
          const r = u(s.def.range) * v.pulseT;
          v.pulse.scale.set(r, 1, r);
          v.pulse.material.opacity = 0.6 * (1 - v.pulseT);
        }
      }
      if (v.beam) {
        const t = s.beamTarget, b = v.beam;
        if (t) { // from the drawn muzzle, or from the symbol once zoomed out to symbols
          if (symbols || !v.visual.emitterPosition(_m)) {
            _m.set(s.pos.x, s.pos.y + (symbols ? v.symbol.position.y : (s.def.muzzleY || 2) * unit * (s.def.modelScale || 1)), s.pos.z);
          }
          b.glow.set(0, _m, t.pos, b.colour);
          b.core?.set(0, _m, t.pos, LASER_CORE);
          b.glow.lines.material.opacity = (b.core ? 0.55 : 0.25) * (0.85 + 0.15 * Math.random()); // a slight shimmer
        }
        for (const w of beamParts(v)) w.show(t ? 1 : 0);
      }
    }
  }

  return {
    sync,
    emitterPosition: (s, target) => views.get(s)?.visual.emitterPosition(target) ?? false,
    labelOf: (s) => views.get(s)?.label,
    // The system whose name tag is under this point on the screen. The tags take no pointer events, so they are checked here.
    labelAt(x, y) {
      let hit = null; // the last one drawn is on top
      for (const [s, v] of views) {
        const r = v.label.getBoundingClientRect();
        if (x >= r.left && x <= r.right && y >= r.top && y <= r.bottom) hit = s;
      }
      return hit;
    },
    setRingsVisible(on) { for (const v of views.values()) v.ringObj.mesh.visible = on; },
    remakeRings() { for (const [s, v] of views) makeRing(s, v); },
    updateLabels(net) {
      for (const [s, v] of views) {
        const target = s.task && net.tracks.get(s.task.trackId);
        setText(v.label, `${s.short} · ${s.mode}${target ? ' ▸ ' + (target.short || '?') : ''}`);
        structureAnchor(s, _m);
        labels.place(v.label, _m.x, s.pos.y + labelLift(s.def), _m.z, view.labels);
      }
    },
    hideBeams() { for (const v of views.values()) for (const w of beamParts(v)) w.show(0); },
    hide() { for (const v of views.values()) { v.holder.visible = false; v.label.style.display = 'none'; for (const w of beamParts(v)) w.show(0); } },
    dispose() { for (const [s, v] of views) dispose(s, v); },
  };
}
