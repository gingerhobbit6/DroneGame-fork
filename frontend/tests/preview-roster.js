import { DRONES } from '../src/sim/config/drones.js';
import { FIELD_SYSTEMS } from '../src/sim/config/field-systems.js';
import { STRUCTURES } from '../src/sim/config/systems.js';

export const CREWED_IDS = ['dauphin', 'chinook', 'merlin', 'a400m', 'typhoon', 'boeing747'];
export const PROJECTILE_IDS = ['camm', 'amraam', 'starstreak', 'lmm', 'coyote2', 'frankenburg_mk1', 'sting', 'p1sun', 'dronehunter', 'merops'];
export const AIRCRAFT_IDS = ['apache', ...CREWED_IDS, ...Object.keys(DRONES)].sort();

// These default factory depictions have platforms without mobile: 'vehicle'.
// Verified pallet/skid references may replace their old placeholder trailers.
const platformDepictions = [
  'missile_rr', 'missile_hvm', 'missile_skysabre', 'interceptor_s', 'interceptor_l',
  'missile', 'missile_l', 'missile_paladin', 'gun_l',
];
// The field equipment added in Bombadil main still uses its procedural artwork.
export const SYSTEM_IDS = Object.keys(STRUCTURES).filter(id => !Object.hasOwn(FIELD_SYSTEMS, id)).sort();
export const MOUNTED_SYSTEM_IDS = [...new Set([
  ...SYSTEM_IDS.filter(id => STRUCTURES[id].mobile === 'vehicle'),
  ...platformDepictions,
])].sort();
// The original export for THeMIS is stored under its earlier name, mule.
export const NEW_CARRIER_IDS = ['boxer', 'mansv', 'landrover', 'jackal', 'foxhound', 'van', 'lorry'].sort();
export const PATROL_IDS = ['mule', 'hilux', 'patria', ...NEW_CARRIER_IDS].sort();
export const EQUIPMENT_IDS = SYSTEM_IDS.filter(id => !MOUNTED_SYSTEM_IDS.includes(id));
export const EXPECTED_MODEL_IDS = [...AIRCRAFT_IDS, ...PATROL_IDS, ...SYSTEM_IDS, ...PROJECTILE_IDS].sort();

export const ADDITIONAL_MOUNTED_IDS = MOUNTED_SYSTEM_IDS.filter(id => ![
  'gun_skyranger', 'gun_gepard', 'missile_hvm', 'missile_skysabre',
].includes(id));
