import { modelEntry } from './catalogue-frames.js';

const motion = (name, axis, speed) => ({ key: name, name, axis, speed });
function aircraft(id, title, subtitle, study, group, dimensions, centre, motions, detailTarget, detailPosition) {
  return { ...modelEntry({ id, title, subtitle, study, group, dimensions, centre, motions,
    detailTarget, detailPosition, detailName: 'COCKPIT DETAIL', control: motions.length ? 'Spin rotors' : '' }), crewed: true };
}
export const CREWED_ASSETS = {
  dauphin: aircraft('dauphin', 'AS365N3 Dauphin', 'Blue and white utility helicopter', 62, 'Helicopter',
    [12.05, 4.10, 14.0], [0, 2.04, -.63], [motion('main_rotor','y',24), motion('tail_rotor','x',-40)],
    [0,1.5,2.7], [4.3,3.4,6.6]),
  chinook: aircraft('chinook', 'RAF Chinook', 'Tandem-rotor support helicopter', 63, 'Helicopter',
    [18.5,5.9,30.3], [0,2.9,0], [motion('rotor_front','y',19),motion('rotor_rear','y',-19)],
    [0,2.2,6.1], [7,5,12]),
  merlin: aircraft('merlin', 'Royal Navy Merlin Mk2', 'Maritime helicopter with unfolded rotors', 64, 'Helicopter',
    [18.7,6.75,24.0], [0,3.35,-1.0], [motion('main_rotor','y',22),motion('tail_rotor','x',-33)],
    [0,2.2,4.9], [6,4.3,10]),
  a400m: aircraft('a400m', 'RAF A400M Atlas', 'Transport aircraft in flight configuration', 65, 'Aeroplane',
    [42.4,12.3,45.2], [0,8.4,0], [motion('propeller_l1','z',-25),motion('propeller_l2','z',25),
      motion('propeller_r1','z',25),motion('propeller_r2','z',-25)],
    [0,7.2,19.8], [12,12,33]),
  typhoon: aircraft('typhoon', 'RAF Typhoon FGR4', 'Clean flight configuration with no external stores', 66, 'Aeroplane',
    [11.0,4.6,16.1], [0,2.8,0], [], [0,2.2,4.3], [5,5,9]),
  boeing747: aircraft('boeing747', 'Boeing 747-8 Intercontinental', 'Passenger airliner with a generic livery', 67, 'Aeroplane',
    [68.5,16.3,76.4], [0,11.4,0], [], [0,10.5,34], [18,18,51]),
};
// Merlin's tail rotor is on the port side. Show it in the initial view.
CREWED_ASSETS.merlin.views.quarter.position[0] *= -1;
CREWED_ASSETS.merlin.views.side.position[0] *= -1;
