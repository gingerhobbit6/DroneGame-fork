// @vitest-environment jsdom
import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { Box3, Group, Vector3 } from 'three';
import { ASSETS, ASSET_GROUPS } from '../src/asset-preview/catalogue.js';
import { EXPECTED_MODEL_IDS } from './preview-roster.js';

const fake = vi.hoisted(() => ({ load: vi.fn(), dispose: vi.fn(), advance: vi.fn(), wireframe: vi.fn(), stage: vi.fn() }));
vi.mock('../src/asset-preview/model.js', () => ({
  loadAsset: fake.load, disposeModel: fake.dispose, advanceRotors: fake.advance, wireframeController: fake.wireframe,
}));
vi.mock('../src/asset-preview/stage.js', () => ({ createStage: fake.stage }));

const html = readFileSync(join(import.meta.dirname, '../drones.html'), 'utf8').split('<body>')[1].split('</body>')[0];
let stage;
function modelFor(id) {
  const root = new Group(), motions = ASSETS[id].motions.map((motion) => ({ ...motion, object: new Group() }));
  return { root, motions, triangles: 120, materialCount: 1, materials: new Set(), size: new Vector3(1, 1, 1), sweptMinY: 0.5, bounds: new Box3(new Vector3(-0.5, 0.5, -0.5), new Vector3(0.5, 1.5, 0.5)) };
}

beforeEach(() => {
  vi.resetModules();
  Object.values(fake).forEach((mock) => mock.mockReset());
  document.body.innerHTML = html;
  history.replaceState({}, '', '/drones.html?asset=geran3');
  vi.stubGlobal('matchMedia', vi.fn(() => ({ matches: true })));
  stage = {
    scene: { add: vi.fn(), remove: vi.fn() },
    renderer: { setAnimationLoop: vi.fn() },
    controls: { addEventListener: vi.fn() },
    setView: vi.fn(), setModelBounds: vi.fn(),
  };
  fake.stage.mockReturnValue(stage);
  fake.load.mockResolvedValue(modelFor('geran3'));
  fake.wireframe.mockReturnValue(vi.fn());
});

afterEach(() => {
  vi.unstubAllGlobals(); vi.restoreAllMocks();
  delete window.assetPreview; delete window.apachePreview;
  document.body.innerHTML = '';
});

