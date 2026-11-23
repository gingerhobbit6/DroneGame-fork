// The placement preview uses the same per-device adapter as live play and replay.
import { Group, Vector3 } from 'three';
import { unitDef } from '../sim/unit-config.js';
import { mountedSettings } from '../sim/vehicle-loadouts.js';
import { createStructureModel } from './structure-model.js';
import { carrierViews } from './carrier-views.js';

export function createVehicleLoadoutModel(vehicle, mounts, assets) {
  const group = new Group(); group.name = 'vehicle-loadout-preview';
  const records = mounts.map((mount, index) => {
    const def = unitDef(mount.system, mountedSettings(vehicle, mount.slot, mount.system, mount.settings));
    Object.assign(def, { vehicle, carrierId: 'preview', mountSlot: mount.slot });
    const model = createStructureModel(def, assets); group.add(model.group);
    return { nodeId: `preview-${index}`, def, pos: new Vector3(), model, heading: 0, aim: 0 };
  });
  const owners = carrierViews(records);
  return {
    group,
    sync({ position, camera, unit, visible = true }) {
      for (const s of records) {
        s.pos.copy(position);
        s.model.sync({ s, camera, unit, visible, selected: true, renderHull: owners.get(s).renderHull });
      }
    },
    dispose() { for (const s of records) s.model.dispose(); group.removeFromParent(); },
  };
}
