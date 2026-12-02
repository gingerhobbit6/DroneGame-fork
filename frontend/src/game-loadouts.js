// Placement settings belong to the chosen device, while a vehicle slot supplies
// its support height and panel limit. The same assignments feed preview and command.
import { defaultSlot } from './sim/config/index.js';
import { cleanSettings, fieldsFor, setSetting, unitDef } from './sim/unit-config.js';
import { mountedSettings } from './sim/vehicle-loadouts.js';

export function createLoadouts(changed) {
  const loadouts = {};
  const packMounts = {};
  let fromPack = [];
  const loadoutFor = id => (loadouts[id] ??= {});
  function assignments(id, vehicle, mounts) {
    return (mounts ?? [{ slot: defaultSlot(vehicle, id), system: id }]).map(mount => ({
      slot: mount.slot, system: mount.system,
      settings: mountedSettings(vehicle, mount.slot, mount.system,
        { ...loadoutFor(mount.system), ...packMounts[mount.system], ...mount.settings }),
    }));
  }
  return {
    loadoutFor, assignments,
    setLoadout(id, field, value) {
      if (fieldsFor(id).includes(field)) {
        setSetting(loadoutFor(id), field, id, value);
        if (field.key === 'mount') delete packMounts[id];
      }
      changed();
    },
    usePackLoadouts(lines) {
      for (const id of fromPack) { delete loadouts[id]; delete packMounts[id]; }
      fromPack = (lines ?? []).map(line => line.id);
      for (const line of lines ?? []) {
        loadouts[line.id] = cleanSettings(line.id, line.settings);
        // Pack settings also serve vehicle fits. Preserve a valid short roof
        // height separately from the ground-mast minimum shown by ordinary tools.
        if (Number.isFinite(line.settings?.mount)) packMounts[line.id] = { mount: line.settings.mount };
      }
      changed();
    },
    definition(id, vehicle, mounts) {
      if (!vehicle) return unitDef(id, cleanSettings(id, loadoutFor(id)));
      const first = assignments(id, vehicle, mounts)[0];
      return Object.assign(unitDef(first.system, first.settings), { vehicle, mountSlot: first.slot });
    },
  };
}
