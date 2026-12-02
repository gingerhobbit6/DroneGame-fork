import { groundModelEntry } from './catalogue-frames.js';

const centres = {
  jammer: [.114, 1.07, .163], jammer_s: [.104, .85, .125],
  jammer_l: [.027, 1.31, .213], jammer_auds: [.049, 1.381, .20],
  jammer_neo: [0, 1.055, -.0385],
  jammer_mk4: [.0147, .874, .282], jammer_skywiper: [.0152, .874, .4695],
  jammer_kvertus: [.0147, .874, .428], jammer_dgmk3: [.0147, .874, .2144],
  jammer_dgtac: [.0153, .874, .5274],
};

function entry(id, title, study, dimensions, mountHeight, mode, emitter, subtitle) {
  const operator = mode === 'operator';
  const centre = centres[id] || [0, dimensions[1] / 2, .25];
  const pack = id === 'jammer_neo';
  return groundModelEntry({
    id, title, study, subtitle, origin: 'Representative', dimensions, centre, motions: [],
    exportCategory: 'equipment', representativeSystem: id === 'jammer' || id === 'jammer_s' || id === 'jammer_l',
    detailName: 'EQUIPMENT DETAIL', detailTarget: pack ? [0, 1.35, -.24] : [operator ? .1 : 0, mountHeight + (operator ? -.12 : .3), operator ? .6 : 0],
    detailPosition: pack ? [.8, 1.65, -1.4] : operator ? [.9, mountHeight + .3, 1.5] : [1.3, mountHeight + .35, 1.9],
    equipment: { head: 'equipment_head', support: 'equipment_mount', mountHeight, mode },
    articulation: { head: 'equipment_head', spin: null, yawOffset: 0,
      emitter: { node: 'equipment_head', position: emitter, kind: 'beam' } },
  });
}

// Explicit metadata is copied after the framing helper, which intentionally only
// handles camera and collection fields for the older vehicle studies.
function equipment(...args) {
  const item = entry(...args), [, , , , mountHeight, mode, emitter] = args;
  return { ...item,
    equipment: { head: 'equipment_head', support: 'equipment_mount', mountHeight, mode },
    articulation: { head: 'equipment_head', spin: null, yawOffset: 0,
      emitter: { node: 'equipment_head', position: emitter, kind: 'beam' } },
  };
}

export const JAMMING_ASSETS = Object.fromEntries([
  equipment('jammer', 'Portable tripod jammer', 94, [1.48, 2.14, 1.11], 1.5, 'mast', [0, .32, .11], 'Generic two-cover portable exterior'),
  equipment('jammer_s', 'Compact tripod jammer', 95, [1.20, 1.70, .88], 1.3, 'mast', [0, .20, .11], 'Generic single-cover portable exterior'),
  equipment('jammer_l', 'Fixed-site jammer array', 96, [1.65, 2.62, 1.41], 1.7, 'mast', [0, .4, .46], 'DroneCannon-inspired representative array'),
  equipment('jammer_auds', 'AUDS RF inhibitor', 97, [1.61, 2.77, 1.33], 1.6, 'mast', [.29, .63, .708], 'Early photographic cylindrical antenna layout'),
  equipment('jammer_neo', 'Kirintec K-CEMA NEO', 98, [.58, 2.11, .525], 1.5, 'operator', [0, .35, -.24], 'Published-size chassis with illustrative operator'),
  equipment('jammer_mk4', 'DroneShield DroneGun Mk4', 99, [.608, 1.748, .913], 1.5, 'operator', [0, -.049, .732], 'Ribbed handheld pistol and original operator'),
  equipment('jammer_skywiper', 'EDM4S SkyWiper', 100, [.609, 1.748, 1.288], 1.5, 'operator', [.19, -.17, 1.112], 'Flared and cylindrical covers from maker photographs'),
  equipment('jammer_kvertus', 'Kvertus AD G-6+', 101, [.608, 1.748, 1.205], 1.5, 'operator', [.10, -.03, 1.03], 'Moulded case, carry handle and lower battery'),
  equipment('jammer_dgmk3', 'DroneShield DroneGun MkIII', 102, [.608, 1.748, .777], 1.5, 'operator', [0, -.067, .598], 'Original 2019 compact exterior'),
  equipment('jammer_dgtac', 'DroneShield DroneGun Tactical', 103, [.609, 1.748, 1.403], 1.5, 'operator', [.19, -.015, 1.19], 'Open front frame and triangular antenna cover'),
].map(asset => [asset.id, asset]));
