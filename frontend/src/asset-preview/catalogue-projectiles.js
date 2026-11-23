import { modelEntry, rotorMotions, propellerMotion } from './catalogue-frames.js';

// This maps the flying body to its existing game effector. Launcher models keep
// their own IDs, so selecting CAMM never silently replaces a Sky Sabre vehicle.
export const PROJECTILE_MODEL_IDS = {
  missile_skysabre: 'camm', missile_l: 'amraam', missile_hvm: 'starstreak',
  missile_rr: 'lmm', missile: 'coyote2', missile_s: 'frankenburg_mk1',
  interceptor: 'sting', interceptor_p1: 'p1sun', interceptor_s: 'dronehunter', interceptor_l: 'merops',
};
const axialQuad = () => Array.from({ length: 4 }, (_, i) => ({
  key: `rotor_${i + 1}`, name: `rotor_${i + 1}`, axis: 'z', speed: i % 2 ? 35 : -35,
}));
function projectile(id, title, subtitle, study, dimensions, motions = [], centre = [0, 0, 0]) {
  const length = Math.max(...dimensions), drone = motions.length > 0;
  return { ...modelEntry({ id, title, subtitle, study, dimensions, motions, centre,
    group: drone ? 'Interceptor drones' : 'Missiles', control: drone ? 'Spin propellers' : '',
    detailTarget: [0, centre[1], dimensions[2] * .28],
    detailPosition: [length * .4, centre[1] + length * .23, dimensions[2] * .8], detailName: 'NOSE DETAIL' }),
    projectileModel: true, exportCategory: drone ? 'aircraft' : 'projectile' };
}
export const PROJECTILE_ASSETS = {
  camm: projectile('camm', 'MBDA CAMM', 'Standard CAMM with deployed tail fins', 68, [.47, .47, 3.22]),
  amraam: projectile('amraam', 'AIM-120C AMRAAM', 'Clipped-fin interpretation for NASAMS', 69, [.44, .44, 3.68]),
  starstreak: projectile('starstreak', 'Thales Starstreak', 'Full-round exterior with three dart shapes', 70, [.27, .27, 1.42]),
  lmm: projectile('lmm', 'Thales LMM Martlet', 'Forward and aft cruciform fins', 71, [.27, .27, 1.32]),
  coyote2: projectile('coyote2', 'RTX Coyote Block 2', 'Turbine-powered version; estimated scale', 72, [.59, .59, 1.22]),
  frankenburg_mk1: projectile('frankenburg_mk1', 'Frankenburg Mark I', '0.65 m body; approximate fin dimensions', 73, [.19, .19, .67]),
  sting: projectile('sting', 'Wild Hornets STING', 'Axial quad-rotor interpretation; estimated scale', 74, [.70, .70, .69], axialQuad()),
  p1sun: projectile('p1sun', 'SkyFall P1-SUN', 'BEDEX exhibit appearance; estimated scale', 75, [.72, .72, .80], axialQuad()),
  dronehunter: projectile('dronehunter', 'Fortem DroneHunter F700', 'Hexacopter with closed net cartridges', 76,
    [1.99, .70, 1.64], rotorMotions(Array.from({ length: 6 }, (_, i) => `rotor_${i + 1}`)), [0, .35, 0]),
  merops: projectile('merops', 'MEROPS AS3 Surveyor', 'Winged pusher interceptor; estimated scale', 77, [1.25, .50, 1.0], [propellerMotion()], [0, .06, 0]),
};
