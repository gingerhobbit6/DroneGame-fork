import { Box3, Vector3 } from 'three';
import { describe, expect, it, vi } from 'vitest';
import { instantiateAsset, prepareAssetTemplate } from '../src/render/asset-instance.js';
import { configureEquipmentPanels, positionEquipment } from '../src/render/equipment-parts.js';
import { equipmentFixture } from './support/equipment-fixtures.js';

describe('equipment rig instances', () => {
  it('retains the attachment origin and shares mesh data without sharing posed transforms', () => {
    const fixture = equipmentFixture('mast', true), template = prepareAssetTemplate(fixture.scene, fixture.spec);
    const first = instantiateAsset(template, () => {}), second = instantiateAsset(template, () => {});
    expect(first.root.children[0].position.toArray()).toEqual([0, 0, 0]);
    expect(first.parts.head.position.toArray()).toEqual([0, 1.2, 0]);
    expect(new Box3().setFromObject(first.root, true).min.toArray()).toEqual(fixture.spec.min);
    const original = second.parts.equipment.panel.children[0];
    configureEquipmentPanels(first, { panels: 4, arc: 90 });
    expect(first.parts.equipment.panelCopies).toHaveLength(4);
    expect(second.parts.equipment.panelCopies).toHaveLength(1);
    for (const panel of first.parts.equipment.panelCopies) {
      expect(panel.children[0].geometry).toBe(original.geometry);
      expect(panel.children[0].material).toBe(original.material);
    }
    first.parts.head.rotation.y = 1; expect(second.parts.head.rotation.y).toBe(0);
    first.release(); second.release(); template.dispose();
  });

  it('arranges bounded panels around the mast and only rebuilds when the settings change', () => {
    const fixture = equipmentFixture('mast', true), template = prepareAssetTemplate(fixture.scene, fixture.spec);
    const handle = instantiateAsset(template, () => {}), parts = handle.parts.equipment;
    configureEquipmentPanels(handle, { panels: 3, arc: 120 });
    const copies = [...parts.panelCopies], radius = .6 / (2 * Math.tan(Math.PI / 3)) + .11;
    expect(copies.map(panel => panel.rotation.y)).toEqual([2 * Math.PI / 3, -0, -2 * Math.PI / 3]);
    expect(copies[1].position.z).toBeCloseTo(radius);
    expect(copies[0].position.x).toBeGreaterThan(0); expect(copies[2].position.x).toBeLessThan(0);
    configureEquipmentPanels(handle, { panels: 3, arc: 120 });
    expect(parts.panelCopies).toEqual(copies);
    configureEquipmentPanels(handle, { panels: Infinity, arc: NaN });
    expect(parts.panelCopies).toHaveLength(1); expect(copies[1].parent).toBeNull();
    configureEquipmentPanels(handle, { panels: 1000000, arc: 0 });
    expect(parts.panelCopies).toHaveLength(4);
    expect(parts.panelCopies.every(panel => panel.position.toArray().every(Number.isFinite))).toBe(true);
    const disposed = vi.spyOn(copies[0].children[0].geometry, 'dispose');
    handle.release(); expect(disposed).not.toHaveBeenCalled();
    template.dispose(); expect(disposed).toHaveBeenCalledOnce();
  });

  it.each(['mast', 'fixed', 'operator'])('positions %s equipment on its own support and on a carrier', mode => {
    const fixture = equipmentFixture(mode), template = prepareAssetTemplate(fixture.scene, fixture.spec);
    const handle = instantiateAsset(template, () => {}), attachment = new Vector3(0, 8, -1.5);
    positionEquipment(handle, attachment, false);
    expect(handle.parts.equipment.support.visible).toBe(mode !== 'mast');
    expect(handle.parts.head.position.toArray()).toEqual(mode === 'mast' ? [0, 8, -1.5] : [0, 1.2, 0]);
    positionEquipment(handle, attachment, true);
    expect(handle.parts.equipment.support.visible).toBe(false);
    expect(handle.parts.head.position.toArray()).toEqual([0, mode === 'operator' ? 9.2 : 8, -1.5]);
    handle.parts.head.rotation.y = Math.PI / 2;
    const emitter = handle.parts.emitter.getWorldPosition(new Vector3());
    expect(emitter.x).toBeCloseTo(.5); expect(emitter.y).toBeCloseTo(handle.parts.head.position.y + .3);
    expect(emitter.z).toBeCloseTo(-1.5);
    handle.release(); template.dispose();
  });

  it.each(['fixed', 'operator'])('seats the visible bottom of a %s head on a measured detailed deck', mode => {
    const fixture = equipmentFixture(mode), template = prepareAssetTemplate(fixture.scene, fixture.spec);
    const handle = instantiateAsset(template, () => {});
    positionEquipment(handle, new Vector3(0, .51, -1), true, true);
    handle.root.updateMatrixWorld(true);
    expect(new Box3().setFromObject(handle.parts.head, true).min.y).toBeCloseTo(.51, 8);
    expect(handle.parts.equipment.support.visible).toBe(false);
    handle.release(); template.dispose();
  });
});

describe('equipment rig validation', () => {
  it.each([
    ['missing descriptor', fixture => { delete fixture.spec.equipment; }],
    ['unsupported mode', fixture => { fixture.spec.equipment.mode = 'anything'; }],
    ['non-finite height', fixture => { fixture.spec.equipment.mountHeight = NaN; }],
    ['missing support', fixture => { fixture.support.name = 'wrong'; }],
    ['non-sibling pivots', fixture => { fixture.head.add(fixture.support); }],
    ['wrong attachment height', fixture => { fixture.spec.equipment.mountHeight = 3; }],
    ['turned support', fixture => { fixture.support.rotation.y = .2; }],
    ['wrong articulation head', fixture => { fixture.spec.articulation.head = 'equipment_mount'; }],
    ['unattached emitter', fixture => { fixture.spec.articulation.emitter.node = null; }],
    ['non-finite panel width', fixture => { fixture.spec.equipment.panels.width = Infinity; }],
    ['non-identity panel', fixture => { fixture.panel.rotation.y = .2; }],
    ['empty head', fixture => { fixture.support.attach(fixture.panel); }],
    ['empty panel', fixture => { fixture.head.attach(fixture.panel.children[0]); }],
    ['stray geometry', fixture => { fixture.scene.attach(fixture.panel.children[0]); }],
  ])('rejects %s', (_name, mutate) => {
    const fixture = equipmentFixture('mast', true); mutate(fixture);
    // Refresh bounds so the regression exercises the rig boundary specifically.
    const bounds = new Box3().setFromObject(fixture.scene, true);
    fixture.spec.min = bounds.min.toArray(); fixture.spec.max = bounds.max.toArray();
    expect(() => prepareAssetTemplate(fixture.scene, fixture.spec)).toThrow('equipment rig');
  });

  it('rejects a non-finite aim offset before it can corrupt an instance transform', () => {
    const fixture = equipmentFixture(); fixture.spec.articulation.yawOffset = Infinity;
    expect(() => prepareAssetTemplate(fixture.scene, fixture.spec)).toThrow('yaw offset');
  });
});
