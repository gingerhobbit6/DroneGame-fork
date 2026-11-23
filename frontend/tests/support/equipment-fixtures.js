import { Box3, BoxGeometry, Group, Mesh, MeshStandardMaterial } from 'three';

export function equipmentFixture(mode = 'mast', panels = false, moving = false) {
  const scene = new Group(), head = new Group(), support = new Group(), mountHeight = 1.2;
  head.name = 'equipment_head'; head.position.y = mountHeight;
  support.name = 'equipment_mount'; scene.add(head, support);
  const box = (parent, size, position) => {
    const mesh = new Mesh(new BoxGeometry(...size), new MeshStandardMaterial());
    mesh.position.set(...position); parent.add(mesh); return mesh;
  };
  if (mode === 'operator') box(head, [.55, 1.75, .4], [0, .875 - mountHeight, -.15]);
  else box(support, [.2, mountHeight, .2], [0, mountHeight / 2, 0]);
  const panel = panels ? new Group() : head;
  if (panels) { panel.name = 'equipment_panel'; head.add(panel); }
  box(panel, [.6, .6, 1], [0, .3, 0]);
  if (moving) {
    const rotor = new Group(); rotor.name = 'propeller'; head.add(rotor);
    box(rotor, [.8, .02, .03], [0, .65, 0]);
  }
  const bounds = new Box3().setFromObject(scene, true);
  let meshes = 0, triangles = 0;
  scene.traverse(node => { if (node.isMesh) { meshes++; triangles += node.geometry.index.count / 3; } });
  const spec = { url: '/game-assets/example.glb', triangles, meshes, bytes: 1000, category: 'equipment',
    min: bounds.min.toArray(), max: bounds.max.toArray(),
    motions: moving ? [{ name: 'propeller', axis: 'y', speed: 3 }] : [],
    articulation: { head: head.name, spin: null, yawOffset: 0, emitter: { node: head.name, position: [0, .3, .5], kind: 'beam' } },
    equipment: { head: head.name, support: support.name, mountHeight, mode,
      ...(panels ? { panels: { node: panel.name, width: .6 } } : {}) } };
  return { scene, spec, head, support, panel };
}

export function carrierFixture() {
  const scene = new Group(), mesh = new Mesh(new BoxGeometry(3, 2.4, 8), new MeshStandardMaterial());
  mesh.position.y = 1.2; scene.add(mesh);
  const wheel = new Group(); wheel.name = 'wheel_1l'; scene.add(wheel);
  return { scene, spec: { url: '/game-assets/boxer.glb', triangles: 12, meshes: 1, bytes: 1000,
    min: [-1.5, 0, -4], max: [1.5, 2.4, 4], category: 'vehicle',
    motions: [{ name: wheel.name, axis: 'x', speed: 1 }] } };
}
