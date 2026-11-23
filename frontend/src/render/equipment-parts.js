// Equipment retains an authored attachment origin, unlike centred aircraft and
// vehicles. Only instance transforms change when fitting it to a mast or carrier.
import { Box3 } from 'three';

const close = (a, b) => Math.abs(a - b) < 1e-4;
const at = (node, x, y, z) => node && close(node.position.x, x) && close(node.position.y, y) && close(node.position.z, z);
const unturned = node => node && close(node.quaternion.x, 0) && close(node.quaternion.y, 0) && close(node.quaternion.z, 0)
  && close(Math.abs(node.quaternion.w), 1) && node.scale.toArray().every(value => close(value, 1));
const identity = node => at(node, 0, 0, 0) && unturned(node);

export function checkedEquipment(scene, spec) {
  const equipment = spec.equipment;
  if (!equipment && spec.category !== 'equipment') return null;
  const fail = () => { throw new Error('Invalid runtime equipment rig.'); };
  if (spec.category !== 'equipment' || !equipment || equipment.head !== 'equipment_head' || equipment.support !== 'equipment_mount'
    || !['mast', 'fixed', 'operator'].includes(equipment.mode) || !Number.isFinite(equipment.mountHeight)
    || equipment.mountHeight < 0 || equipment.mountHeight > 10) fail();
  const named = name => {
    const found = [];
    scene.traverse(node => { if (node.name === name) found.push(node); });
    if (found.length !== 1 || found[0].isMesh) fail();
    return found[0];
  };
  const head = named(equipment.head), support = named(equipment.support);
  if (head.parent !== support.parent || !at(head, 0, equipment.mountHeight, 0) || !unturned(head) || !identity(support)) fail();
  for (let parent = head.parent; parent; parent = parent.parent) if (!identity(parent)) fail();
  const meshesIn = root => { const meshes = new Set(); root.traverse(node => { if (node.isMesh) meshes.add(node); }); return meshes; };
  const headMeshes = meshesIn(head), ownedMeshes = new Set([...headMeshes, ...meshesIn(support)]);
  if (!headMeshes.size) fail();
  scene.traverse(node => { if (node.isMesh && !ownedMeshes.has(node)) fail(); });
  if (spec.articulation?.head && spec.articulation.head !== equipment.head) fail();
  if (spec.articulation?.emitter && spec.articulation.emitter.node !== equipment.head) fail();
  let panels = null;
  if (equipment.panels) {
    const { node, width } = equipment.panels;
    if (node !== 'equipment_panel' || !Number.isFinite(width) || width <= .01 || width > 10) fail();
    const panel = named(node);
    if (panel.parent !== head || !identity(panel) || !meshesIn(panel).size) fail();
    panels = { node, width };
  }
  const headMinY = new Box3().setFromObject(head, true).min.y - equipment.mountHeight;
  return { head: equipment.head, support: equipment.support, mountHeight: equipment.mountHeight, mode: equipment.mode, panels, headMinY };
}

export function instantiateEquipment(root, definition) {
  if (!definition) return null;
  const head = root.getObjectByName(definition.head), support = root.getObjectByName(definition.support);
  const panel = definition.panels ? root.getObjectByName(definition.panels.node) : null;
  return { head, support, panel, mode: definition.mode, mountHeight: definition.mountHeight,
    headMinY: definition.headMinY, width: definition.panels?.width, panelCopies: panel ? [panel] : [], panelKey: null };
}

export function configureEquipmentPanels(handle, def) {
  const equipment = handle.parts.equipment;
  if (!equipment?.panel) return;
  // Saved configuration is validated upstream. Bound drawing work here as well.
  const count = Number.isFinite(def.panels) ? Math.max(1, Math.min(4, Math.floor(def.panels))) : 1;
  const arc = (Number.isFinite(def.arc) ? Math.max(30, Math.min(180, def.arc)) : 120) * Math.PI / 180;
  const key = `${count}:${arc}`;
  if (key === equipment.panelKey) return;
  equipment.panelKey = key;
  while (equipment.panelCopies.length > count) equipment.panelCopies.pop().removeFromParent();
  while (equipment.panelCopies.length < count) {
    const copy = equipment.panel.clone(true);
    copy.name = `runtime_panel_${equipment.panelCopies.length}`;
    equipment.head.add(copy); equipment.panelCopies.push(copy);
  }
  const distance = count > 1 ? equipment.width / (2 * Math.tan(arc / 2)) + .11 : 0;
  equipment.panelCopies.forEach((panel, index) => {
    const angle = (index - (count - 1) / 2) * arc;
    panel.position.set(-Math.sin(angle) * distance, 0, Math.cos(angle) * distance);
    panel.rotation.set(0, -angle, 0);
  });
}

// attachment uses metres in the carrier/stand frame, before its heading turn.
export function positionEquipment(handle, attachment, carrier, deckContact = false) {
  const equipment = handle.parts.equipment;
  if (!equipment) return;
  const composed = equipment.mode === 'mast' || carrier;
  equipment.support.visible = !composed;
  if (composed) {
    equipment.head.position.copy(attachment);
    if (carrier && deckContact && equipment.mode !== 'mast') equipment.head.position.y -= equipment.headMinY;
    else if (equipment.mode === 'operator') equipment.head.position.y += equipment.mountHeight;
  } else equipment.head.position.set(0, equipment.mountHeight, 0);
}