describe('aircraft studio controls and failures', () => {
  it('lists the complete catalogue and offers no motion switch for the jet', async () => {
    await import('../src/asset-preview/main.js');
    await vi.waitFor(() => expect(window.assetPreview.ready).toBe(true));
    const select = document.getElementById('asset-select'), motion = document.getElementById('rotors');
    expect([...select.options].map(({ value, textContent }) => [value, textContent])).toEqual(ASSET_GROUPS.flatMap(({ entries }) => entries.map(({ id, title }) => [id, title])));
    expect([...select.children].map(({ label }) => label)).toEqual([
      'Vehicles', 'Sensors', 'China', 'Commercial off the shelf', 'Russia', 'Iran', 'Generic drones', 'Ground systems', 'Helicopter', 'Aeroplane', 'Missiles', 'Interceptor drones',
    ]);
    expect(select.getAttribute('aria-label')).toBe('Choose model');
    expect(select.options).toHaveLength(EXPECTED_MODEL_IDS.length);
    expect(select.value).toBe('geran3');
    expect(motion.hidden).toBe(true); expect(motion.disabled).toBe(true);
    window.assetPreview.setRotors(true);
    expect(window.assetPreview.state.rotors).toBe(false);
    expect(window.assetPreview.rotorAngles).toEqual({});
  });

  it('keeps KVN animation paused initially and controls all four rotors together', async () => {
    history.replaceState({}, '', '/drones.html?asset=kvn');
    fake.load.mockResolvedValue(modelFor('kvn'));
    await import('../src/asset-preview/main.js');
    await vi.waitFor(() => expect(window.assetPreview.ready).toBe(true));
    const motion = document.getElementById('rotors');
    expect(motion.hidden).toBe(false); expect(motion.disabled).toBe(false);
    expect(window.assetPreview.state.rotors).toBe(false);
    expect(Object.keys(window.assetPreview.rotorAngles)).toEqual(['rotor_fl', 'rotor_fr', 'rotor_rl', 'rotor_rr']);
    motion.click();
    expect(window.assetPreview.state.rotors).toBe(true);
    expect(motion.getAttribute('aria-pressed')).toBe('true');
  });

  it('grounds the loaded compact aircraft without changing its authored transform', async () => {
    history.replaceState({}, '', '/drones.html?asset=mini4pro');
    const loaded = modelFor('mini4pro');
    fake.load.mockResolvedValue(loaded);
    await import('../src/asset-preview/main.js');
    await vi.waitFor(() => expect(window.assetPreview.ready).toBe(true));
    expect(stage.setModelBounds).toHaveBeenCalledWith(loaded.bounds, loaded.sweptMinY);
    expect(loaded.root.position.toArray()).toEqual([0, 0, 0]);
    expect(loaded.root.scale.toArray()).toEqual([1, 1, 1]);
  });

  it.each([
    ['hilux', 4], ['patria', 6], ['mule', 0], ['gun_skyranger', 8], ['gun_gepard', 0], ['missile_hvm', 0], ['missile_skysabre', 8],
    ['missile_rr', 4], ['laser_rfdew', 4], ['interceptor_s', 2], ['missile', 0], ['missile_l', 0], ['missile_paladin', 0], ['gun_l', 0],
  ])('offers appropriate motion controls for %s', async (id, count) => {
    history.replaceState({}, '', `/drones.html?asset=${id}`);
    fake.load.mockResolvedValue(modelFor(id));
    await import('../src/asset-preview/main.js');
    await vi.waitFor(() => expect(window.assetPreview.ready).toBe(true));
    const motion = document.getElementById('rotors');
    expect(motion.hidden).toBe(count === 0); expect(motion.disabled).toBe(count === 0);
    expect(Object.keys(window.assetPreview.rotorAngles)).toHaveLength(count);
    expect(document.getElementById('study-number').textContent).toContain('MODEL STUDIES');
    if (count) {
      expect(motion.textContent).toContain('Spin wheels'); motion.click();
      expect(window.assetPreview.state.rotors).toBe(true);
    } else {
      window.assetPreview.setRotors(true);
      expect(window.assetPreview.state.rotors).toBe(false);
    }
  });

  it('shows a missing asset error and recovers when Retry loads the built file', async () => {
    history.replaceState({}, '', '/drones.html?asset=orlan10');
    vi.spyOn(console, 'error').mockImplementation(() => {});
    fake.load.mockReset().mockRejectedValueOnce(new Error('HTTP 404')).mockResolvedValueOnce(modelFor('orlan10'));
    await import('../src/asset-preview/main.js');
    await vi.waitFor(() => expect(window.assetPreview.state.loading).toBe(false));
    expect(window.assetPreview.ready).toBe(false);
    expect(document.getElementById('load-message').textContent).toContain('Orlan-10 model has been built');
    const retry = document.getElementById('retry');
    expect(retry.hidden).toBe(false);
    retry.click();
    await vi.waitFor(() => expect(window.assetPreview.ready).toBe(true));
    expect(document.getElementById('load-state').hidden).toBe(true);
    expect(document.getElementById('rotors').disabled).toBe(false);
  });

  it.each(['success', 'failure'])('does not let a late download %s undo a graphics-context failure', async (result) => {
    let resolve, reject;
    vi.spyOn(console, 'error').mockImplementation(() => {});
    fake.load.mockReturnValue(new Promise((done, fail) => { resolve = done; reject = fail; }));
    await import('../src/asset-preview/main.js');
    document.getElementById('model-canvas').dispatchEvent(new Event('webglcontextlost', { cancelable: true }));
    const model = modelFor('geran3');
    if (result === 'success') resolve(model);
    else reject(new Error('HTTP 404'));
    await vi.waitFor(() => expect(window.assetPreview.state.loading).toBe(false));
    if (result === 'success') expect(fake.dispose).toHaveBeenCalledWith(model.root);
    else expect(fake.dispose).not.toHaveBeenCalled();
    expect(stage.scene.add).not.toHaveBeenCalled();
    expect(stage.renderer.setAnimationLoop).toHaveBeenCalledWith(null);
    expect(window.assetPreview.ready).toBe(false);
    expect(document.getElementById('load-message').textContent).toContain('graphics connection');
  });
});
