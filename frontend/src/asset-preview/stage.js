import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { ASSETS } from './catalogue.js';

export const VIEWS = ASSETS.apache.views;

// A narrow screen needs the same horizontal field of view. Closer desktop
// compositions can reserve extra width; detail presets remain close-ups.
export const framingScale = (aspect, fitAspect = 1) => Number.isFinite(aspect) && aspect > 0 ? Math.max(1, fitAspect / aspect) : 1;
export function fitViewPosition(name, aspect, asset = ASSETS.apache) {
  const preset = asset.views[name];
  if (!preset) throw new Error('Unknown camera view.');
  const target = new THREE.Vector3().fromArray(preset.target);
  const offset = new THREE.Vector3().fromArray(preset.position).sub(target);
  return target.addScaledVector(offset, name === 'detail' ? 1 : framingScale(aspect, preset.fitAspect ?? 1));
}

export function groundPlacement(bounds, unit, minimumY = bounds.min.y) {
  return { floorY: Math.min(bounds.min.y, minimumY) - 0.025 * unit, lightTarget: bounds.getCenter(new THREE.Vector3()) };
}

export function createStage(canvas, reducedMotion, asset = ASSETS.apache) {
  const unit = asset.scale;
  const lightTarget = new THREE.Vector3().fromArray(asset.lightTarget ?? [0, 0, 0]);
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, powerPreference: 'high-performance' });
  renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFShadowMap;
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.2;
  const scene = new THREE.Scene();
  scene.background = new THREE.Color(0xe7e4de);
  scene.fog = new THREE.Fog(0xe7e4de, 65 * unit, 150 * unit);
  const pmrem = new THREE.PMREMGenerator(renderer), room = new RoomEnvironment();
  const environment = pmrem.fromScene(room, 0.06);
  scene.environment = environment.texture;
  scene.environmentIntensity = 0.75;
  room.dispose(); pmrem.dispose();

  const camera = new THREE.PerspectiveCamera(42, 1, 0.1 * unit, 200 * unit);
  const controls = new OrbitControls(camera, canvas);
  controls.enableDamping = !reducedMotion;
  controls.dampingFactor = 0.08;
  controls.minDistance = asset.minDistance;
  controls.maxDistance = asset.maxDistance;
  controls.maxPolarAngle = Math.PI / 2 - 0.025;
  controls.target.fromArray(asset.views.quarter.target);
  controls.listenToKeyEvents(canvas);
  camera.position.fromArray(asset.views.quarter.position);
  controls.update();

  const floor = new THREE.Mesh(new THREE.PlaneGeometry(300 * unit, 300 * unit), new THREE.MeshStandardMaterial({ color: 0xdcd8d0, roughness: 1, metalness: 0 }));
  floor.rotation.x = -Math.PI / 2;
  floor.position.y = -0.025 * unit;
  floor.receiveShadow = true;
  scene.add(floor);
  const key = new THREE.DirectionalLight(0xfff6e3, 3.2);
  key.position.set(8, 16, 10).multiplyScalar(unit).add(lightTarget);
  key.target.position.copy(lightTarget);
  key.castShadow = true;
  key.shadow.mapSize.set(2048, 2048);
  Object.assign(key.shadow.camera, { left: -12 * unit, right: 12 * unit, top: 12 * unit, bottom: -12 * unit, near: unit, far: 50 * unit });
  key.shadow.camera.updateProjectionMatrix();
  key.shadow.normalBias = 0.025 * unit;
  key.shadow.bias = -0.0002;
  key.shadow.radius = 3;
  const fill = new THREE.DirectionalLight(0xdce5ee, 1.0);
  fill.position.set(-9, 5, -3).multiplyScalar(unit).add(lightTarget);
  fill.target.position.copy(lightTarget);
  const rim = new THREE.DirectionalLight(0xfff5dd, 1.5);
  rim.position.set(-2, 9, -12).multiplyScalar(unit).add(lightTarget);
  rim.target.position.copy(lightTarget);
  scene.add(key, key.target, fill, fill.target, rim, rim.target, new THREE.HemisphereLight(0xffffff, 0x877d69, 0.5));

  function setModelBounds(bounds, minimumY) {
    if (!asset.groundToModel) return;
    const placement = groundPlacement(bounds, unit, minimumY);
    floor.position.y = placement.floorY;
    const offset = placement.lightTarget.clone().sub(lightTarget);
    for (const light of [key, fill, rim]) {
      light.position.add(offset);
      light.target.position.copy(placement.lightTarget);
    }
    lightTarget.copy(placement.lightTarget);
  }

  let transition = null, activeView = 'quarter', viewAspect = asset.views.quarter.fitAspect ?? 1;
  const startPosition = new THREE.Vector3(), startTarget = new THREE.Vector3();
  const endPosition = new THREE.Vector3(), endTarget = new THREE.Vector3();
  function setView(name, instant = false) {
    const preset = asset.views[name];
    if (!preset) throw new Error('Unknown camera view.');
    activeView = name;
    viewAspect = preset.fitAspect ?? 1;
    // Remove residual orbit damping before taking a fresh transition origin.
    controls.enableDamping = false;
    controls.update();
    startPosition.copy(camera.position); startTarget.copy(controls.target);
    endPosition.copy(fitViewPosition(name, camera.aspect, asset)); endTarget.fromArray(preset.target);
    if (instant || reducedMotion) {
      camera.position.copy(endPosition); controls.target.copy(endTarget);
      controls.update(); transition = null; controls.enableDamping = !reducedMotion;
    } else transition = 0;
  }
  controls.addEventListener('start', () => { activeView = null; transition = null; controls.enableDamping = !reducedMotion; });
  const resize = () => {
    const { width, height } = canvas.getBoundingClientRect();
    if (width <= 0 || height <= 0) return;
    const previousScale = framingScale(camera.aspect, viewAspect);
    camera.aspect = width / height;
    const scale = framingScale(camera.aspect);
    controls.maxDistance = asset.maxDistance * scale;
    camera.far = 200 * unit * scale;
    scene.fog.near = 65 * unit * scale; scene.fog.far = 150 * unit * scale;
    camera.updateProjectionMatrix();
    renderer.setSize(width, height, false);
    if (activeView) setView(activeView, true);
    else {
      // Keep a manually chosen angle, target and apparent zoom through rotation
      // of the device. Do not snap an orbit back to a preset on window resize.
      const offset = camera.position.clone().sub(controls.target);
      offset.setLength(THREE.MathUtils.clamp(offset.length() * framingScale(camera.aspect, viewAspect) / previousScale, controls.minDistance, controls.maxDistance));
      camera.position.copy(controls.target).add(offset);
      controls.update();
    }
  };
  const observer = new ResizeObserver(resize);
  observer.observe(canvas);
  resize();
  return {
    renderer, scene, camera, controls, setView, setModelBounds,
    draw(delta) {
      if (transition !== null) {
        transition = Math.min(1, transition + delta / 0.7);
        const eased = transition * transition * (3 - 2 * transition);
        camera.position.lerpVectors(startPosition, endPosition, eased);
        controls.target.lerpVectors(startTarget, endTarget, eased);
        if (transition === 1) { transition = null; controls.enableDamping = !reducedMotion; }
      }
      controls.update();
      renderer.render(scene, camera);
    },
    dispose() {
      observer.disconnect(); controls.dispose();
      floor.geometry.dispose(); floor.material.dispose();
      key.shadow.map?.dispose(); environment.dispose(); renderer.dispose();
    },
  };
}
