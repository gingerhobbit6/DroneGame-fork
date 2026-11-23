// One visual adapter shared by live systems and their recorded replay state.
import { CylinderGeometry, Group, Mesh, MeshStandardMaterial, Object3D, Vector3 } from 'three';
import { slotFor, STRUCTURES, SYSTEM_UNIT_M, WORLD } from '../sim/config/index.js';
import { coverArc } from '../sim/sensor-model.js';
import { assetSpec } from './asset-library.js';
import { buildModel } from './models.js';
import { createModelVisual } from './model-visual.js';
import { configureEquipmentPanels, positionEquipment } from './equipment-parts.js';
import { alignCarrierSupport, CARRIER_ATTACHMENTS } from './carrier-attachments.js';
import { TRUE_UNIT } from './system-parts.js';
import { canDetachPayload, detachPayload, payloadBounds, positionPayload } from './mounted-payload.js';
import { boundCarrierFallback } from './fallback-footprint.js';

const turn = degrees => Math.PI - degrees * Math.PI / 180;
const authoredMounts = Object.freeze(Object.fromEntries(Object.entries(STRUCTURES).map(([id, def]) => [id, def.mount])));
export const systemHeadTurn = s => s.point ? turn(s.point.az)
  : coverArc(s.def) < 360 ? turn(s.def.facing ?? 0) : (s.aim ?? 0);

export function structureAssetId(def) {
  if (def.vehicle && def.vehicle !== 'foot') return def.vehicle === 'themis' ? 'mule' : assetSpec(def.vehicle) ? def.vehicle : null;
  const spec = assetSpec(def.id);
  // The photo-based assemblies have fixed masts. Edited mast heights keep the
  // adjustable procedural model rather than silently misrepresenting the setting.
  if (!spec || spec.category !== 'vehicle' || def.mount !== authoredMounts[def.id]) return null;
  return def.id;
}

function disposeOwned(group) {
  const geometry = new Set(), materials = new Set();
  group.traverse(object => {
    if (object.geometry) geometry.add(object.geometry);
    for (const material of [].concat(object.material || [])) materials.add(material);
  });
  geometry.forEach(value => value.dispose()); materials.forEach(value => value.dispose());
}

