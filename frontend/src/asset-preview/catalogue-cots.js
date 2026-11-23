import { modelEntry, rotorMotions } from './catalogue-frames.js';

function commercial(id, title, subtitle, study, dimensions, centre, target, motions = rotorMotions()) {
  const extent = Math.max(...dimensions);
  const position = target.map((value, axis) => value + [0.44, 0.27, 0.65][axis] * extent);
  return modelEntry({ id, title, subtitle, study, origin: 'Commercial off the shelf', dimensions, centre, motions,
    detailTarget: target, detailPosition: position });
}

export const COTS_ASSETS = {
  mavic3: commercial('mavic3', 'DJI Mavic 3', 'Dual-camera folding quadcopter', 17,
    [0.49, 0.108, 0.554], [0, 0.7, 0], [0, 0.679, 0.125]),
  matrice30t: commercial('matrice30t', 'DJI Matrice 30T', 'Compact enterprise quadcopter', 18,
    [0.94, 0.215, 0.81], [0, 0.7, 0], [0, 0.65, 0.14]),
  matrice300: commercial('matrice300', 'DJI Matrice 300 RTK', 'Enterprise quadcopter with H20T camera', 19,
    [1.12, 0.43, 1.21], [0, 0.7, 0], [0, 0.56, 0.12]),
  agrast30: commercial('agrast30', 'DJI Agras T30', 'Six-rotor agricultural aircraft', 20,
    [2.82, 0.79, 3.11], [0, 1.1, 0], [0, 1.12, 0.32], rotorMotions(Array.from({ length: 6 }, (_, index) => `rotor_${index + 1}`))),
  evomax4t: commercial('evomax4t', 'Autel EVO Max 4T', 'Multisensor folding quadcopter', 21,
    [0.649, 0.155, 0.562], [0, 0.7, 0], [0, 0.679, 0.11]),
  fpv7inch: commercial('fpv7inch', '7-inch FPV', 'Open-frame hobby quadcopter', 22,
    [0.43, 0.18, 0.4], [0, 0.73, 0], [0, 0.665, 0.11]),
  fpvlastmile: commercial('fpvlastmile', 'Last-mile FPV', 'Open-frame quadcopter with a second camera', 23,
    [0.43, 0.18, 0.4], [0, 0.73, 0], [0, 0.708, 0.093]),
  mini4pro: commercial('mini4pro', 'DJI Mini 4 Pro', 'Compact folding camera quadcopter', 24,
    [0.373, 0.101, 0.298], [0, 0.7, 0], [0, 0.679, 0.085]),
  mavic3t: commercial('mavic3t', 'DJI Mavic 3T', 'Thermal and visual camera quadcopter', 25,
    [0.49, 0.108, 0.554], [0, 0.7, 0], [0, 0.679, 0.125]),
  mavic3pro: commercial('mavic3pro', 'DJI Mavic 3 Pro', 'Triple-camera folding quadcopter', 26,
    [0.497, 0.108, 0.554], [0, 0.7, 0], [0, 0.679, 0.125]),
  evo2t: commercial('evo2t', 'Autel EVO II 640T V3', 'Thermal camera quadcopter', 27,
    [0.558, 0.113, 0.458], [0, 0.7, 0], [0, 0.674, 0.1]),
  fpv10inch: commercial('fpv10inch', '10-inch FPV', 'Large open-frame hobby quadcopter', 28,
    [0.58, 0.24, 0.55], [0, 0.76, 0], [0, 0.669, 0.138]),
  fpv13inch: commercial('fpv13inch', '13-inch FPV', 'Large open-frame hobby quadcopter', 29,
    [0.72, 0.3, 0.7], [0, 0.78, 0], [0, 0.674, 0.176]),
};
