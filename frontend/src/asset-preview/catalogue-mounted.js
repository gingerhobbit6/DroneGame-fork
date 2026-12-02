import { groundModelEntry, wheelMotions } from './catalogue-frames.js';

const fourWheels = () => wheelMotions(['fl', 'fr', 'rl', 'rr']);
const mountedEntry = options => groundModelEntry({ ...options, exportCategory: 'ground-system' });

export const MOUNTED_ASSETS = {
  missile_rr: mountedEntry({
    id: 'missile_rr', title: 'Rapid Ranger', subtitle: 'URO VAMTAC ST5, photographed installation', study: 40,
    dimensions: [2.82, 3.558, 5.372], centre: [0, 1.781, 0.076], motions: fourWheels(),
    detailTarget: [0, 2.95, 0], detailPosition: [2.5, 3.9, 3], detailName: 'LAUNCHER DETAIL',
  }),
  laser_s: mountedEntry({
    id: 'laser_s', title: 'LOCUST', subtitle: 'Oshkosh JLTV, 2025 AMP-HEL installation', study: 41,
    dimensions: [3.12, 3.328, 5.777], centre: [0, 1.666, 0.0385], motions: fourWheels(),
    detailTarget: [0, 2.85, -1.1], detailPosition: [2.6, 3.9, 1.8], detailName: 'DIRECTOR DETAIL',
  }),
  laser_rfdew: mountedEntry({
    id: 'laser_rfdew', title: 'RapidDestroyer', subtitle: 'Demonstrator on a representative support truck', study: 42,
    dimensions: [3.41, 5.13, 7.56], centre: [0, 2.565, 0.054], motions: fourWheels(), representativeCarrier: true,
    detailTarget: [0, 3.65, -2.2], detailPosition: [3.9, 4.8, -5], detailName: 'EQUIPMENT DETAIL',
  }),
  interceptor_l: mountedEntry({
    id: 'interceptor_l', title: 'Merops / AS3', subtitle: 'AS3 interceptor on a representative Hilux', study: 43,
    dimensions: [2.23, 2.113, 5.33], centre: [0, 1.0565, 0], motions: fourWheels(), representativeCarrier: true,
    detailTarget: [0, 1.85, -1.78], detailPosition: [2.1, 2.8, -3.6], detailName: 'AIRFRAME DETAIL',
  }),
  radar_giraffe: mountedEntry({
    id: 'radar_giraffe', title: 'Giraffe 1X', subtitle: 'Radar on a representative Hilux carrier', study: 44,
    dimensions: [2.23, 3.13, 5.33], centre: [0, 1.565, 0], motions: fourWheels(), representativeCarrier: true,
    detailTarget: [0, 2.72, -1.62], detailPosition: [1.7, 3, 0], detailName: 'RADAR DETAIL',
  }),
  jammer_jupiter: mountedEntry({
    id: 'jammer_jupiter', title: 'K-CEMA Jupiter', subtitle: 'Equipment on a representative Hilux carrier', study: 45,
    dimensions: [2.23, 2.55, 5.33], centre: [0, 1.25, 0], motions: fourWheels(), representativeCarrier: true,
    detailTarget: [0, 1.67, -1.95], detailPosition: [1.9, 2.5, -4], detailName: 'EQUIPMENT DETAIL',
  }),
  jammer_sf: mountedEntry({
    id: 'jammer_sf', title: 'Sensofusion jammer', subtitle: 'Equipment on a representative Hilux carrier', study: 46,
    dimensions: [2.23, 2.452, 5.33], centre: [0, 1.25, 0], motions: fourWheels(), representativeCarrier: true,
    detailTarget: [0, 1.83, -1.93], detailPosition: [1.9, 2.5, -4], detailName: 'EQUIPMENT DETAIL',
  }),
  gun_s: mountedEntry({
    id: 'gun_s', title: 'L7A2 GPMG', subtitle: 'Fixed pedestal on a representative Hilux', study: 47,
    dimensions: [2.23, 2.14, 5.33], centre: [0, 1.07, 0], motions: fourWheels(), representativeCarrier: true,
    detailTarget: [0, 2, -1.47], detailPosition: [1.5, 2.6, -0.7], detailName: 'PEDESTAL DETAIL',
  }),
  gun_50: mountedEntry({
    id: 'gun_50', title: 'L111A1 HMG', subtitle: 'Fixed pedestal on a representative Hilux', study: 48,
    dimensions: [2.23, 2.295, 5.33], centre: [0, 1.1475, 0], motions: fourWheels(), representativeCarrier: true,
    detailTarget: [0, 2.14, -1.4], detailPosition: [2, 2.8, -0.7], detailName: 'PEDESTAL DETAIL',
  }),
  gun_hmg: mountedEntry({
    id: 'gun_hmg', title: '12.7 mm RWS', subtitle: 'Generic station on a representative Hilux', study: 49,
    dimensions: [2.23, 2.399, 5.33], centre: [0, 1.1995, 0], motions: fourWheels(), representativeCarrier: true, representativeSystem: true,
    detailTarget: [0.1, 2.05, -1.45], detailPosition: [2.5, 2.9, 0.4], detailName: 'STATION DETAIL',
  }),
  interceptor_s: mountedEntry({
    id: 'interceptor_s', title: 'DroneHunter F700', subtitle: 'Parked F700 on a representative utility trailer', study: 50,
    dimensions: [1.964, 1.147, 3.602], centre: [0, 0.6, 0.487], motions: wheelMotions(['left', 'right']), representativeCarrier: true,
    detailTarget: [0, 0.98, -0.15], detailPosition: [1.65, 1.75, 2], detailName: 'AIRFRAME DETAIL',
  }),
  missile: mountedEntry({
    id: 'missile', title: 'Coyote Block 2', subtitle: 'Photographed fixed launcher', study: 51,
    dimensions: [2.7, 6.32, 4.4], centre: [0, 2.7, 0], motions: [],
    detailTarget: [0, 2.65, -0.08], detailPosition: [2.8, 3.8, 3.3], detailName: 'LAUNCHER DETAIL',
  }),
  missile_l: mountedEntry({
    id: 'missile_l', title: 'NASAMS', subtitle: 'Photographed deployed launcher', study: 52,
    dimensions: [2.99, 4.315, 4.5], centre: [0, 1.9, 0], motions: [],
    detailTarget: [0, 2.45, 0], detailPosition: [2.8, 3.9, 3.8], detailName: 'LAUNCHER DETAIL',
  }),
  missile_paladin: mountedEntry({
    id: 'missile_paladin', title: 'Terrahawk Paladin', subtitle: 'DROPS flatrack, photographed deployment', study: 53,
    dimensions: [2.45, 4.05, 7.35], centre: [0, 2.025, 0.63], motions: [],
    detailTarget: [0, 1.7, 1.8], detailPosition: [3, 3.2, 5.2], detailName: 'TURRET DETAIL',
  }),
  gun_l: mountedEntry({
    id: 'gun_l', title: 'Skynex Revolver Gun Mk3', subtitle: 'Photographed pallet with deployed supports', study: 54,
    dimensions: [2.44, 2.32, 5.62], centre: [0, 1.16, 1.28], motions: [],
    detailTarget: [0, 1.22, 0], detailPosition: [2.2, 2.7, 3], detailName: 'TURRET DETAIL',
  }),
};
