// Usage from frontend: node tools/capture-recorder-replay.mjs path/to/recorder.ndjson
import { writeFileSync } from 'node:fs';
import { createSimulation, SIM_STEP } from '../src/sim/simulation.js';
import { SNAPSHOT_EVERY } from '../src/sim/recorder.js';
import { FUSION } from '../src/sim/config/world.js';
import { recorderReplay } from './recorder-replay.mjs';

const output = process.argv[2];
if (!output) throw new Error('Supply the output NDJSON path');
const sim = createSimulation({ seed: '1', terrainSeed: '1' });
// Allow a first frame, a full status period, and one more frame before closing.
const framesPerStatus = Math.ceil(FUSION.statusInterval / (SIM_STEP * SNAPSHOT_EVERY));
const messages = recorderReplay(sim, () => sim.run((framesPerStatus + 2) * SNAPSHOT_EVERY));
writeFileSync(output, messages.map(message => JSON.stringify(message)).join('\n') + '\n');
const settle = messages[0].registration.mode_definition[0].settle_time;
process.stdout.write(JSON.stringify({ messages: messages.length, settle, firstFrameSeconds: sim.rec.frames[0].t }) + '\n');
