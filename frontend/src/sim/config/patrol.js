// A foot patrol and the vehicles that escort it. Every number here is a labelled assumption, not a real unit's figures, and each
// can be changed in the Sources tab. See docs/PATROL_MODE.md.
//
// walkSpeed: how fast the group walks its route (m/s). escortGap: how far apart a new vehicle keeps from the last, along the route (m).
// groupSize: how many soldiers walk in the patrol. spacing: metres between soldiers in the formation. endDelay: seconds the patrol
// waits at the end of its route before it walks back.
import { MOUNT_CLASSES, carriesMount } from './vehicle-mounts.js';

export const PATROL = {
  foot: {
    name: 'Foot patrol', walkSpeed: 1.4, driveSpeed: 8, escortGap: 40, groupSize: 12, spacing: 5, endDelay: 60,
    // the column a new patrol gets: gap is metres along the route, ahead of the lead soldier or (negative) behind; side is metres to
    // the right of the way it faces, or (negative) to the left
    column: [{ vehicle: 'hilux', system: 'radar_a800', gap: 40, side: 0 }, { vehicle: 'patria', system: 'missile_rr', gap: -40, side: 0 }],
    desc: 'Soldiers walking a route to its end and back, escorted by vehicles carrying sensors and weapons. The patrol halts while a weapon is engaging.',
  },
  // How the enemy finds a patrol (sim/hunt.js). sightRange: how far a spotter's camera picks out the patrol, with a clear line of sight
  // (m). strikeSight: how far a strike drone with a video link sees it for itself (m). holdRadius: how far from the corridor's middle
  // a strike with no fix circles, waiting for one (m). holdTime: how long it can wait before it must turn for home (s).
  enemy: {
    name: 'Enemy search', sightRange: 3500, strikeSight: 500, holdRadius: 400, holdTime: 600,
    desc: 'Strikes home on the last fix a spotter passed them, which goes stale when the spotter is jammed, shot down or loses sight. A drone with a camera sees the patrol for itself when close.',
  },
};

// The vehicles a patrol can bring, from their published sizes. carries: the heaviest class of system it takes (MOUNTS). mast: how
// high its system's antenna or sensor stands, in metres, an ASSUMPTION from photos of vehicle-mounted kit. armour: a strike does
// 1 / armour of its damage to a system on it, as armour keeps out the blast and fragments that wreck a soft vehicle: an ASSUMPTION.
// Named positions and collective clearance rules live in vehicle-mounts.js.
// The class values remain descriptive; compatibility is decided per actual slot.
const WATCHING = ['radar', 'rf', 'camera', 'jammer', 'interceptor'];
export const PATROL_VEHICLES = {
  patria: { name: 'Patria 6x6', carries: 3, mast: 3.5, armour: 2, desc: 'Armoured six-wheeler, 7.5 by 2.9 m, over 100 km/h on roads. One main equipment mount and two compact sensor positions; large equipment reserves nearby space.' },
  boxer: { name: 'Boxer', carries: 3, mast: 3.5, armour: 3, desc: 'Armoured eight-wheeler with a mission module, about 7.93 by 2.99 m. Carries light, medium or heavy systems; protection and mounting height are game assumptions.' },
  mansv: { name: 'MAN SV 6-tonne', carries: 3, mast: 4, desc: 'HX60 four-wheel-drive cargo truck, about 7.97 by 2.55 m, with a dropside load bed. Carries light, medium or heavy systems.' },
  lorry: { name: 'DAF LF box lorry', carries: 3, mast: 4.5, kinds: WATCHING, paint: 0xe8e9e5, desc: 'White box lorry, represented by a 9.1 by 2.55 m body. A surveillance conversion for sensors, jammers and interceptor drones; no gun or missile launcher.' },
  hilux: { name: 'Toyota Hilux', carries: 2, mast: 3, desc: 'Double-cab pickup, 5.3 by 1.9 m, its system on the load bed. Carries light and medium systems.' },
  landrover: { name: 'Land Rover Wolf', carries: 2, mast: 3, desc: 'Defender 110 utility truck, about 4.55 by 1.79 m, represented with a short canvas cab and open bed. Carries light and medium systems.' },
  jackal: { name: 'Supacat Jackal 2', carries: 2, mast: 3, desc: 'Open-topped four-wheel weapons carrier, about 5.39 by 2.0 m, with a roll cage. Carries light and medium systems; exposed equipment gets no armour bonus.' },
  foxhound: { name: 'Foxhound', carries: 2, mast: 3.5, armour: 2, desc: 'Protected patrol vehicle, about 5.32 by 2.1 m and 2.35 m high, with roof-mounted equipment. Carries light and medium systems.' },
  van: { name: 'Ford Transit van', carries: 2, mast: 3.5, kinds: WATCHING, paint: 0xf0f0ed, desc: 'White long, high-roof panel van, about 5.98 by 2.06 m. A surveillance conversion for light or medium sensors, jammers and interceptor drones; no gun or missile launcher.' },
  themis: { name: 'Milrem THeMIS', carries: 1, mast: 2, desc: 'A representative tracked carrier in the Milrem THeMIS class, about 2.5 by 2.0 m. One light main equipment mount and one compact sensor position are game assumptions, not payload certification.' },
};

// Public compatibility roster retained for catalogue callers. The shared layout
// is authoritative, including a single compact EchoGuard panel on a small slot.
export const MOUNTS = MOUNT_CLASSES;
export const MAX_ESCORTS = 6; // MAX_ESCORTS in backend/app/schemas.py
export const MAX_ESCORT_GAP = 200; // metres
export const MAX_ESCORT_SIDE = 100; // metres: MAX_ESCORT_SIDE in backend/app/schemas.py

// Legacy saves use mule; public lists and newly captured layouts use themis.
export const RENAMED_VEHICLES = { mule: 'themis' };
export const vehicleId = id => Object.hasOwn(RENAMED_VEHICLES, id ?? '') ? RENAMED_VEHICLES[id] : id;
Object.defineProperty(PATROL_VEHICLES, 'mule', { value: PATROL_VEHICLES.themis });

// A soldier can carry two hand-held systems without consuming a pack vehicle.
export const ON_FOOT = {
  foot: { name: 'Soldier on foot', takes: ['rf_rfpatrol', 'rf_chuyka', 'gun_shotgun', 'gun_droneround'], mast: 1.5, desc: 'A soldier carrying a hand-held detector, shotgun or rifle with Drone Round.' },
};
export const ESCORT_CARRIERS = { ...PATROL_VEHICLES, ...ON_FOOT };
Object.defineProperty(ESCORT_CARRIERS, 'mule', { value: PATROL_VEHICLES.themis });
export const escortCarries = (carrier, id) => Object.hasOwn(ON_FOOT, carrier ?? '')
  ? ON_FOOT[carrier].takes.includes(id) : carriesMount(carrier, id);
export const MAX_ON_VEHICLE = 4; // named mounting positions remain the limit
export const MAX_ON_FOOT = 2;
export const MAX_FOOT_BEARERS = 24; // backend/app/schemas.py
export const PATROL_TYPES = {
  dismounted: { name: 'Dismounted', takes: ['themis', 'foot'], spacing: [2, 30] },
  mounted: { name: 'Mounted', takes: Object.keys(PATROL_VEHICLES), spacing: [10, 80] },
  mixed: { name: 'Mixed', takes: [...Object.keys(PATROL_VEHICLES), 'foot'], spacing: [2, 30], older: true },
};
