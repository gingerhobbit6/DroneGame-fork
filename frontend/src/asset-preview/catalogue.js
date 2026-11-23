import { CHINA_ASSETS } from './catalogue-china.js';
import { COTS_ASSETS } from './catalogue-cots.js';
import { IRAN_ASSETS } from './catalogue-iran.js';
import { VEHICLE_ASSETS } from './catalogue-vehicles.js';
import { SYSTEM_VEHICLE_ASSETS } from './catalogue-vehicle-systems.js';
import { MOUNTED_ASSETS } from './catalogue-mounted.js';
import { CARRIER_ASSETS } from './catalogue-carriers.js';
import { CREWED_ASSETS } from './catalogue-crewed.js';
import { PROJECTILE_ASSETS } from './catalogue-projectiles.js';
import { REMAINING_ASSETS } from './catalogue-remaining.js';
import { OBSERVATION_ASSETS } from './catalogue-observation.js';
import { RADIO_ASSETS } from './catalogue-radio.js';
import { JAMMING_ASSETS } from './catalogue-jamming.js';

// Trusted local assets only. Query strings choose a catalogue key, never a URL.
export const ASSETS = {
  apache: {
    id: 'apache', title: 'AH-64E Apache', subtitle: 'Longbow configuration', study: '01',
    url: '/assets/apache/apache.glb', href: '/apache.html',
    control: 'Rotors', detail: 'Cockpit', scale: 1, minDistance: 3, maxDistance: 42, maxDimension: 60,
    motions: [{ key: 'main', name: 'main_rotor', axis: 'y', speed: 24 }, { key: 'tail', name: 'tail_rotor', axis: 'x', speed: -38 }],
    views: {
      quarter: { name: 'THREE-QUARTER VIEW', position: [13.5, 7, 16], target: [0, 1.7, -0.8] },
      side: { name: 'SIDE PROFILE', position: [25, 4.8, -1], target: [0, 2, -1] },
      front: { name: 'FRONT VIEW', position: [0.05, 5.2, 25], target: [0, 2, 0] },
      top: { name: 'TOP VIEW', position: [0, 27, -1], target: [0, 1.7, -0.8] },
      detail: { name: 'COCKPIT DETAIL', position: [5.4, 4.6, 7.7], target: [0, 2.3, 3] },
    },
  },
  orlan10: {
    id: 'orlan10', title: 'Orlan-10', subtitle: 'Fixed-wing reconnaissance aircraft', study: '02', origin: 'Russia',
    url: '/assets/orlan10/orlan10.glb', href: '/drones.html?asset=orlan10',
    control: 'Spin propeller', detail: 'Detail', detailLabel: 'Propeller detail view', scale: 3.1 / 14.6, minDistance: 0.35, maxDistance: 11, maxDimension: 8,
    motions: [{ key: 'propeller', name: 'propeller', axis: 'z', speed: 32 }],
    views: {
      quarter: { name: 'THREE-QUARTER VIEW', position: [2.8, 1.82, 3.04], target: [0, 0.7, 0], fitAspect: 1.25 },
      side: { name: 'SIDE PROFILE', position: [4.8, 1.4, 0], target: [0, 0.7, 0] },
      front: { name: 'FRONT VIEW', position: [0, 1.25, 5.1], target: [0, 0.7, 0] },
      top: { name: 'TOP VIEW', position: [0, 5.2, -0.01], target: [0, 0.7, 0] },
      detail: { name: 'PROPELLER DETAIL', position: [1.05, 1.1, 1.65], target: [0, 0.72, 0.8] },
    },
  },
  shahed136: {
    id: 'shahed136', title: 'Shahed-136', subtitle: 'Delta-wing airframe', study: '03', origin: 'Iran',
    url: '/assets/shahed136/shahed136.glb', href: '/drones.html?asset=shahed136',
    control: 'Spin propeller', detail: 'Detail', detailLabel: 'Propeller detail view', scale: 3.5 / 14.6, minDistance: 0.4, maxDistance: 12, maxDimension: 10,
    motions: [{ key: 'propeller', name: 'propeller', axis: 'z', speed: -32 }],
    views: {
      quarter: { name: 'THREE-QUARTER VIEW', position: [2.96, 2.18, 3.76], target: [0, 0.7, 0], fitAspect: 1.25 },
      side: { name: 'SIDE PROFILE', position: [6.4, 1.5, 0], target: [0, 0.7, 0] },
      front: { name: 'FRONT VIEW', position: [0, 1.4, 5.5], target: [0, 0.7, 0] },
      top: { name: 'TOP VIEW', position: [0, 6, -0.01], target: [0, 0.7, 0] },
      detail: { name: 'PROPELLER DETAIL', position: [1.1, 1.15, -2.65], target: [0, 0.7, -1.5] },
    },
  },
  geran2: {
    id: 'geran2', title: 'Geran-2', subtitle: 'Piston-powered delta-wing airframe', study: '04', origin: 'Russia',
    url: '/assets/geran2/geran2.glb', href: '/drones.html?asset=geran2',
    control: 'Spin propeller', detail: 'Detail', detailLabel: 'Propeller detail view', scale: 3.5 / 14.6, minDistance: 0.4, maxDistance: 12, maxDimension: 10,
    motions: [{ key: 'propeller', name: 'propeller', axis: 'z', speed: -32 }],
    views: {
      quarter: { name: 'THREE-QUARTER VIEW', position: [2.96, 2.18, 3.76], target: [0, 0.7, 0], fitAspect: 1.25 },
      side: { name: 'SIDE PROFILE', position: [6.4, 1.5, 0], target: [0, 0.7, 0] },
      front: { name: 'FRONT VIEW', position: [0, 1.4, 5.5], target: [0, 0.7, 0] },
      top: { name: 'TOP VIEW', position: [0, 6, -0.01], target: [0, 0.7, 0] },
      detail: { name: 'PROPELLER DETAIL', position: [1.1, 1.15, -2.65], target: [0, 0.7, -1.5] },
    },
  },
  geran3: {
    id: 'geran3', title: 'Geran-3', subtitle: 'Jet-powered delta-wing airframe', study: '05', origin: 'Russia',
    url: '/assets/geran3/geran3.glb', href: '/drones.html?asset=geran3',
    control: '', detail: 'Detail', detailLabel: 'Jet exhaust detail view', scale: 3.5 / 14.6, minDistance: 0.4, maxDistance: 12, maxDimension: 10,
    motions: [],
    views: {
      quarter: { name: 'THREE-QUARTER VIEW', position: [2.96, 2.18, 3.76], target: [0, 0.7, 0], fitAspect: 1.25 },
      side: { name: 'SIDE PROFILE', position: [6.4, 1.5, 0], target: [0, 0.7, 0] },
      front: { name: 'FRONT VIEW', position: [0, 1.4, 5.5], target: [0, 0.7, 0] },
      top: { name: 'TOP VIEW', position: [0, 6, -0.01], target: [0, 0.7, 0] },
      detail: { name: 'JET EXHAUST DETAIL', position: [1.1, 1.15, -2.65], target: [0, 0.7, -1.4] },
    },
  },
  lancet3: {
    id: 'lancet3', title: 'Lancet-3', subtitle: 'Original equal-span X-wing configuration', study: '06', origin: 'Russia',
    url: '/assets/lancet3/lancet3.glb', href: '/drones.html?asset=lancet3',
    control: 'Spin propeller', detail: 'Detail', detailLabel: 'Propeller detail view', scale: 1.65 / 14.6, minDistance: 0.18, maxDistance: 6, maxDimension: 5,
    motions: [{ key: 'propeller', name: 'propeller', axis: 'z', speed: -32 }],
    views: {
      quarter: { name: 'THREE-QUARTER VIEW', position: [1.5, 1.6, 1.9], target: [0, 0.7, 0], fitAspect: 1.25 },
      side: { name: 'SIDE PROFILE', position: [3.1, 1.1, 0], target: [0, 0.7, 0] },
      front: { name: 'FRONT VIEW', position: [0, 1, 3.1], target: [0, 0.7, 0] },
      top: { name: 'TOP VIEW', position: [0, 3.9, -0.01], target: [0, 0.7, 0] },
      detail: { name: 'PROPELLER DETAIL', position: [-0.6, 1, -1.3], target: [0, 0.72, -0.75] },
    },
  },
  molniya2: {
    id: 'molniya2', title: 'Molniya-2', subtitle: 'Twin-motor fixed-wing aircraft', study: '07', origin: 'Russia',
    url: '/assets/molniya2/molniya2.glb', href: '/drones.html?asset=molniya2',
    control: 'Spin propellers', detail: 'Detail', detailLabel: 'Propeller detail view', scale: 1.6 / 14.6, minDistance: 0.18, maxDistance: 6, maxDimension: 5,
    motions: [{ key: 'propeller_left', name: 'propeller_left', axis: 'z', speed: 32 }, { key: 'propeller_right', name: 'propeller_right', axis: 'z', speed: -32 }],
    views: {
      quarter: { name: 'THREE-QUARTER VIEW', position: [1.65, 1.45, 1.8], target: [0, 0.7, 0], fitAspect: 1.25 },
      side: { name: 'SIDE PROFILE', position: [2.9, 1.1, 0], target: [0, 0.7, 0] },
      front: { name: 'FRONT VIEW', position: [0, 1.05, 2.9], target: [0, 0.7, 0] },
      top: { name: 'TOP VIEW', position: [0, 3.7, -0.01], target: [0, 0.7, 0] },
      detail: { name: 'PROPELLER DETAIL', position: [1.1, 1.1, 1.3], target: [0.35, 0.72, 0.37] },
    },
  },
  kvn: {
    id: 'kvn', title: 'KVN', subtitle: 'Fibre-optic quadcopter', study: '08', origin: 'Russia',
    url: '/assets/kvn/kvn.glb', href: '/drones.html?asset=kvn',
    control: 'Spin rotors', detail: 'Detail', detailLabel: 'Rotor detail view', scale: 0.85 / 14.6, minDistance: 0.12, maxDistance: 3.4, maxDimension: 3,
    lightTarget: [0, 0.7, 0],
    motions: [
      { key: 'rotor_fl', name: 'rotor_fl', axis: 'y', speed: 28 }, { key: 'rotor_fr', name: 'rotor_fr', axis: 'y', speed: -28 },
      { key: 'rotor_rl', name: 'rotor_rl', axis: 'y', speed: -28 }, { key: 'rotor_rr', name: 'rotor_rr', axis: 'y', speed: 28 },
    ],
    views: {
      quarter: { name: 'THREE-QUARTER VIEW', position: [1.02, 1.22, 1.22], target: [0, 0.7, 0], fitAspect: 1.25 },
      side: { name: 'SIDE PROFILE', position: [1.6, 0.96, 0], target: [0, 0.7, 0] },
      front: { name: 'FRONT VIEW', position: [0, 0.96, 1.6], target: [0, 0.7, 0] },
      top: { name: 'TOP VIEW', position: [0, 2.2, -0.003], target: [0, 0.7, 0] },
      detail: { name: 'ROTOR DETAIL', position: [0.65, 1.05, 0.75], target: [0.23, 0.77, 0.23] },
    },
  },
  gerbera: {
    id: 'gerbera', title: 'Gerbera', subtitle: 'Lightweight fixed-wing airframe', study: '09', origin: 'Russia',
    url: '/assets/gerbera/gerbera.glb', href: '/drones.html?asset=gerbera',
    control: 'Spin propeller', detail: 'Detail', detailLabel: 'Propeller detail view', scale: 2.5 / 14.6, minDistance: 0.2, maxDistance: 8.5, maxDimension: 7,
    motions: [{ key: 'propeller', name: 'propeller', axis: 'z', speed: -32 }],
    views: {
      quarter: { name: 'THREE-QUARTER VIEW', position: [2.4, 1.8, 2.7], target: [0, 0.71, 0], fitAspect: 1.25 },
      side: { name: 'SIDE PROFILE', position: [4.6, 1.3, 0], target: [0, 0.71, 0] },
      front: { name: 'FRONT VIEW', position: [0, 1.2, 4.5], target: [0, 0.71, 0] },
      top: { name: 'TOP VIEW', position: [0, 5, -0.01], target: [0, 0.71, 0] },
      detail: { name: 'PROPELLER DETAIL', position: [0.7, 1.02, -1.85], target: [0, 0.71, -1.04] },
    },
  },
  ...CHINA_ASSETS,
  ...COTS_ASSETS,
  ...IRAN_ASSETS,
  ...VEHICLE_ASSETS,
  ...SYSTEM_VEHICLE_ASSETS,
  ...MOUNTED_ASSETS,
  ...CARRIER_ASSETS,
  ...CREWED_ASSETS,
  ...PROJECTILE_ASSETS,
  ...REMAINING_ASSETS,
  ...OBSERVATION_ASSETS,
  ...RADIO_ASSETS,
  ...JAMMING_ASSETS,
};

function gallerySection(entry) {
  if (entry.patrolVehicle) return 'Vehicles';
  if (entry.group === 'Ground systems' && /^(acoustic|camera|radar|rf)(_|$)/.test(entry.id)) return 'Sensors';
  return entry.group ?? entry.origin ?? 'Helicopter';
}

export const ASSET_GROUPS = ['Vehicles', 'Sensors', 'China', 'Commercial off the shelf', 'Russia', 'Iran', 'Generic drones', 'Ground systems', 'Helicopter', 'Aeroplane', 'Missiles', 'Interceptor drones'].map((label) => ({
  label, entries: Object.values(ASSETS).filter((entry) => gallerySection(entry) === label),
}));

export function getAsset(id) {
  if (!Object.hasOwn(ASSETS, id)) throw new Error('Unknown asset.');
  return ASSETS[id];
}

export function assetForLocation(pathname, search) {
  if (pathname.endsWith('/apache.html')) return ASSETS.apache;
  const id = new URLSearchParams(search).get('asset');
  if (id === 'themis') return ASSETS.mule;
  return Object.hasOwn(ASSETS, id) ? ASSETS[id] : ASSETS.orlan10;
}
