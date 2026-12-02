// Transit flight references, checked 16 November 2026. These are not combat
// performance envelopes. Sensor signatures, hit points and route heights are
// scenario assumptions, separate from the visible model's dimensions.
import { DRONES } from './drones.js';

const common = { role: 'traffic', kind: 'Aircraft', links: {}, rfEmitter: false,
  jamResist: 1, adapt: 0, evade: 1, damage: 0, warhead: 0, cost: 0, color: 0x91b5c8,
  rfPower: 0, hp: 120, sound: 12, rcs: 5, alt: [250, 500], bank: .15 };
const entry = (id, name, speed, size, helicopter, basis, source) => ({
  ...common, id, name, label: name, speed, size,
  model: helicopter ? 'heli' : 'plane', airframe: helicopter ? 'Helicopter' : 'Fixed wing',
  seenAs: helicopter ? 'Multirotor' : 'Fixed wing',
  turnRate: helicopter ? .22 : .08, climbRate: helicopter ? 6 : 12,
  speedRef: { basis, source },
});

export const AIRCRAFT = {
  apache: entry('apache', 'AH-64E Apache', 65, 14.6, true,
    '65 m/s transit assumption, below Boeing’s 150+ knot maximum level-flight figure.',
    'https://www.boeing.com/defense/military-rotorcraft/ah-64-apache'),
  dauphin: entry('dauphin', 'AS365N3 Dauphin', 70, 13.73, true,
    '70 m/s transit assumption, below the AS365 operator’s 140-knot cruise reference.',
    'https://www.mcdermottaviation.com/our-aircraft/as365-dauphin/'),
  chinook: entry('chinook', 'RAF Chinook', 75, 30.1, true,
    '75 m/s transit assumption. Boeing’s CH-47F family reference is 291 km/h cruise; load and UK variant differ.',
    'https://www.boeing.com/defense/military-rotorcraft/h-47-chinook'),
  merlin: entry('merlin', 'Merlin Mk2', 72, 22.8, true,
    '72 m/s transit assumption, below the Royal Navy’s 160-knot general speed figure, which is not labelled cruise.',
    'https://www.royalnavy.mod.uk/equipment/aircraft/merlin'),
  a400m: entry('a400m', 'A400M Atlas', 210, 45.1, false,
    '210 m/s cruise approximation. The French Air Force publishes Mach 0.68-0.72; 295.1 m/s sound speed is assumed at cruise altitude.',
    'https://www.defense.gouv.fr/air/nos-aeronefs/nos-avions/airbus-a400m-atlas'),
  typhoon: entry('typhoon', 'Typhoon FGR4', 230, 15.96, false,
    '230 m/s subsonic transit assumption, not a claim about maximum or combat speed.',
    'https://www.raf.mod.uk/aircraft/current-aircraft/typhoon-fgr41/'),
  boeing747: entry('boeing747', 'Boeing 747-8I', .855 * 295.1, 76.3, false,
    'Boeing publishes Mach 0.855 cruise. Conversion assumes 295.1 m/s sound speed near 11 km; wind and atmosphere are simplified.',
    'https://www.boeing.com/content/dam/boeing/v2/airports/acaps/747-8_Rev_D.pdf'),
};
AIRCRAFT.boeing747.hp = 300; AIRCRAFT.boeing747.rcs = 30; AIRCRAFT.boeing747.sound = 25;
AIRCRAFT.a400m.rcs = 15;

export const TRAFFIC_TYPES = {
  ...AIRCRAFT,
  bird: { ...common, id: 'bird', name: 'Bird', label: 'Bird', kind: 'Bird', model: 'bird',
    airframe: 'Bird', seenAs: 'Fixed wing', speed: 14, size: .8, hp: 1, sound: .05,
    rcs: .01, color: 0xa9b99d, alt: [30, 120], turnRate: .7, climbRate: 3,
    speedRef: { basis: '14 m/s generic bird scenario assumption; no particular species.', source: null } },
};
export const MILITARY_AIRCRAFT = ['apache', 'dauphin', 'chinook', 'merlin', 'a400m', 'typhoon'];
export const airframeDef = id => DRONES[id] ?? TRAFFIC_TYPES[id];
