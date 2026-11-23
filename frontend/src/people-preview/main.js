import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { createSimulation, SIM_STEP } from '../sim/simulation.js';
import { createPeopleViews } from '../render/people-view.js';
import { groundU } from '../render/terrain-view.js';
import { view } from '../render/view.js';
import { u } from '../sim/units.js';
import './style.css';

// An isolated inspection scene using the production simulation and people renderer.
// No account, saved scenario or gameplay preference is read or written here.
const element = id => document.getElementById(id);
const scene = new THREE.Scene(); scene.background = new THREE.Color('#e7e7df');
const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setPixelRatio(Math.min(devicePixelRatio, 1.5));
renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
element('stage').append(renderer.domElement);
const camera = new THREE.PerspectiveCamera(42, 1, u(.05), u(16000));
const controls = new OrbitControls(camera, renderer.domElement);
controls.enableDamping = true; controls.minDistance = u(1); controls.maxDistance = u(12000);
scene.add(new THREE.HemisphereLight(0xe7efff, 0x797363, 2.6));
const sun = new THREE.DirectionalLight(0xfff2de, 3.2);
sun.position.set(12, 18, 8); sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
Object.assign(sun.shadow.camera, { left: -7, right: 7, top: 7, bottom: -7, near: .1, far: 100 });
sun.shadow.bias = -.00006; scene.add(sun, sun.target);
const floor = new THREE.Mesh(new THREE.PlaneGeometry(u(6000), u(6000)), new THREE.MeshStandardMaterial({ color: '#d7d9cf', roughness: .95 }));
floor.rotation.x = -Math.PI / 2; floor.receiveShadow = true; scene.add(floor);
const sim = createSimulation({ seed: 'soldier-study', terrainSeed: '1' });
const labels = { make: () => document.createElement('span'), place() {} };
let people, mode = 'rest', population = 1, accumulator = 0, last = performance.now(), lastStats = 0;
view.soldierDetail = true; view.soldierManpacks = false; view.labels = false;

function focus(distant = false) {
  const g = sim.people[0];
  const x = g?.spots[0] ?? 0, z = g?.spots[1] ?? 0;
  const y = groundU(x, z);
  controls.target.set(x, y + u(.9), z);
  const distance = distant ? 2000 : population === 1 ? 4 : population <= 24 ? 20 : 65;
  camera.position.copy(controls.target).add(new THREE.Vector3(.65, distant ? .8 : .30, 1).multiplyScalar(u(distance)));
  floor.position.y = y - u(.015); controls.update();
  sun.target.position.copy(controls.target);
  sun.position.copy(controls.target).add(new THREE.Vector3(u(12),u(18),u(8)));
  Object.assign(sun.shadow.camera, { left:-u(12), right:u(12), top:u(12), bottom:-u(12), near:u(.1), far:u(60) });
  sun.shadow.camera.updateProjectionMatrix();
}

function setup(count = Number(element('count').value), pose = element('pose').value) {
  if (![1, 24, 500, 25000].includes(count) || !['rest', 'walk', 'cover'].includes(pose)) throw new Error('Unknown inspection setting');
  people?.dispose(); sim.commands.reset('clear'); sim.state.started = true;
  view.replayCasualties = null; mode = pose; accumulator = 0;
  if (mode === 'walk') {
    const result = sim.commands.setPatrol([[18, 18], [22, 18], [22, 22], [18, 22]]);
    if (result) throw new Error(result);
    sim.commands.enterSandbox();
  } else {
    for (let remaining = count, attempt = 0; remaining > 0; attempt++) {
      if (attempt > 1000) throw new Error('Unable to place the inspection population on dry open ground');
      const size = Math.min(500, remaining), x = 20 + (attempt % 20) * u(80), z = 20 + Math.floor(attempt / 20) * u(80);
      const result = sim.commands.placePeople(x, z, size, 'open', 'military');
      if (result) continue;
      remaining -= size;
    }
  }
  population = sim.people.reduce((sum, group) => sum + group.count, 0);
  if (element('casualty').checked && sim.people.length) {
    const g = sim.people[0]; g.hits.push(0); g.down[0] = 1;
  }
  if (element('rewind').checked) view.replayCasualties = sim.people.map(() => 0);
  if (mode === 'cover') {
    const drone = sim.spawnDrone('fw', 0, { jitter: 0, altFrac: .5 });
    drone.pos.set(sim.people[0].x, u(25), sim.people[0].z);
  }
  people = createPeopleViews(scene, sim, labels, { camera });
  element('count').disabled = mode === 'walk';
  focus();
}

function stats() {
  return { ...people.getDetailStats(), population, mode, manpacks: view.soldierManpacks,
    enabled: view.soldierDetail, drawCalls: renderer.info.render.calls, triangles: renderer.info.render.triangles,
    geometries: renderer.info.memory.geometries, textures: renderer.info.memory.textures,
    cameraMetres: camera.position.toArray().map(value => value / u(1)),
    replay: !!view.replayCasualties };
}
function resize() {
  renderer.setSize(innerWidth, innerHeight); camera.aspect = innerWidth / innerHeight; camera.updateProjectionMatrix();
}
element('count').addEventListener('change', () => setup());
element('pose').addEventListener('change', () => setup());
for (const id of ['casualty', 'rewind']) element(id).addEventListener('change', () => setup());
element('detail').addEventListener('change', event => { view.soldierDetail = event.target.checked; });
element('pack').addEventListener('change', event => { view.soldierManpacks = event.target.checked; });
element('near').addEventListener('click', () => focus());
element('far').addEventListener('click', () => focus(true));
addEventListener('resize', resize); resize(); setup();
renderer.setAnimationLoop(now => {
  const dt = Math.min((now - last) / 1000, .1); last = now;
  if (mode === 'walk') {
    accumulator += dt;
    while (accumulator >= SIM_STEP) { sim.run(1); accumulator -= SIM_STEP; }
  }
  controls.update(); view.zoom = camera.position.distanceTo(controls.target);
  people.sync(); renderer.render(scene, camera);
  if (now - lastStats > 250) {
    lastStats = now;
    const current = stats();
    element('status').textContent = current.status === 'failed' ? 'Detailed model unavailable. Original figures active.'
      : `${current.count} detailed / ${population.toLocaleString('en-GB')} ${population === 1 ? 'person' : 'people'}`;
    element('stats').textContent = `${current.drawCalls} draw calls · ${current.triangles.toLocaleString('en-GB')} triangles`;
  }
});
window.soldierPreview = { stats, setup, focus,
  async sample(frames = 90) {
    const times = []; let before;
    await new Promise(resolve => {
      function frame(now) { if (before !== undefined) times.push(now - before); before = now;
        if (times.length < frames) requestAnimationFrame(frame); else resolve(); }
      requestAnimationFrame(frame);
    });
    times.sort((a, b) => a - b);
    return { ...stats(), frames, medianMs: times[Math.floor(frames * .5)], p95Ms: times[Math.floor(frames * .95)] };
  },
};
addEventListener('pagehide', event => {
  if (event.persisted) return;
  renderer.setAnimationLoop(null); people.dispose(); controls.dispose();
  floor.geometry.dispose(); floor.material.dispose(); sun.shadow.dispose(); renderer.dispose();
});
