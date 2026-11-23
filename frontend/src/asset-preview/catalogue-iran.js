import { modelEntry, propellerMotion } from './catalogue-frames.js';

function iranian(id, title, subtitle, study, dimensions, centre, target, position, detailName = 'PROPELLER DETAIL') {
  return modelEntry({ id, title, subtitle, study, origin: 'Iran', dimensions, centre,
    motions: [propellerMotion()], detailTarget: target, detailPosition: position, detailName, control: 'Spin propeller' });
}

export const IRAN_ASSETS = {
  shahed131: iranian('shahed131', 'Shahed-131', 'Compact delta wing with upper fins', 30,
    [2.2, 0.6, 2.6], [0, 0.71, 0], [0, 0.71, -1.13], [-0.75, 1.1, -2.1]),
  mohajer6: iranian('mohajer6', 'Mohajer-6', 'Twin-boom reconnaissance aircraft', 31,
    [10, 2.34, 5.65], [0, 1.2, 0], [0, 0.79, 2.26], [1.6, 1.6, 4.1], 'SENSOR DETAIL'),
  ababil2: iranian('ababil2', 'Ababil-2', 'Canard airframe with a single tail fin', 32,
    [3.25, 1.23, 2.9], [0, 0.9, 0], [0, 0.9, -1.2], [-0.9, 1.35, -2.5]),
};
