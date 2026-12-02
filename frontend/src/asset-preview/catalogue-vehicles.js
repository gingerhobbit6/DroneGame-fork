import { groundModelEntry, wheelMotions } from './catalogue-frames.js';

function vehicle(id, title, subtitle, study, dimensions, centre, target, position, motions, detailName) {
  return groundModelEntry({ id, title, subtitle, study, dimensions, centre, motions, patrolVehicle: true,
    detailTarget: target, detailPosition: position, detailName, representativeSystem: id === 'mule' });
}

export const VEHICLE_ASSETS = {
  hilux: vehicle('hilux', 'Toyota Hilux', 'Double-cab pickup with an empty load bed', 33,
    [2.23, 1.815, 5.33], [0, 0.9, 0], [0, 1, 2.52], [2.1, 1.75, 4.2],
    wheelMotions(['fl', 'fr', 'rl', 'rr']), 'GRILLE DETAIL'),
  patria: vehicle('patria', 'Patria 6×6', 'Armoured six-wheel patrol vehicle', 34,
    [3.59, 2.65, 7.5], [0, 1.327, -0.0455], [0, 1.9, 3.2], [2.4, 2.7, 5.3],
    wheelMotions(['fl', 'fr', 'ml', 'mr', 'rl', 'rr']), 'CAB DETAIL'),
  mule: vehicle('mule', 'Mule UGV', 'Representative THeMIS-class cargo carrier', 35,
    [2.1, 1.5, 2.5], [0, 0.75, 0], [0.7, 0.85, 1], [1.8, 1.4, 2.3], [], 'TRACK DETAIL'),
};
