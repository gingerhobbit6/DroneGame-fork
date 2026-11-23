import { groundModelEntry } from './catalogue-frames.js';

function radio(id, title, subtitle, study, dimensions, detailTarget, panelWidth, representativeSystem = false) {
  const equipment = { head: 'equipment_head', support: 'equipment_mount', mountHeight: 1.2, mode: 'mast' };
  if (panelWidth != null) equipment.panels = { node: 'equipment_panel', width: panelWidth };
  return {
    ...groundModelEntry({
      id, title, subtitle, study, dimensions, centre: [0, dimensions[1] / 2, 0.05], motions: [],
      detailTarget, detailPosition: [0.85, detailTarget[1] + 0.45, 1.1], detailName: 'SENSOR DETAIL',
      exportCategory: 'equipment', representativeSystem,
    }),
    equipment,
  };
}

export const RADIO_ASSETS = {
  radar: radio('radar', 'Robin Radar IRIS', 'Closed weather radome on representative tripod', 78,
    [.8055, 1.8245, .7275], [0, 1.52, 0]),
  radar_s: radio('radar_s', 'Echodyne EchoGuard', '203 mm sector panel, ventilated rear casting', 79,
    [.8055, 1.3825, .6950], [0, 1.31, 0], .203),
  radar_a800: radio('radar_a800', 'Blighter A800 Mk 2', 'One three-window sector module', 80,
    [.9267, 1.7745, .8000], [0, 1.50, 0], .608),
  radar_l: radio('radar_l', 'SPEXER 2000 3D MkIII', 'One closed antenna unit with rear cooling fins', 81,
    [.9267, 1.7745, .8000], [0, 1.53, 0], .60),
  radar_a400: radio('radar_a400', 'Blighter A400 / A402', 'One sector unit with paired W20S windows', 82,
    [.9267, 1.7495, .8000], [0, 1.49, 0], .67),
  rf: radio('rf', 'Dedrone RF-360', 'Tapered white radome with blue identity band', 83,
    [.8055, 1.6245, .6950], [0, 1.43, 0]),
  rf_s: radio('rf_s', 'MyDefence Wingman 103', 'Wearable receiver on an illustrative tripod adapter', 84,
    [.5976, 1.4645, .5150], [0, 1.37, 0]),
  rf_elysion: radio('rf_elysion', 'Elysion RF DF', 'Comparable R&S ADD557SR exterior, illustrative installation', 85,
    [1.1000, 2.4445, 1.1000], [0, 1.64, 0], null, true),
  rf_l: radio('rf_l', 'Aaronia AARTOS', 'IsoLOG 3D DF closed dome, white housing', 86,
    [.9600, 1.5995, 1.0025], [0, 1.43, 0]),
  rf_airfence: radio('rf_airfence', 'Sensofusion Airfence 7', 'Finned receiver with covert cuboid antenna', 87,
    [.8055, 1.9545, .6950], [0, 1.65, 0]),
};
