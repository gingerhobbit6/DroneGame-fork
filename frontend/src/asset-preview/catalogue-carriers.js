import { groundModelEntry, wheelMotions } from './catalogue-frames.js';

// Exterior artwork for the seven new vehicles identified in the catalogue audit.
// Dimensions frame the complete model, including mirrors, not a gameplay footprint.
function carrier(id, title, subtitle, study, dimensions, centre, detailTarget, detailPosition, positions) {
  return groundModelEntry({ id, title, subtitle, study, dimensions, centre, detailTarget, detailPosition,
    motions: wheelMotions(positions ?? ['fl', 'fr', 'rl', 'rr']), patrolVehicle: true,
    detailName: 'CAB DETAIL' });
}

export const CARRIER_ASSETS = {
  boxer: carrier('boxer', 'Boxer 8×8 carrier', 'Closed APC-style carrier with an illustrative plain roof', 55,
    [3.46, 2.60, 8.03], [0, 1.2975, -0.0274], [0, 2.4, -1.4], [5.5, 4.8, 6.5],
    ['1l', '1r', '2l', '2r', '3l', '3r', '4l', '4r']),
  mansv: carrier('mansv', 'MAN SV 6-tonne', 'HX60 4×4 cargo truck with an empty load bed', 56,
    [3.24, 3.12, 7.98], [0, 1.555, 0.022], [0, 2, 2.7], [2.3, 2.9, 5.1]),
  landrover: carrier('landrover', 'Land Rover Wolf', '110 utility carrier with an open load bed', 57,
    [2.17, 2.30, 4.78], [0, 1.145, -0.10], [0, 1.3, 1.3], [1.4, 2, 3.4]),
  jackal: carrier('jackal', 'Jackal 2', 'Unarmed open patrol carrier', 58,
    [2.3, 2.4, 5.5], [0, 1.2, 0], [0, 1.4, 1.8], [1.7, 2.3, 3.8]),
  foxhound: carrier('foxhound', 'Foxhound', 'Protected patrol vehicle with closed hatches', 59,
    [2.36, 2.35, 5.32], [0, 1.175, 0], [0, 1.55, 1.65], [3.8, 2.8, 5.5]),
  van: carrier('van', 'Ford Transit', 'White L3H3 high-roof panel van', 60,
    [2.48, 2.77, 5.99], [0, 1.385, 0], [0, 1.7, 2.2], [1.8, 2.5, 4.1]),
  lorry: carrier('lorry', 'DAF LF box lorry', '18-tonne rigid chassis with a representative box body', 61,
    [3.08, 3.51, 9.13], [0, 1.75, 0], [0, 1.9, 3.4], [2, 2.8, 5.6]),
};
