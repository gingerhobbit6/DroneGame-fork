import { modelEntry, propellerMotion, rotorMotions } from './catalogue-frames.js';

function fixedWing(id, title, subtitle, study, dimensions, centre, target, position, motions = [propellerMotion()], detailName = 'PROPELLER DETAIL') {
  return modelEntry({ id, title, subtitle, study, origin: 'China', dimensions, centre, motions,
    detailTarget: target, detailPosition: position, detailName, control: 'Spin propeller' });
}

export const CHINA_ASSETS = {
  ch901: fixedWing('ch901', 'CH-901', 'Tandem-wing airframe with V-tail', 10,
    [1.2, 0.3, 1.18], [0, 0.75, 0], [0, 0.7, -0.574], [-0.3, 0.9, -0.98]),
  feilong300d: fixedWing('feilong300d', 'Feilong-300D', 'Rounded nose, swept delta wing', 11,
    [2.5, 0.65, 3.5], [0, 0.7, 0], [0, 0.735, -1.65], [-0.85, 1.15, -2.6]),
  sunflower200: fixedWing('sunflower200', 'Sunflower-200', 'Piston-powered delta-wing airframe', 12,
    [2.5, 0.8, 3.2], [0, 0.7, 0], [0, 0.735, -1.52], [-0.8, 1.1, -2.5]),
  asn209: fixedWing('asn209', 'ASN-209', 'Twin-boom reconnaissance aircraft', 13,
    [7.5, 1.54, 4.27], [0, 1.2, 0], [0, 1.31, -0.81], [-1.6, 2, -3]),
  skywalker: {
    ...fixedWing('skywalker', 'Skywalker', 'Hybrid VTOL reconnaissance aircraft', 14,
      [3, 1.08, 2.39], [0, 0.7, 0], [0.3, 0.75, 0.7], [1.15, 1.3, 2.1], [propellerMotion(32), ...rotorMotions()]),
    control: 'Animate propellers',
  },
  asn301: fixedWing('asn301', 'ASN-301', 'Delta-wing airframe with rear propeller', 15,
    [2.2, 0.7, 2.5], [0, 0.7, 0], [0, 0.75, -1.2], [-0.75, 1.1, -2]),
  wingloong2: fixedWing('wingloong2', 'Wing Loong II', 'Long-wing reconnaissance aircraft', 16,
    [20.5, 4.1, 10.85], [0, 2.1, 0], [0, 1.25, 3.27], [3, 3.7, 7.3], [propellerMotion()], 'SENSOR DETAIL'),
};
