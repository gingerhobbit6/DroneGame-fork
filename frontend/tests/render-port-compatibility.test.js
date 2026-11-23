import { Group, PerspectiveCamera, Vector3 } from 'three';
import { afterEach, describe, expect, it, vi } from 'vitest';
import { DRONES, STRUCTURES } from '../src/sim/config/index.js';
import { carrierViews } from '../src/render/carrier-views.js';
import { createReplayAircraft } from '../src/render/replay-aircraft.js';
import { createStructureModel } from '../src/render/structure-model.js';
import { TRUE_UNIT } from '../src/render/system-parts.js';
import { OPENING_ZOOM, view } from '../src/render/view.js';

afterEach(() => { view.symbols = false; view.truth = true; view.zoom = OPENING_ZOOM; });

describe('fork rendering compatibility', () => {
  it('draws a single bearer body when a soldier carries two systems', () => {
    const first = { def: { ...STRUCTURES.rf_s, vehicle: 'foot' }, pos: new Vector3() };
    const second = { def: { ...STRUCTURES.jammer_s, vehicle: 'foot', rider: true }, pos: new Vector3() };
    const owners = carrierViews([first, second]);
    expect(owners.get(first).renderHull).toBe(true);
    expect(owners.get(second).renderHull).toBe(false);
    const model = createStructureModel(second.def);
    model.sync({ s: second, unit: TRUE_UNIT, renderHull: owners.get(second).renderHull });
    expect(model.parts.base.every(part => !part.visible)).toBe(true);
    expect(model.parts.head.visible).toBe(true);
    model.dispose();
  });

  it('keeps one hull for named vehicle mounts and hides the whole carrier in its mast view', () => {
    const first = { def: { ...STRUCTURES.radar, vehicle: 'themis', carrierId: 'shared', mountSlot: 'primary' } };
    const second = { def: { ...STRUCTURES.rf_s, vehicle: 'themis', carrierId: 'shared', mountSlot: 'sensor' } };
    const owners = carrierViews([second, first], second);
    expect(owners.get(first)).toEqual({ renderHull: true, hidden: true });
    expect(owners.get(second)).toEqual({ renderHull: false, hidden: true });
  });

  it('replays an untracked aircraft in its painted model with a fainter name tag', () => {
    view.symbols = false; view.truth = true; view.zoom = 1;
    const labels = { make: vi.fn(() => ({ style: {}, remove: vi.fn() })), place: vi.fn() };
    const parent = new Group(), aircraft = createReplayAircraft(parent, labels);
    const camera = new PerspectiveCamera(); camera.position.set(0, 1, 5); camera.lookAt(0, 1, 0);
    aircraft.show([{ u: 1, type: 'fpv', x: 0, y: 1, z: 0, ry: 0, tracked: false }], camera, 0);
    const group = parent.children[0], [painted, symbol] = group.children;
    expect(group.children).toHaveLength(2);
    expect(painted.visible).toBe(true);
    expect(symbol.visible).toBe(false);
    expect(labels.make.mock.results[0].value.style.opacity).toBe('0.5');
    expect(labels.make).toHaveBeenCalledWith(DRONES.fpv.label, expect.any(String), 'dlabel');
    aircraft.clear(); expect(parent.children).toHaveLength(0);
  });
});
