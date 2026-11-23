import { groundModelEntry, wheelMotions } from './catalogue-frames.js';

function vehicleSystem(id, title, subtitle, study, dimensions, centre, target, position, motions, detailName) {
  return groundModelEntry({ id, title, subtitle, study, dimensions, centre, motions,
    detailTarget: target, detailPosition: position, detailName });
}

const eightWheels = () => wheelMotions(['1l', '1r', '2l', '2r', '3l', '3r', '4l', '4r']);

export const SYSTEM_VEHICLE_ASSETS = {
  gun_skyranger: vehicleSystem('gun_skyranger', 'Boxer Skyranger 30', 'Wheeled air-defence vehicle', 36,
    [3.03, 3.95, 8.03], [0, 1.975, -0.027], [0, 3.05, -0.75], [2.6, 4.3, 2], eightWheels(), 'TURRET DETAIL'),
  gun_gepard: vehicleSystem('gun_gepard', 'Gepard', 'Tracked air-defence vehicle', 37,
    [3.65, 4.25, 7.75], [0, 2.12, 0.26], [0, 2.72, 1.97], [3.3, 3.8, 5.4], [], 'RADAR DETAIL'),
  missile_hvm: vehicleSystem('missile_hvm', 'Stormer HVM', 'Tracked launcher vehicle', 38,
    [2.8, 3.8, 5.4], [0, 1.9, 0], [0, 2.7, -0.65], [2.3, 3.8, 1.9], [], 'LAUNCHER DETAIL'),
  missile_skysabre: vehicleSystem('missile_skysabre', 'Sky Sabre', 'Land Ceptor launcher vehicle', 39,
    [3.41, 6.45, 9.9], [0, 3.225, 0.085], [0, 2.55, 3.85], [3.5, 3.5, 7.5], eightWheels(), 'CAB DETAIL'),
};
