import { groundModelEntry, modelEntry, propellerMotion, rotorMotions } from './catalogue-frames.js';

function ground(id, title, subtitle, study, dimensions, height, emitter, kind, centre) {
  const equipment = { head: 'equipment_head', support: 'equipment_mount', mountHeight: height, mode: 'fixed' };
  return { ...groundModelEntry({ id, title, subtitle, study, dimensions, centre,
    motions: [], exportCategory: 'equipment', equipment, representativeSystem: true,
    detailName: 'EQUIPMENT DETAIL', detailTarget: [0, height + .5, 0],
    detailPosition: [1.5, height + 1, 2] }),
    equipment,
    articulation: { head: 'equipment_head', spin: null, yawOffset: 0,
      emitter: { node: 'equipment_head', position: emitter, kind } } };
}

function drone(id, title, subtitle, study, dimensions, motions) {
  return modelEntry({ id, title, subtitle, study, dimensions, motions,
    centre: [0, 0, 0], group: 'Generic drones', origin: 'Representative',
    detailName: 'AIRFRAME DETAIL', detailTarget: [0, 0, dimensions[2] * .2],
    detailPosition: [dimensions[0] * .4, dimensions[1] * 2, dimensions[2] * .6] });
}

export const REMAINING_ASSETS = {
  interceptor: ground('interceptor', 'STING deployment equipment', 'Upright interceptor on representative cases',
    104, [1.595, .985, .880], .32, [0, .66, 0], 'launch', [.2575, .4925, -.0525]),
  interceptor_p1: ground('interceptor_p1', 'P1-SUN deployment equipment', 'Photographed airframe, representative cases',
    105, [1.595, 1.115, .880], .32, [0, .79, 0], 'launch', [.2575, .5575, -.0525]),
  missile_s: ground('missile_s', 'Frankenburg Mark I launcher', 'Representative closed four-canister stand',
    106, [1.512, 1.882, 1.170], 1.18, [-.105, .622, .266], 'launch', [.08934, .94061, -.175]),
  laser: ground('laser', 'UK DragonFire', 'White 2024 demonstrator; representative base',
    107, [2.25, 2.282, 1.871], 1.18, [-.48, .65, .489], 'beam', [0, 1.14083, 0]),
  laser_l: ground('laser_l', 'Rafael Iron Beam', 'Brochure beam director; representative base',
    108, [2.50, 2.800, 2.270], 1.3, [.10, .69, .519], 'beam', [0, 1.400, 0]),
  spotter: drone('spotter', 'Generic fixed-wing spotter', 'Unmarked 3 m reconnaissance representative',
    109, [3, .650, 1.769], [propellerMotion()]),
  fo: drone('fo', 'Generic fibre-optic quadcopter', 'Unmarked class illustration, closed capsule',
    110, [.351, .163, .360], rotorMotions()),
  fpv: drone('fpv', 'Generic FPV quadcopter', 'Unmarked carbon-frame class representative',
    111, [.350, .161, .354], rotorMotions()),
  fw: drone('fw', 'Generic fixed-wing strike drone', 'Unmarked 2.5 m delta-wing representative',
    112, [2.5, .814, 3.459], [propellerMotion()]),
};
