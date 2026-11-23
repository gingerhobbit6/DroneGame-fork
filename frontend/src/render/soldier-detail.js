import * as THREE from 'three';
import { u } from '../sim/units.js';
import { loadSoldierTemplate } from './soldier-template.js';
import { selectSoldierSlots, SOLDIER_DETAIL_LIMIT, SOLDIER_DETAIL_METRES } from './soldier-selection.js';

export function createSoldierDetail(scene, { load = loadSoldierTemplate, capacity } = {}) {
  const slots = new Int32Array(capacity).fill(-1), colour = new THREE.Color();
  const controller = new AbortController();
  let template = null, meshes = [], selected = [], status = 'idle', error = null, disposed = false, lastEnabled = true;
  function request() {
    status = 'loading';
    Promise.resolve().then(() => load({ signal: controller.signal })).then(result => {
      if (disposed) { result.dispose(); return; }
      template = result;
      meshes = template.parts.map(part => {
        const mesh = new THREE.InstancedMesh(part.geometry, template.material, SOLDIER_DETAIL_LIMIT);
        mesh.name = `detailed ${part.name}`; mesh.count = 0; mesh.visible = false;
        mesh.frustumCulled = false; mesh.castShadow = true;
        mesh.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
        scene.add(mesh);
        return { ...part, mesh };
      });
      status = 'ready'; error = null;
    }).catch(reason => { if (!disposed) { status = 'failed'; error = reason.message; } });
  }
  return {
    select(placed, count, camera, enabled, manpacks) {
      if (disposed) return false;
      if (!enabled && lastEnabled && status === 'failed') { status = 'idle'; error = null; }
      lastEnabled = enabled;
      const candidates = enabled ? selectSoldierSlots(placed, count, camera, u(SOLDIER_DETAIL_METRES)) : [];
      if (candidates.length && status === 'idle') request();
      const next = status === 'ready' ? candidates : [];
      const changed = next.length !== selected.length || next.some((slot, i) => slot !== selected[i]);
      if (changed) {
        for (const slot of selected) slots[slot] = -1;
        next.forEach((slot, i) => { slots[slot] = i; }); selected = next;
      }
      for (const { mesh, optional } of meshes) {
        mesh.count = optional && !manpacks ? 0 : selected.length;
        mesh.visible = mesh.count > 0;
      }
      return changed;
    },
    contains(slot) { return slots[slot] >= 0; },
    place(slot, matrices, looks) {
      const index = slots[slot];
      if (index < 0) return;
      for (const part of meshes) {
        const matrix = part.joint === 'torso' ? matrices.torso : matrices[part.joint][part.side];
        part.mesh.setMatrixAt(index, matrix);
        part.mesh.setColorAt(index, colour.setHex(looks[slot * 3 + part.colour]));
      }
    },
    flush() {
      for (const { mesh } of meshes) for (const attr of [mesh.instanceMatrix, mesh.instanceColor]) {
        if (!attr || !selected.length) continue;
        attr.clearUpdateRanges(); attr.addUpdateRange(0, selected.length * attr.itemSize); attr.needsUpdate = true;
      }
    },
    getStats() { return { status, error, count: selected.length, cap: SOLDIER_DETAIL_LIMIT, rangeMetres: SOLDIER_DETAIL_METRES, batches: meshes.filter(part => part.mesh.visible).length, trianglesPerSoldier: template?.triangles ?? 0 }; },
    dispose() {
      if (disposed) return;
      disposed = true; status = 'disposed'; controller.abort();
      for (const { mesh } of meshes) { scene.remove(mesh); mesh.dispose(); }
      template?.dispose(); meshes = []; selected = []; slots.fill(-1);
    },
  };
}
