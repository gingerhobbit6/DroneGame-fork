// The demo's dev tools and its kg score: drones launched on demand, the defence kept editable, warhead counted on the site, and the
// attacks the dev panel plans.

import { afterEach, beforeAll, describe, expect, it } from 'vitest';
import { createSimulation, SIM_STEP } from '../src/sim/simulation.js';
import { DRONES } from '../src/sim/config/index.js';
import { SITE_RULES } from '../src/sim/drones.js';
import { REACH_RULES } from '../src/sim/attack-area.js';
import { BUILD, STRUCTURES } from '../src/sim/config/index.js';
import { u } from '../src/sim/units.js';
import { DEMO_ATTACK, TYPE_TAGS, launchPlan, representativePlan, roleOf, typeTag } from '../src/demo/representative-attack.js';
import { systemChoices } from '../src/demo/DevPanel.jsx';
import { DEFAULT_SETTINGS, SETTINGS_KEY, cleanSettings, demoSettings, setDemoSettings } from '../src/demo/demo-context.js';

let sim;
beforeAll(() => { sim = createSimulation({ seed: '1', terrainSeed: '1' }); });
afterEach(() => { SITE_RULES.overrun = true; sim.commands.setDesignUnlocked(false); sim.commands.reset('clear'); });

const runFor = (seconds) => sim.run(Math.round(seconds / SIM_STEP));
// steps until nothing is queued or flying, or the time runs out
const runUntilQuiet = (limit = 1500) => { for (let t = 0; t < limit && (sim.state.devQueue.length || sim.drones.length); t += 5) runFor(5); };

describe('kg of warhead on the site', () => {
  it('adds each strike drone that reaches the site, by its warhead', () => {
    sim.commands.deploy('1', '1');
    expect(sim.state.siteKg).toBe(0);
    let flashes = 0;
    sim.on('siteHit', () => { flashes++; }); // the view lights the site up for each hit
    sim.commands.devLaunch([{ type: 'fpv', t: 0, bearing: 0 }, { type: 'fpv', t: 0, bearing: Math.PI }]); // nothing defends the site
    runUntilQuiet();
    expect(sim.state.leaks).toBe(2);
    expect(sim.state.siteKg).toBe(2 * DRONES.fpv.warhead);
    expect(flashes).toBe(2);
  });

  it('never ends the run when the demo has turned overrun off', () => {
    SITE_RULES.overrun = false;
    sim.commands.deploy('1', '1');
    sim.commands.devLaunch(Array.from({ length: 12 }, () => ({ type: 'fw', t: 0, bearing: null })));
    runUntilQuiet(3000);
    expect(sim.state.health).toBe(0);
    expect(sim.state.over).toBe(false);
    expect(sim.state.siteKg).toBe(12 * DRONES.fw.warhead);
  });

  it('starts again from nothing on a reset', () => {
    sim.commands.deploy('1', '1');
    sim.state.siteKg = 40;
    sim.commands.reset('keep');
    expect(sim.state.siteKg).toBe(0);
  });
});

describe('dev launches', () => {
  it('waits for each drone\'s time in simulation time, and skips types it does not know', () => {
    sim.commands.deploy('1', '1');
    expect(sim.commands.devLaunch([{ type: 'fpv', t: 0 }, { type: 'fpv', t: 10 }, { type: 'nonsense', t: 0 }])).toBeNull();
    runFor(1);
    expect(sim.drones.length).toBe(1);
    runFor(10);
    expect(sim.drones.length + sim.state.leaks).toBe(2);
  });

  it('keeps the defence editable during the attack only when unlocked', () => {
    sim.commands.deploy('1', '1');
    sim.state.wave = 1;
    expect(sim.designLocked()).toBe(true);
    sim.commands.setDesignUnlocked(true);
    expect(sim.designLocked()).toBe(false);
  });
});

describe('the attacks the dev panel plans', () => {
  it('sends the generic and Russian drones', () => {
    expect(DEMO_ATTACK).toEqual(expect.arrayContaining(['fpv', 'fo', 'fw', 'spotter', 'geran2', 'lancet3', 'orlan10', 'kvn', 'gerbera']));
    expect(DEMO_ATTACK.every((id) => !DRONES[id].origin || DRONES[id].origin === 'Russia')).toBe(true);
  });

  it('launches N strike drones from random directions, never a spotter', () => {
    const plan = launchPlan(['spotter', 'fpv', 'kvn'], 5);
    expect(plan).toHaveLength(5);
    expect(plan.every((p) => p.bearing === null && p.type !== 'spotter')).toBe(true);
    expect(launchPlan(['spotter'], 5)).toEqual([]);
  });

  it('tags each drone for the launch list, and explains every tag', () => {
    expect(['spotter', 'orlan10', 'fpv', 'molniya2', 'fo', 'kvn', 'fw', 'geran2', 'lancet3', 'gerbera'].map(typeTag))
      .toEqual(['S', 'S', 'FPV', 'FPV', 'FO', 'FO', 'FW', 'FW', 'LM', 'D']);
    for (const id of Object.keys(DRONES)) expect(TYPE_TAGS[typeTag(id)]).toBeDefined();
  });

  it('gives each drone a role', () => {
    expect(['orlan10', 'gerbera', 'geran2', 'lancet3', 'kvn', 'molniya2'].map(roleOf)).toEqual(['spotter', 'decoy', 'longRange', 'loiter', 'close', 'close']);
  });

  it('sends spotters first, every chosen type, and decoys with the long-range strike drones', () => {
    const russian = DEMO_ATTACK.filter((id) => DRONES[id].origin === 'Russia'), plan = representativePlan(russian);
    expect(plan[0].type).toBe('orlan10');
    expect(new Set(plan.map((p) => p.type))).toEqual(new Set(russian));
    const gerans = plan.filter((p) => p.type === 'geran2').length, decoys = plan.filter((p) => p.type === 'gerbera').length;
    expect(decoys).toBeGreaterThanOrEqual(gerans);
    for (let i = 1; i < plan.length; i++) expect(plan[i].t).toBeGreaterThanOrEqual(plan[i - 1].t);
  });
});

