import { groundModelEntry } from './catalogue-frames.js';

const entry = (options, mountHeight = 1.2) => ({
  ...groundModelEntry({ ...options, motions: [], exportCategory: 'equipment', representativeSystem: true }),
  equipment: { head: 'equipment_head', support: 'equipment_mount', mountHeight, mode: 'mast' },
});

export const OBSERVATION_ASSETS = {
  camera: entry({
    id: 'camera', title: 'Generic EO/IR director', study: 88,
    subtitle: 'Representative Jaegar-inspired dual optical housing',
    dimensions: [.931025, 1.6464, .815], centre: [0, .8232, -.125],
    detailTarget: [0, 1.5, 0], detailPosition: [.66, 1.76, .8], detailName: 'OPTICAL HEAD',
  }),
  camera_s: entry({
    id: 'camera_s', title: 'FLIR Boson 640', study: 89,
    subtitle: '36 mm core in a representative outdoor pan/tilt housing',
    dimensions: [.931025, 1.4035, .815], centre: [0, .70175, -.125],
    detailTarget: [0, 1.33, 0], detailPosition: [.22, 1.46, .3], detailName: 'BOSON HOUSING',
  }),
  camera_l: entry({
    id: 'camera_l', title: 'Large MWIR director', study: 90,
    subtitle: 'Ophir 80–1200 mm class lens, representative dual housing',
    dimensions: [.931025, 1.8158, .914], centre: [0, .9079, -.0755],
    detailTarget: [0, 1.62, 0], detailPosition: [.94, 2.02, 1.2], detailName: 'MWIR HEAD',
  }),
  acoustic_s: entry({
    id: 'acoustic_s', title: 'ZVOOK NW0', study: 91,
    subtitle: 'Representative fabric-covered acoustic head, approximate scale',
    dimensions: [.931025, 1.447, .815], centre: [0, .7235, -.125],
    detailTarget: [0, 1.37, 0], detailPosition: [.33, 1.62, .46], detailName: 'MICROPHONE HEAD',
  }),
  acoustic: entry({
    id: 'acoustic', title: 'Squarehead Discovair G2+', study: 92,
    subtitle: 'Representative array in horizontal hemispheric listening mode',
    dimensions: [.931025, 1.382, .835964], centre: [0, .691, -.114518],
    detailTarget: [0, 1.33, 0], detailPosition: [.49, 2.13, .6], detailName: 'MICROPHONE ARRAY',
  }),
  acoustic_l: entry({
    id: 'acoustic_l', title: 'ZVOOK listening station', study: 93,
    subtitle: 'Representative paired reflectors from the maker’s catalogue photograph',
    dimensions: [.931025, 2.605, .815], centre: [0, 1.3025, -.125],
    detailTarget: [0, 1.98, 0], detailPosition: [.96, 2.53, 1.1], detailName: 'PARABOLIC HEADS',
  }, 1.5),
};
