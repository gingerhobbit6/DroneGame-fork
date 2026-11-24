import { expect, it } from 'vitest';
import { createSimulation } from '../src/sim/simulation.js';
import { SNAPSHOT_EVERY } from '../src/sim/recorder.js';
import { uuid } from '../src/sim/sapient.js';
import { recorderReplay } from '../tools/recorder-replay.mjs';

function advance(sim, steps, dt) {
  for (let i = 0; i < steps; i++) sim.step(dt);
}

it('measures the actual first frame, including with a different simulation timestep', () => {
  const sim = createSimulation({ seed: '1', terrainSeed: '1' });
  const messages = recorderReplay(sim, () => {
    advance(sim, SNAPSHOT_EVERY - 1, 0.075);
    expect(sim.rec.frames).toHaveLength(0);
    sim.step(0.075);
    expect(sim.rec.frames).toHaveLength(1);
    advance(sim, 100, 0.075);
  });
  const [registration, initial, ready, heartbeat, goodbye] = messages;
  expect(messages).toHaveLength(5);
  expect(registration.registration.mode_definition[0].settle_time)
    .toEqual({ units: 'TIME_UNITS_MILLISECONDS', value: 750 });
  expect(Date.parse(ready.timestamp) - Date.parse(registration.timestamp)).toBe(750);
  expect(initial.status_report.status[0].status_value).toBe('Waiting for first replay frame');
  expect(ready.status_report.status[0].status_value).toBe('Replay frame available');
  expect(heartbeat.status_report.info).toBe('INFO_UNCHANGED');
  expect(Date.parse(heartbeat.timestamp) - Date.parse(ready.timestamp)).toBe(5000);
  expect(goodbye.status_report.system).toBe('SYSTEM_GOODBYE');
  expect(new Set(messages.slice(1).map(m => m.status_report.report_id)).size).toBe(4);
});

it('requires a witnessed cold start, a real first frame and a single run', () => {
  const sim = createSimulation({ seed: '1', terrainSeed: '1' });
  expect(() => recorderReplay(sim, () => sim.step())).toThrow(/no replay frame/i);
  expect(() => recorderReplay(sim, () => {})).toThrow(/cold start/i);
  sim.commands.reset('clear');
  expect(() => recorderReplay(sim, () => {
    sim.commands.reset('clear');
    advance(sim, SNAPSHOT_EVERY);
  })).toThrow(/reset/i);
});

it('rejects a missing first frame and leaves the simulation result reproducible', () => {
  const sim = createSimulation({ seed: '1', terrainSeed: '1' });
  expect(() => recorderReplay(sim, () => {
    advance(sim, 3 * SNAPSHOT_EVERY);
    sim.rec.frames.shift();
  })).toThrow(/incomplete/i);
  sim.commands.reset('clear');
  const messages = recorderReplay(sim, () => advance(sim, 2 * SNAPSHOT_EVERY));
  const digest = sim.digest();
  const nextGameId = uuid();
  sim.commands.reset('clear');
  advance(sim, 2 * SNAPSHOT_EVERY);
  expect(digest).toBe(sim.digest());
  expect(nextGameId).toBe(uuid());
  expect(messages[0].registration.mode_definition[0].settle_time.value).toBe(500);
});
