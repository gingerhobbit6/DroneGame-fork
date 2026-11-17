// While a system is being placed: the ground round the cursor in squares, green where it can stand and red where it cannot. A square
// on a building is drawn on its roof, so a roof a sensor may stand on shows green up there. The squares shrink as the camera closes
// in, down to 2 m, which is fine enough to show a street or a courtyard.

import * as THREE from 'three';
import { WORLD } from '../sim/config/index.js';
import { terrainState } from '../sim/terrain.js';

export const SIDE = 96; // squares along each edge of the patch
const FINEST = 2, COARSEST = 25; // metres a square
const PER_CAMERA = 1 / 150; // a square is this much of the camera's distance, so the patch is about two thirds of that distance across at any zoom
const LIFT = 0.4; // metres above the ground or roof, clear of it
const EVERY_MS = 120; // a patch is 9,216 questions, so it is not asked again on every mouse move
const CAN = new THREE.Color(0x12b84a), CANNOT = new THREE.Color(0xf02020); // strong, as most of a British map is white

// How wide a square is, in whole metres, with the camera this many metres from the cursor.
export const squareFor = (cameraM) => Math.min(COARSEST, Math.max(FINEST, Math.round(cameraM * PER_CAMERA)));

// problemAt(x, z): why the system being placed can't stand at a spot in scene units, or null (sim.spotProblem).
export function createPlacingView({ scene, problemAt }) {
  const flat = new THREE.PlaneGeometry(1, 1).rotateX(-Math.PI / 2);
  const mesh = new THREE.InstancedMesh(flat, new THREE.MeshBasicMaterial({ transparent: true, opacity: 0.55, depthWrite: false, side: THREE.DoubleSide }), SIDE * SIDE);
  mesh.frustumCulled = false; // its squares move with the cursor, and the bounds three.js worked out for the first patch would hide the rest
  mesh.visible = false;
  mesh.renderOrder = 1;
  scene.add(mesh);
  const m4 = new THREE.Matrix4(), p = new THREE.Vector3(), q = new THREE.Quaternion(), s = new THREE.Vector3();
  let shown = '', askedAt = 0;

  // cursor: { x, z } in scene units, or null to hide. stamp: anything that changes when the answers would, such as the tool and how many systems stand.
  function update(cursor, cameraM, stamp, now = performance.now()) {
    mesh.visible = !!cursor;
    if (!cursor) { shown = ''; return; }
    const M = WORLD.metresPerUnit, data = terrainState.data, square = squareFor(cameraM);
    const cx = Math.round((cursor.x * M) / square) * square, cz = Math.round((cursor.z * M) / square) * square; // on a grid of its own squares, so they do not swim as the cursor moves
    const key = `${square}:${cx}:${cz}:${stamp}`;
    if (key === shown || (shown && now - askedAt < EVERY_MS)) return;
    shown = key; askedAt = now;
    for (let j = 0, n = 0; j < SIDE; j++) {
      for (let i = 0; i < SIDE; i++, n++) {
        const xm = cx + (i - SIDE / 2 + 0.5) * square, zm = cz + (j - SIDE / 2 + 0.5) * square;
        p.set(xm / M, (data.groundAt(xm, zm) + data.roofAt(xm, zm) + LIFT) / M, zm / M);
        s.setScalar((square * 0.9) / M); // a gap between squares, so they read as a grid over the map and not a wash
        mesh.setMatrixAt(n, m4.compose(p, q, s));
        mesh.setColorAt(n, problemAt(xm / M, zm / M) ? CANNOT : CAN);
      }
    }
    mesh.instanceMatrix.needsUpdate = true;
    mesh.instanceColor.needsUpdate = true;
  }

  return { mesh, update };
}
