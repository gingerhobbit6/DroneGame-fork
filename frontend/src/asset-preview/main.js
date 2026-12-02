import './studio.css';
import { advanceRotors, disposeModel, loadAsset, wireframeController } from './model.js';
import { createStage } from './stage.js';
import { ASSETS, ASSET_GROUPS, assetForLocation } from './catalogue.js';

const asset = assetForLocation(location.pathname, location.search);
const element = (id) => document.getElementById(id);
const canvas = element('model-canvas');
const panel = element('load-state');
const message = element('load-message');
const buttons = [...document.querySelectorAll('.controls button')];
const viewButtons = [...document.querySelectorAll('[data-view]')];
const reducedMotion = matchMedia('(prefers-reduced-motion: reduce)').matches;
const motionButton = element('rotors'), hasMotion = asset.motions.length > 0;
let model = null, stage = null, loading = false, failedContext = false;
let rotors = false, wireframe = false, applyWireframe = null, selectedView = 'quarter';
let last = performance.now();

document.title = `${asset.title} · Bombadil`;
element('asset-title').firstChild.textContent = asset.title;
element('asset-subtitle').textContent = asset.subtitle;
element('study-number').textContent = `MODEL STUDIES / ${asset.study}`;
element('motion-label').textContent = asset.control;
motionButton.hidden = !hasMotion;
document.querySelector('[data-view="detail"]').textContent = asset.detail;
if (asset.detailLabel) document.querySelector('[data-view="detail"]').setAttribute('aria-label', asset.detailLabel);
document.querySelector('main').setAttribute('aria-label', `${asset.title} model inspection`);
canvas.setAttribute('aria-label', `Interactive ${asset.title}. Drag to orbit, scroll to zoom, or use the view buttons.`);
const modelSelect = element('asset-select');
modelSelect.replaceChildren(...ASSET_GROUPS.map(({ label, entries }) => {
  const group = document.createElement('optgroup'); group.label = label;
  for (const entry of entries) {
    const option = document.createElement('option');
    option.value = entry.id; option.textContent = entry.title;
    group.append(option);
  }
  return group;
}));
modelSelect.value = asset.id;
element('asset-select').addEventListener('change', (event) => {
  if (Object.hasOwn(ASSETS, event.target.value)) location.assign(ASSETS[event.target.value].href);
});

function showFailure(text) {
  panel.hidden = false;
  panel.classList.add('error');
  message.textContent = text;
  element('retry').hidden = false;
  element('asset-status').textContent = 'Preview unavailable';
  document.body.classList.remove('ready');
  buttons.forEach((button) => { button.disabled = true; });
}

function setView(name, instant = false) {
  if (!asset.views[name]) throw new Error('Unknown camera view.');
  if (!stage) return;
  stage.setView(name, instant);
  selectedView = name;
  viewButtons.forEach((button) => button.setAttribute('aria-pressed', String(button.dataset.view === name)));
  element('view-name').textContent = asset.views[name].name;
}

function setRotors(enabled) {
  rotors = hasMotion && Boolean(enabled);
  element('rotors').setAttribute('aria-pressed', String(rotors));
}

function setWireframe(enabled) {
  wireframe = Boolean(enabled);
  applyWireframe?.(wireframe);
  element('wireframe').setAttribute('aria-pressed', String(wireframe));
}

async function load() {
  if (loading) return;
  loading = true;
  panel.hidden = false;
  panel.classList.remove('error');
  message.textContent = 'Preparing the model…';
  element('retry').hidden = true;
  buttons.forEach((button) => { button.disabled = true; });
  try {
    const loaded = await loadAsset(asset.id, (event) => {
      if (!failedContext && event.lengthComputable) message.textContent = `Loading model · ${Math.round(event.loaded / event.total * 100)}%`;
    });
    if (failedContext) { disposeModel(loaded.root); return; }
    if (model) { stage.scene.remove(model.root); disposeModel(model.root); }
    model = loaded;
    stage.scene.add(model.root);
    stage.setModelBounds(model.bounds, model.sweptMinY);
    applyWireframe = wireframeController(model.materials);
    setWireframe(wireframe);
    panel.hidden = true;
    element('asset-status').textContent = 'LIVE 3D MODEL';
    element('model-statistics').textContent = `${Math.round(model.triangles).toLocaleString('en-GB')} triangles · ${model.materialCount} materials`;
    document.body.classList.add('ready');
    buttons.forEach((button) => { button.disabled = button === motionButton && !hasMotion; });
  } catch (error) {
    console.error(`${asset.title} preview:`, error);
    if (!failedContext) showFailure(`The model could not be loaded. Check that the ${asset.title} model has been built, then try again.`);
  } finally { loading = false; }
}

// Small inspection API for repeatable browser QA; it never changes game state.
window.assetPreview = {
  get ready() { return !!model && !loading && !failedContext; },
  get state() { return { asset: asset.id, rotors, wireframe, view: selectedView, loading, reducedMotion }; },
  get rotorAngles() { return model ? Object.fromEntries(model.motions.map(({ key, object, axis }) => [key, object.rotation[axis]])) : null; },
  setView, setRotors, setWireframe,
  getStats() {
    return model && stage ? {
      triangles: model.triangles, meshes: model.meshCount, materials: model.materialCount,
      drawCalls: stage.renderer.info.render.calls,
      dimensions: model.size.toArray(),
      geometries: stage.renderer.info.memory.geometries, textures: stage.renderer.info.memory.textures,
    } : null;
  },
};
if (asset.id === 'apache') window.apachePreview = window.assetPreview;

viewButtons.forEach((button) => button.addEventListener('click', () => setView(button.dataset.view)));
element('rotors').addEventListener('click', () => setRotors(!rotors));
element('wireframe').addEventListener('click', () => setWireframe(!wireframe));
element('retry').addEventListener('click', () => { if (failedContext || !stage) location.reload(); else load(); });
canvas.addEventListener('webglcontextlost', (event) => {
  event.preventDefault();
  failedContext = true;
  stage?.renderer.setAnimationLoop(null);
  showFailure('The graphics connection was interrupted. Try again to restart the preview.');
});
canvas.addEventListener('keydown', (event) => {
  if (!stage || !['+', '=', '-'].includes(event.key)) return;
  event.preventDefault();
  stage.controls.dispatchEvent({ type: 'start' });
  const multiplier = event.key === '-' ? 1.12 : 1 / 1.12;
  const offset = stage.camera.position.clone().sub(stage.controls.target);
  offset.setLength(Math.min(stage.controls.maxDistance, Math.max(stage.controls.minDistance, offset.length() * multiplier)));
  stage.camera.position.copy(stage.controls.target).add(offset);
});

try {
  stage = createStage(canvas, reducedMotion, asset);
  stage.controls.addEventListener('start', () => {
    selectedView = 'orbit';
    viewButtons.forEach((button) => button.setAttribute('aria-pressed', 'false'));
    element('view-name').textContent = 'FREE ORBIT';
  });
  stage.renderer.setAnimationLoop((now) => {
    const delta = Math.min(Math.max((now - last) / 1000, 0), 0.05);
    last = now;
    if (document.hidden) return;
    if (model && rotors) advanceRotors(model, delta);
    stage.draw(delta);
  });
  load();
} catch (error) {
  console.error(`${asset.title} renderer:`, error);
  showFailure('This browser could not start the 3D preview. Enable hardware acceleration and try again.');
}