describe('what the dev options choose', () => {
  it('offers each kind its generic sizes, then its real products', () => {
    const [[generic, basic], [real, products]] = systemChoices('radar');
    expect([generic, real]).toEqual(['Generic', 'Real systems']);
    expect(basic).toEqual(expect.arrayContaining(['radar_s', 'radar', 'radar_l']));
    expect(products).toContain('radar_giraffe');
    expect(basic).not.toContain('radar_giraffe');
  });

  it('defaults to the five standard cards and every demo drone', () => {
    expect(DEFAULT_SETTINGS.cards).toEqual({ radar: ['radar'], camera: ['camera'], rf: ['rf'], jammer: ['jammer'], interceptor: ['interceptor'] });
    expect(DEFAULT_SETTINGS.drones).toEqual(DEMO_ATTACK);
  });

  it('keeps up to three systems a kind, each once, and reads an older single choice as one', () => {
    const clean = cleanSettings({ cards: { radar: ['radar_s', 'radar_s', 'radar', 'radar_l', 'radar_giraffe'], camera: 'camera_l' }, drones: [] });
    expect(clean.cards).toEqual({ radar: ['radar_s', 'radar', 'radar_l'], camera: ['camera_l'] });
  });

  it('keeps only known systems on their own kind\'s card, and known drones', () => {
    const clean = cleanSettings({ cards: { radar: 'radar_giraffe', camera: 'radar', gun: 'nonsense', laser: '' }, drones: ['geran2', 'nonsense', 'fpv'] });
    expect(clean.cards).toEqual({ radar: ['radar_giraffe'] });
    expect(clean.drones).toEqual(['fpv', 'geran2']); // catalogue order
    expect(cleanSettings(null)).toEqual(cleanSettings(DEFAULT_SETTINGS));
  });

  it('remembers the choice in storage, and copes with none', () => {
    const store = new Map(), storage = { getItem: (k) => store.get(k) ?? null, setItem: (k, v) => store.set(k, v) };
    setDemoSettings(storage, { cards: { gun: 'gun_s' }, drones: ['kvn'] });
    expect(JSON.parse(store.get(SETTINGS_KEY))).toEqual({ cards: { gun: ['gun_s'] }, drones: ['kvn'], starter: false, soldiers: [4, 8, 20] });
    const broken = { getItem: () => { throw new Error('blocked'); }, setItem: () => { throw new Error('blocked'); } };
    expect(demoSettings(broken)).toEqual(cleanSettings(DEFAULT_SETTINGS));
    expect(() => setDemoSettings(broken, DEFAULT_SETTINGS)).not.toThrow();
  });
});

describe('an empty wave', () => {
  it('sends nothing of its own, and lasts until the launched drones are done', () => {
    sim.commands.deploy('1', '1');
    sim.state.warnedWire = true;
    sim.commands.startWave({ empty: true });
    expect(sim.state.wave).toBe(1);
    expect(sim.state.queue).toEqual([]);
    sim.commands.devLaunch([{ type: 'fpv', t: 5, bearing: 0 }]);
    runFor(1);
    expect(sim.state.waveActive).toBe(true); // the drone is still waiting for its time
    runUntilQuiet();
    runFor(1);
    expect(sim.state.waveActive).toBe(false);
  });
});

describe('placing anywhere', () => {
  afterEach(() => { REACH_RULES.anywhere = false; });
  it('lets the demo place systems and soldiers outside the build ring and close to the station, but not off the map', () => {
    sim.commands.deploy('1', '1');
    const far = u(BUILD.maxDist + 1500);
    expect(sim.canPlace(far, 0, STRUCTURES.radar)).toBe(false);
    REACH_RULES.anywhere = true;
    const spot = [[far, 0], [-far, 0], [0, far], [0, -far]].find(([x, z]) => sim.canPlace(x, z, STRUCTURES.radar)); // not every spot is flat dry ground
    expect(spot).toBeDefined();
    expect(sim.canPlacePeople(...spot, 'open')).toBe(true);
    expect(sim.canPlace(u(1e6), 0, STRUCTURES.radar)).toBe(false);
  });
});

describe('soldiers on the map', () => {
  it('draws 4 as a fire team, 8 as a section and 20 as a platoon', async () => {
    const { echelonFor, ECHELON_MARK } = await import('../src/render/symbols.js');
    expect([4, 8, 20].map(echelonFor)).toEqual(['fireteam', 'section', 'platoon']);
    expect([4, 8, 20].map((n) => ECHELON_MARK[echelonFor(n)])).toEqual(['team', 2, 3]);
  });
});
