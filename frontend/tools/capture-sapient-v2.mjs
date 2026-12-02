// Reproducible, untruncated v2 projection of one run on the real-coordinate test pack.
// Usage: node tools/capture-sapient-v2.mjs C:/path/to/capture.ndjson
import { writeFileSync } from 'node:fs';
import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { createSimulation } from '../src/sim/simulation.js';
import { bus } from '../src/sim/sapient.js';
import { terrainState } from '../src/sim/terrain.js';
import { parsePack, worldId } from '../src/sim/world-pack.js';
import { projectSapientV2 } from '../src/sapient-v2/project.js';
import { CENTRE, fixtureParts } from '../tests/support/fixture-pack.js';
import { MIXED, play, setUp } from '../tests/support/scenarios.js';

const output = process.argv[2];
if (!output) throw new Error('Provide an NDJSON output path');
const hash = 'a'.repeat(64);
const parts = fixtureParts();
const pack = parsePack({ ...parts.header, gridsSha256: hash }, parts.grids, parts.features);
const sim = createSimulation({ seed: '1', terrainSeed: '1' });
sim.registerPack(pack);
const world = worldId(hash, CENTRE.east, CENTRE.north);
if (sim.commands.deploy('1', world)) throw new Error('Could not deploy the fixture world');

const lines = [];
let excluded = {}, warnings = {}, counts = {};
let total = 0;
const capture = (entry) => {
  // A new run resets sequence numbers; discard its preceding deployment preview.
  if (entry.seq === 1) {
    lines.length = 0;
    total = 0;
    excluded = {};
    warnings = {};
    counts = {};
  }
  total++;
  counts[entry.type] = (counts[entry.type] || 0) + 1;
  try {
    const result = projectSapientV2(entry.msg, { geo: terrainState.data.geo });
    lines.push(JSON.stringify(result.message));
    for (const item of result.warnings) warnings[item.code] = (warnings[item.code] || 0) + 1;
  } catch (error) {
    const code = error.code || 'PROJECTION_ERROR';
    excluded[code] = (excluded[code] || 0) + 1;
  }
};
bus.listeners.add(capture);
try {
  setUp(sim, { seed: '1', laydown: MIXED });
  play(sim, 1);
  assert.deepEqual(excluded, {}, 'Every ordinary message in the fixture should project');
  for (const kind of ['registration', 'registration_ack', 'status_report', 'detection_report',
    'alert', 'alert_ack', 'task', 'task_ack']) {
    assert.ok(counts[kind] > 0, 'Expected fixture message type ' + kind);
  }
  sim.net.injectFault();
  assert.deepEqual(excluded, { INVALID_MESSAGE: 1, UNSUPPORTED_ERROR_PACKET: 1 },
    'Expected only the deliberate malformed detection and its synthetic Error to be excluded');
} finally { bus.listeners.delete(capture); }
const digest = sim.digest();
assert.equal(digest, 'f787a943', 'The export listener must preserve the reference run');
const ndjson = lines.join('\n') + '\n';
const sha256 = createHash('sha256').update(ndjson, 'utf8').digest('hex');
writeFileSync(output, ndjson);
const report = { standard: 'BSI Flex 335 v2.0', scope: 'Test-pack simulation, one wave, complete bus listener',
  world, total, projected: lines.length, excluded, warnings, counts, digest, sha256,
  retainedByGame: bus.entries.length };
writeFileSync(`${output}.report.json`, JSON.stringify(report, null, 2) + '\n');
process.stdout.write(JSON.stringify(report) + '\n');
