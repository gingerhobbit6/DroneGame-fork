// Rewind renders recorded state without rolling the live simulation backwards.
// The live scene and replay share one bounded asset cache, never mesh ownership.
import * as THREE from 'three';
import { WORLD } from '../sim/config/index.js';
import { view } from './view.js';
import { trackColour } from './belief-view.js';
import { hexCss, setStyle, setText } from './labels.js';
import { styleTrack, symbolSprite, trackTagOpacity, trackTagShown } from './symbols.js';
import { createReplayAircraft } from './replay-aircraft.js';
import { createReplayProjectiles } from './replay-projectiles.js';
import { createReplayStructures } from './replay-structures.js';

// deps includes the scene-owned assets cache. Omitting it retains procedural
// fallbacks, including older tests and position-only missile recordings.
export function createReplay(deps) {
  const { scene, rec, labels, assets } = deps;
  const review = { active: false, idx: 0, playing: false };
  const group = new THREE.Group();
  group.name = 'replay'; group.visible = false;
  const aircraft = createReplayAircraft(group, labels, assets);
  const projectiles = createReplayProjectiles(group, assets);
  const structures = createReplayStructures(group, labels, assets);
  const trackObjs = [], lineObjs = [];
  const pool = (list, make, index) => list[index] || (list[index] = make());

  function show(frame, camera) {
    group.visible = true;
    if (group.parent !== scene) scene.add(group);
    aircraft.show(frame.drones, camera, frame.t);
    projectiles.show(frame.missiles, camera, frame.t);
    frame.tracks.forEach((track, index) => {
      const object = pool(trackObjs, () => {
        const mesh = symbolSprite('unknown:uav', 20); group.add(mesh);
        return { mesh, label: labels.make('', '#ffffff', 'dlabel') };
      }, index);
      object.mesh.visible = true; object.mesh.position.set(track.x, track.y, track.z);
      styleTrack(object.mesh, track, view.trackHi);
      setStyle(object.label, 'borderColor', hexCss(trackColour(track)));
      setStyle(object.label, 'opacity', trackTagOpacity(track, view.trackHi));
      const classification = track.airframe && track.airframe !== 'Unknown' ? track.airframe : 'UAV';
      setText(object.label, track.status === 'tentative' ? 'tentative'
        : `${track.short} · ${classification}${track.kill ? ' · kill reported' : ''}`);
      labels.place(object.label, track.x, track.y, track.z, view.labels && trackTagShown(track, view.trackHi), 8);
    });
    for (let index = frame.tracks.length; index < trackObjs.length; index++) {
      trackObjs[index].mesh.visible = false; trackObjs[index].label.style.display = 'none';
    }

    const byUid = new Map(frame.drones.map(drone => [drone.u, drone]));
    const recorded = structures.show(frame.structs, deps.getStructures(), camera, frame.t);
    let lineCount = 0;
    for (const system of recorded) {
      const target = system.target != null ? byUid.get(system.target) : null;
      if (!target) continue;
      const line = pool(lineObjs, () => {
        const object = new THREE.Line(new THREE.BufferGeometry().setFromPoints([new THREE.Vector3(), new THREE.Vector3()]),
          new THREE.LineBasicMaterial({ transparent: true, opacity: .9 }));
        object.frustumCulled = false; group.add(object); return object;
      }, lineCount++);
      line.visible = true; line.material.color.setHex(system.def.color);
      const positions = line.geometry.attributes.position;
      const origin = system.beamOrigin;
      if (origin) positions.setXYZ(0, origin.x, origin.y, origin.z);
      else positions.setXYZ(0, system.pos.x, system.pos.y + (system.def.mount ?? 2) / WORLD.metresPerUnit, system.pos.z);
      positions.setXYZ(1, target.x, target.y, target.z); positions.needsUpdate = true;
    }
    for (let index = lineCount; index < lineObjs.length; index++) lineObjs[index].visible = false;
  }

  function hide() {
    if (!group.visible) return;
    group.visible = false; scene.remove(group);
    aircraft.hide(); projectiles.hide(); structures.clear();
    for (const object of trackObjs) object.label.style.display = 'none';
  }

  function enter(index) {
    if (!rec.frames.length) return;
    if (!review.active) { review.active = true; deps.setPaused(); }
    review.idx = Math.max(0, Math.min(Number.isFinite(index) ? index : 0, rec.frames.length - 1));
  }
  function exit() {
    if (!review.active) return;
    review.active = false; review.playing = false; view.replayT = null; view.replayCasualties = null;
    hide(); deps.resume();
  }
  const stepBy = delta => { review.playing = false; enter((review.active ? review.idx : rec.frames.length - 1) + delta); };
  function togglePlay() {
    if (!review.active) return;
    review.playing = !review.playing;
    if (review.playing && review.idx >= rec.frames.length - 1) review.idx = 0;
  }
  const frameIndex = () => Math.max(0, Math.min(Math.floor(review.idx), rec.frames.length - 1));

  function update(real, camera = deps.camera) {
    if (!review.active || !camera) return;
    if (review.playing) {
      review.idx += real * WORLD.timeScale * Math.max(deps.getLastSpeed() || 1, 1) / .5;
      if (review.idx >= rec.frames.length - 1) { review.idx = rec.frames.length - 1; review.playing = false; }
    }
    const frame = rec.frames[frameIndex()];
    if (!frame) { exit(); return; }
    view.replayT = frame.t; view.replayCasualties = frame.casualties ?? null;
    deps.hideLive(); show(frame, camera);
  }

  function reset() {
    exit(); aircraft.clear(); projectiles.clear(); structures.clear();
    for (const object of trackObjs) {
      group.remove(object.mesh); object.label.remove();
      object.mesh.material.dispose(); object.mesh.geometry.dispose();
    }
    for (const line of lineObjs) { group.remove(line); line.material.dispose(); line.geometry.dispose(); }
    trackObjs.length = lineObjs.length = 0;
  }

  return { review, update, enter, exit, hide, reset, togglePlay, frameIndex,
    dispose() { reset(); projectiles.dispose(); },
    stepBack: () => stepBy(-1), stepForward: () => stepBy(1), active: () => review.active };
}