export function createStructureModel(def, assets) {
  const group = new Group(), fallback = buildModel(def), detail = createModelVisual(group, assets);
  const equipmentDetail = createModelVisual(group, assets), attachment = new Vector3(), equipmentPosition = new Vector3();
  const headRest = fallback.parts.head.position.clone(), riserRest = fallback.parts.riser.position.clone();
  const yAxis = new Vector3(0, 1, 0), equipmentSpec = assetSpec(def.id)?.category === 'equipment' ? assetSpec(def.id) : null;
  const carrier = !!def.vehicle, slot = slotFor(def.vehicle, def.mountSlot);
  if (slot && !assetSpec(def.id)) boundCarrierFallback(fallback.parts.head, def);
  const payloadSpec = carrier && canDetachPayload(assetSpec(def.id)) ? assetSpec(def.id) : null;
  if (slot?.role === 'light' && !fallback.parts.riser.children.length) {
    const post = new Mesh(new CylinderGeometry(.018, .024, 1, 10).translate(0, .5, 0),
      new MeshStandardMaterial({ color: 0x59615b, metalness: .5, roughness: .6 }));
    post.name = 'light_mount_pedestal'; post.castShadow = true; fallback.parts.riser.add(post);
  }
  let fallbackEmitter = null;
  if (slot && def.role === 'effector') {
    const bounds = payloadBounds(fallback.parts.head);
    if (!bounds.isEmpty()) {
      fallbackEmitter = new Object3D(); fallbackEmitter.name = 'slot_fallback_emitter';
      bounds.getCenter(fallbackEmitter.position); fallbackEmitter.position.z = bounds.max.z;
      fallback.parts.head.add(fallbackEmitter);
    }
  }
  const fitted = () => equipmentDetail.handle?.parts.equipment || equipmentDetail.handle?.parts.payload ? equipmentDetail.handle : null;
  group.add(fallback.group);
  let previous = null, disposed = false;
  return {
    group,
    get handle() { return detail.handle ?? fitted(); },
    get equipmentHandle() { return fitted(); },
    get handles() { return [detail.handle, fitted()].filter(Boolean); },
    get parts() { return fitted()?.parts ?? (!def.vehicle && detail.handle ? detail.handle.parts : fallback.parts); },
    emitterPosition(target) {
      if (disposed) return false;
      const emitter = fitted()?.parts.emitter ?? (def.vehicle ? null : detail.handle?.parts.emitter) ?? fallbackEmitter;
      if (!emitter) return false;
      emitter.updateWorldMatrix(true, false); emitter.getWorldPosition(target);
      return true;
    },
    sync({ s, camera, unit, real = 0, visible = true, selected = false, renderHull = true }) {
      group.visible = visible;
      const heading = s.heading ?? 0, aim = systemHeadTurn(s);
      const distance = previous ? previous.distanceTo(s.pos) * WORLD.metresPerUnit : 0;
      if (!previous) previous = s.pos.clone(); else previous.copy(s.pos);
      const handle = detail.sync({ id: structureAssetId(def), position: s.pos, camera, scale: unit / SYSTEM_UNIT_M,
        enabled: visible && (!carrier || renderHull), selected, seconds: real, wheelTravel: s.escort ? distance : 0 });
      fallback.parts.head.position.copy(headRest); fallback.parts.riser.position.copy(riserRest);
      fallback.parts.raise(unit / TRUE_UNIT);
      const deck = slot?.position ?? (carrier && handle ? CARRIER_ATTACHMENTS[structureAssetId(def)] : null);
      if (slot) {
        const top = fallback.parts.riser.children.length && !payloadSpec?.mounting
          ? deck[1] + Math.max(.1, ((def.mount ?? slot.height) - deck[1]) / Math.sqrt(unit / TRUE_UNIT)) : deck[1];
        fallback.parts.head.position.set(deck[0], top, deck[2]).divideScalar(SYSTEM_UNIT_M);
        fallback.parts.riser.position.fromArray(deck).divideScalar(SYSTEM_UNIT_M);
        fallback.parts.riser.scale.y = Math.max(0, top - deck[1]) / SYSTEM_UNIT_M;
      } else if (deck) alignCarrierSupport(fallback.parts, deck);
      if (payloadSpec?.mounting && deck) fallback.parts.head.position.y = deck[1] / SYSTEM_UNIT_M;
      attachment.copy(fallback.parts.head.position).multiplyScalar(SYSTEM_UNIT_M);
      equipmentPosition.copy(attachment);
      if (equipmentSpec && !carrier && equipmentSpec.equipment.mode !== 'mast') equipmentPosition.set(0, equipmentSpec.equipment.mountHeight, 0);
      else if (carrier && equipmentSpec?.equipment.mode === 'operator') equipmentPosition.y += equipmentSpec.equipment.mountHeight;
      equipmentPosition.multiplyScalar(unit / SYSTEM_UNIT_M).applyAxisAngle(yAxis, heading).add(s.pos);
      // Test detail visibility at the raised head, not the ground below a tall mast.
      const loaded = equipmentDetail.sync({ id: equipmentSpec || payloadSpec ? def.id : null, position: equipmentPosition, camera, scale: unit / SYSTEM_UNIT_M,
        enabled: visible, selected, seconds: real });
      if (loaded && payloadSpec) detachPayload(loaded);
      const equipment = fitted(), ownSupport = equipment && !carrier && equipmentSpec.equipment.mode !== 'mast';
      fallback.group.visible = visible && !ownSupport && (!handle || carrier);
      // Metre-authored heads and their support share a scale. Legacy modelScale
      // enlarges procedural silhouettes only, not the physical Blender models.
      fallback.group.scale.setScalar(unit * (carrier || equipment ? 1 : (def.modelScale || 1)));
      fallback.group.rotation.y = heading;
      for (const base of fallback.parts.base) base.visible = !handle && (!carrier || renderHull);
      fallback.group.getObjectByName('foot').visible = !carrier || renderHull;
      fallback.parts.head.visible = !equipment;
      fallback.parts.riser.visible = !equipment?.spec.mounting;
      if (fallback.parts.spin) fallback.parts.spin.rotation.y += real * 2.2;
      else fallback.parts.head.rotation.y = aim - heading;
      if (equipment) {
        configureEquipmentPanels(equipment, def);
        if (equipment.parts.equipment) positionEquipment(equipment, attachment, carrier, !!deck);
        else positionPayload(equipment, attachment);
      }
      for (const value of [handle, equipment].filter(Boolean)) {
        value.root.scale.setScalar(unit / SYSTEM_UNIT_M);
        value.root.rotation.y = heading;
        if (value.parts.head) value.parts.head.rotation.y = aim - heading + (value.parts.yawOffset || 0);
        if (value.parts.spin) value.parts.spin.rotation.y += real * 2.2;
      }
      if (handle && Number.isFinite(s.wheelTravelMetres)) {
        const radius = Math.max(.15, (handle.spec.max[1] - handle.spec.min[1]) * .2);
        for (const motion of handle.motions) if (motion.name.startsWith('wheel')) motion.object.rotation[motion.axis] = motion.restAngle + s.wheelTravelMetres / radius % (Math.PI * 2);
      }
    },
    dispose() {
      if (disposed) return;
      disposed = true; detail.dispose(); equipmentDetail.dispose(); group.remove(fallback.group); disposeOwned(fallback.group);
    },
  };
}
