// Builds the demo's ready-made defence for each of the three real maps, with no browser: decodes the pack, cuts the world at the
// pack's middle, places a small starter kit where the assistant would put it, wires it, and plays waves on a fixed seed to check that
// it holds for about three waves without being unbeatable. Then it tries one more system of each kind to see which helps most.
// Writes, for each map, demo-maps/<pack>.auto.laydown.json (what openLaydown reads; a hand-made <pack>.laydown.json is never touched)
// and one demo-maps/demo-seeds.json keyed by pack file name.
//
//   NODE_OPTIONS=--max-old-space-size=4096 node tools/demo-laydowns.mjs [pack.sgmap | pack-name ...] [--packs <dir>] [--out <dir>] [--seeds N] [--dry]
//
// With no pack named, the three demo maps in the packs folder (default ~/site-guard-maps/packs). A name or a path may be given for any
// other pack. Everything is deterministic: spots come from suggestSpot (which draws no random numbers) and the waves from the seed.
// The simulation keeps its random streams at module level, so maps and trials run one after another in this one thread.
// Decoding a pack is large (100 MB and more): run it at BelowNormal priority, as the other heavy jobs here are.

import { readFileSync, writeFileSync, mkdirSync } from 'node:fs';
import { homedir } from 'node:os';
import { basename, dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { decodePack } from '../src/api/pack-store.js';
import { createSimulation, SIM_STEP } from '../src/sim/simulation.js';
import { worldId } from '../src/sim/world-pack.js';
import { DRONES, DRONE_CLASSES, ECONOMY, GAME_VERSION, STRUCTURES } from '../src/sim/config/index.js';
import { effectorFor, systemFor } from '../src/ui/assistant/guide.js';
import { suggestSpot } from '../src/ui/assistant/spots.js';
import { readable } from '../src/ui/dock/open-laydown.js';

const HERE = dirname(fileURLToPath(import.meta.url));
const argv = process.argv.slice(2);
const opt = (name, fallback) => { const i = argv.indexOf(name); return i < 0 ? fallback : argv[i + 1]; };
const PACKS = resolve(opt('--packs', join(homedir(), 'site-guard-maps', 'packs')));
const OUT = resolve(opt('--out', join(HERE, '..', 'demo-maps')));
const DRY = argv.includes('--dry');
const named = argv.filter((a, i) => !a.startsWith('--') && !['--packs', '--out', '--seeds'].includes(argv[i - 1]));
export const MAPS = ['area_207_726', 'area_371_588', 'area_484_151', 'area_529_179', 'mojave_ivanpah']; // mountains, forest, temperate, urban, desert

export const WAVES_PLAYED = 4;   // waves the preset is judged through
export const TARGET_SURVIVE = 3; // it should hold this many waves in the test, and fall (or be badly hurt) soon after
const MAX_WAVE_SECONDS = 3000;   // game seconds before a wave is cut off, as the lab does
const TRIAL_WAVES = 6;           // how far a trial plays on: past the target, to see where it falls

// A mild attack: first-person-view strikes, with a fixed-wing drone later (waves.js sends one from wave 2). No fibre-optic, so a
// jammer has something to do and a novice is not met by something nothing in the starter kit can answer.
export const MIX = ['fpv', 'fw'];
export const SEEDS = Array.from({ length: Math.max(1, Number(opt('--seeds', 8)) || 8) }, (_, i) => String(i + 1)); // --seeds N widens the search, as a dense forest needed

const log = (...a) => console.log(...a);

// ---- the world ----

const fileOf = (arg) => (/\.sgmap$/i.test(arg) ? resolve(arg) : join(PACKS, `${arg}.sgmap`));
const nameOf = (arg) => basename(arg).replace(/\.sgmap$/i, '');

async function loadMap(arg) {
  const data = readFileSync(fileOf(arg));
  const { pack } = await decodePack(data.buffer.slice(data.byteOffset, data.byteOffset + data.byteLength)); // copy out: a Buffer can share its memory
  return { hash: pack.hash, header: pack.header, grids: pack.grids, features: pack.features, outlines: pack.outlines };
}

// One simulation, put on the world cut at the pack's middle (sim.commands.deploy calls cutWorld).
function openWorld(pack, seed) {
  const sim = createSimulation();
  sim.registerPack(pack);
  const world = worldId(pack.hash, pack.header.east, pack.header.north);
  const problem = sim.commands.deploy(seed, world);
  if (problem) throw new Error(`${pack.header.name}: ${problem}`);
  return { sim, world };
}

// ---- building a laydown ----

// The threats the mix sends, as the assistant judges systems against them.
const threats = () => DRONE_CLASSES.filter((d) => MIX.includes(d.id));

// A kit places one system of each role in turn (radar, camera, jammer, then one or two interceptors), each where suggestSpot says is
// best given what is already down. The system for each role starts as the assistant's own choice (systemFor / effectorFor) and the
// search tries the models after it, so it is the kit the guide would build, nudged until the demo behaves.
const ROLES = ['radar', 'camera', 'jammer', 'interceptor'];
const ALTERNATES = { // models to try after the assistant's own choice: all cheap against the $15m budget
  radar: ['radar_a400', 'radar_a800', 'radar'], camera: ['camera_podview', 'camera', 'camera_spyke'],
  jammer: ['jammer_kvertus', 'jammer_skywiper', 'jammer_dgtac'], interceptor: ['interceptor_s', 'interceptor', 'interceptor_p1'],
};

function ownChoice(role) {
  const t = threats();
  if (role === 'interceptor') return systemFor('interceptor', t, ECONOMY.budget) ?? effectorFor(DRONES.fw, ECONOMY.budget);
  return systemFor(role, t, ECONOMY.budget);
}
const optionsFor = (role) => [...new Set([ownChoice(role)?.id, ...ALTERNATES[role]].filter(Boolean))];

// Where each system goes, one after another so each spot takes the ones before into account. Returns [{ id, x, z }].
function layOut(sim, ids) {
  const plan = [];
  for (const id of ids) {
    const spot = suggestSpot(sim, STRUCTURES[id], null);
    if (!spot) throw new Error(`no ground for ${id}`);
    const problem = sim.commands.place(id, spot.x, spot.z);
    if (problem) throw new Error(`${id} at ${spot.x.toFixed(1)},${spot.z.toFixed(1)}: ${problem}`);
    plan.push({ id, x: spot.x, z: spot.z });
  }
  return plan;
}

function setUp(sim, seed, plan) {
  sim.state.seed = String(seed);
  sim.commands.reset('clear');
  sim.state.started = true;
  const lit = sim.commands.setConditions('day') || sim.commands.setAttack(MIX);
  if (lit) throw new Error(lit);
  for (const { id, x, z } of plan) {
    const problem = sim.commands.place(id, x, z);
    if (problem) throw new Error(`${id}: ${problem}`);
  }
  sim.commands.autoWire();
  sim.state.warnedWire = true;
}

// ---- playing ----

// Plays waves one after another and records each. Stops when the site falls or after `waves`.
function play(sim, waves, resupply = true) {
  const per = [];
  let prevKills = 0, prevLeaks = 0;
  while (!sim.state.over && sim.state.wave < waves) {
    sim.commands.startWave();
    for (let n = 0, cap = MAX_WAVE_SECONDS / SIM_STEP; sim.state.waveActive && !sim.state.over && n < cap; n++) sim.step(SIM_STEP);
    const s = sim.state;
    per.push({ wave: s.wave, health: Math.max(0, s.health), kills: s.kills - prevKills, leaks: s.leaks - prevLeaks, over: s.over, budget: Math.round(s.budget) });
    prevKills = s.kills; prevLeaks = s.leaks;
    if (!s.over && resupply) sim.commands.resupply();
  }
  const last = per[per.length - 1];
  return { per, survived: per.filter((w) => !w.over).length, health: last ? last.health : 100, over: !!last?.over };
}

// One trial: this plan on this seed.
function trial(sim, seed, plan, waves = TRIAL_WAVES, resupply = true) {
  setUp(sim, seed, plan);
  const spent = ECONOMY.budget - sim.state.budget;
  return { seed, spent, ...play(sim, waves, resupply) };
}

// How far a trial is from what the demo wants: it holds TARGET_SURVIVE waves with some damage by then, and is neither beaten before
// that nor unbeatable. Lower is better.
function misfit(t) {
  const atTarget = t.per[TARGET_SURVIVE - 1];
  if (t.survived < TARGET_SURVIVE) return 100 + (TARGET_SURVIVE - t.survived) * 10; // falls too soon
  if (!t.over) return 50 + (t.health < 50 ? 0 : t.health - 50) / 5 + (t.survived - TARGET_SURVIVE) * 5; // never falls in the trial
  return Math.abs(t.survived - TARGET_SURVIVE) * 5 + (atTarget ? Math.max(0, atTarget.health - 70) / 10 : 0); // falls in wave 4 (or 5): ideal
}
const mean = (a) => a.reduce((s, x) => s + x, 0) / Math.max(a.length, 1);
// One number for how well a defence did, to compare a kit with the same kit plus one system: waves held, then health left over the first four.
const standing = (t) => (t.over ? t.survived : t.survived + 1) + mean(t.per.slice(0, WAVES_PLAYED).map((w) => w.health)) / 1000;
const showTrial = (t) => `survived ${t.survived}${t.over ? ' (fell)' : ''}  health ${t.per.map((w) => Math.round(w.health)).join('/')}  leaks ${t.per.map((w) => w.leaks).join('/')}`;

// ---- the search ----

async function tune(arg) {
  const t0 = Date.now(), name = nameOf(arg);
  const pack = await loadMap(arg);
  const { sim, world } = openWorld(pack, SEEDS[0]);
  log(`\n== ${name}  "${pack.header.name}"  ${world}   (loaded in ${((Date.now() - t0) / 1000).toFixed(0)} s)`);

  const fresh = () => { sim.commands.reset('clear'); sim.state.started = true; sim.commands.setConditions('day'); sim.commands.setAttack(MIX); };
  const options = Object.fromEntries(ROLES.map((r) => [r, optionsFor(r)]));
  log(`  models tried: ${ROLES.map((r) => `${r} ${options[r].join('/')}`).join('; ')}`);

  // Kits: the assistant's own choice for everything, then each role moved along one model at a time, then all together; each with one
  // and with two interceptors.
  const picks = [[0, 0, 0, 0]];
  for (let r = 0; r < ROLES.length; r++) for (let k = 1; k < options[ROLES[r]].length; k++) picks.push(picks[0].map((v, i) => (i === r ? k : v)));
  for (let k = 1; k < 3; k++) picks.push(ROLES.map((role) => Math.min(k, options[role].length - 1)));
  const kits = [];
  for (const pick of picks) for (const guns of [1, 2]) kits.push([...ROLES.slice(0, 3).map((r, i) => options[r][pick[i]]), ...Array(guns).fill(options.interceptor[pick[3]])]);

  // Stage 1: every kit on three seeds.
  const first = SEEDS.slice(0, 3), scored = [];
  for (const ids of kits) {
    fresh();
    let plan;
    try { plan = layOut(sim, ids); } catch (e) { log(`  ${ids.join(' ')}: ${e.message}`); continue; }
    const ts = first.map((seed) => trial(sim, seed, plan));
    const m = mean(ts.map(misfit)), spent = ts[0].spent;
    log(`  ${ids.join(' ').padEnd(80)} $${(spent / 1e6).toFixed(2)}m  survived ${ts.map((t) => t.survived + (t.over ? '' : '+')).join('/')}  misfit ${m.toFixed(1)}`);
    scored.push({ ids, plan, misfit: m, spent, signature: ts.map((t) => `${t.survived}${t.over ? '' : '+'}`).join('/') });
  }
  if (!scored.length) throw new Error(`${name}: no kit could be laid out`);
  scored.sort((a, b) => a.misfit - b.misfit || a.spent - b.spent);

  // Stage 2: the best four that played differently (many kits fall on the same wave and say nothing new) on every seed, each with one more system of each role. The winner is the kit and seed where the plain
  // defence is nearest the target and a further system helps most.
  let best = null;
  const distinct = scored.filter((c, i) => scored.findIndex((o) => o.signature === c.signature) === i).slice(0, 4);
  for (const cand of distinct) {
    const bases = SEEDS.map((seed) => trial(sim, seed, cand.plan));
    const extras = {};
    for (const [r, role] of ROLES.entries()) {
      fresh(); layOut(sim, cand.ids); // so the extra's spot takes the kit into account
      const [more] = layOut(sim, [r < 3 ? cand.ids[r] : cand.ids[3]]);
      const plan = [...cand.plan, more];
      extras[role] = { more, trials: SEEDS.map((seed) => trial(sim, seed, plan)) };
    }
    const rows = SEEDS.map((seed, i) => {
      const gains = ROLES.map((role) => standing(extras[role].trials[i]) - standing(bases[i]));
      const top = gains.indexOf(Math.max(...gains));
      return { seed, base: bases[i], misfit: misfit(bases[i]), gain: gains[top], role: ROLES[top], gains };
    });
    const pick = rows.filter((r) => r.misfit < 20 && r.gain >= 0.5).sort((a, b) => a.misfit - b.misfit || b.gain - a.gain)[0];
    log(`  candidate ${cand.ids.join(' ')}: mean misfit over ${SEEDS.length} seeds ${mean(rows.map((r) => r.misfit)).toFixed(1)}; seed:survived/best-extra-gain ${rows.map((r) => `${r.seed}:${r.base.survived}${r.base.over ? '' : '+'}/${r.role[0]}${r.gain.toFixed(1)}`).join(' ')}${pick ? `  -> seed ${pick.seed}` : '  (no seed where an extra clearly helps)'}`);
    const value = pick ? pick.misfit - 3 * Math.min(pick.gain, 3) : Infinity; // an extra that visibly helps counts for more than hitting the target to the wave
    if (pick && (!best || value < best.value)) best = { cand, rows, extras, pick, value };
  }
  if (!best) throw new Error(`${name}: no kit meets the target on any seed; widen the search (ALTERNATES, SEEDS, MIX)`);

  const { cand, pick, extras, rows } = best, i = SEEDS.indexOf(pick.seed);
  log(`  chosen: ${cand.ids.join(' ')} on seed ${pick.seed}: plain ${showTrial(pick.base)}`);
  const extraRows = ROLES.map((role) => {
    const t = extras[role].trials[i];
    log(`    + ${role.padEnd(11)} (${extras[role].more.id.padEnd(16)}) ${showTrial(t)}`);
    return { kind: role, id: extras[role].more.id, x: extras[role].more.x, z: extras[role].more.z, wavesSurvived: t.survived, fell: t.over,
      health: t.per.map((w) => w.health), leaks: t.per.map((w) => w.leaks), standing: standing(t), meanGainOverSeeds: mean(rows.map((r) => r.gains[ROLES.indexOf(role)])) };
  }).sort((a, b) => b.standing - a.standing);
  log(`  best extra: ${extraRows[0].kind} (${extraRows[0].id})`);

  // For the demo's author: how it goes if the player never presses resupply between waves
  const dry = trial(sim, pick.seed, cand.plan, TRIAL_WAVES, false);
  log(`  without resupply: ${showTrial(dry)}`);

  // The saved laydown is the plain kit in the game's own format, with the attack mix and conditions in it.
  setUp(sim, pick.seed, cand.plan);
  const spec = JSON.parse(JSON.stringify(sim.currentLaydown()));
  if (!readable(spec)) throw new Error(`${name}: the laydown does not pass readable()`);
  const baseline = { withoutResupply: { survived: dry.survived, fell: dry.over }, systems: cand.plan.length, ids: cand.ids, spentUsd: pick.base.spent, budgetUsd: ECONOMY.budget, survived: pick.base.survived, fell: pick.base.over, per: pick.base.per };
  return { name, world, spec, seed: pick.seed, baseline, extras: extraRows, ms: Date.now() - t0 };
}

async function main() {
  const maps = named.length ? named : MAPS;
  const seeds = {};
  for (const arg of maps) {
    const r = await tune(arg), best = r.extras[0];
    seeds[r.name] = {
      seed: r.seed, world: r.world, wavesSurvived: r.baseline.survived, fellInTrial: r.baseline.fell, trialWaves: TRIAL_WAVES, mix: MIX,
      bestExtra: { kind: best.kind, id: best.id, x: best.x, z: best.z, wavesSurvived: best.wavesSurvived, fell: best.fell },
      extras: r.extras, baseline: r.baseline,
    };
    if (!DRY) {
      mkdirSync(OUT, { recursive: true });
      writeFileSync(join(OUT, `${r.name}.auto.laydown.json`), `${JSON.stringify({ name: `Demo defence, ${r.name}`, world: r.world, game_version: GAME_VERSION, spec: r.spec, seed: r.seed }, null, 1)}\n`);
    }
  }
  if (!DRY) {
    const file = join(OUT, 'demo-seeds.json');
    let old = {};
    try { old = JSON.parse(readFileSync(file, 'utf8')); } catch { /* none yet */ }
    writeFileSync(file, `${JSON.stringify({ ...old, ...seeds }, null, 1)}\n`);
    log(`\nWrote ${maps.length} auto laydown(s) and demo-seeds.json to ${OUT}`);
  }
}

if (process.argv[1] && resolve(process.argv[1]) === fileURLToPath(import.meta.url)) await main();
