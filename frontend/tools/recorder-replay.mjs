// Offline observation of the recorder's cold start. No messages enter the game bus.
import { randomBytes, randomUUID } from 'node:crypto';
import { EPOCH_MS } from '../src/sim/rng.js';
import { SNAPSHOT_EVERY } from '../src/sim/recorder.js';
import { FUSION } from '../src/sim/config/world.js';
import { ICD_VERSION } from '../src/sim/sapient.js';

const MODE = 'Recorder availability';
const WAITING = 'Waiting for first replay frame';
const READY = 'Replay frame available';
const timestamp = ms => new Date(EPOCH_MS + ms).toISOString();

// Report IDs use the simulation's content timestamp and independent entropy.
// Calling the game's ulid() here would consume IDs from its seeded stream.
function reportId(ms) {
  const alphabet = '0123456789ABCDEFGHJKMNPQRSTVWXYZ';
  let bits = (BigInt(EPOCH_MS + ms) << 80n) | BigInt('0x' + randomBytes(10).toString('hex'));
  let result = '';
  for (let i = 0; i < 26; i++) {
    result = alphabet[Number(bits & 31n)] + result;
    bits >>= 5n;
  }
  return result;
}

function registration(nodeId, startMs, readyMs) {
  return {
    timestamp: timestamp(startMs), node_id: nodeId,
    additional_information: 'Offline replay of recorder availability. This software observer accepts no tasks or regions.',
    registration: {
      icd_version: ICD_VERSION, name: 'Simulation replay recorder',
      node_definition: [{ node_type: 'NODE_TYPE_OTHER', node_sub_type: ['Software replay observer'] }],
      capabilities: [{ category: 'configuration', type: 'role', value: 'Recorder availability status' }],
      config_data: [{ manufacturer: 'Bombadil simulation', model: 'Replay recorder observer' }],
      status_definition: {
        status_interval: { units: 'TIME_UNITS_SECONDS', value: FUSION.statusInterval },
        status_report: [{ category: 'STATUS_REPORT_CATEGORY_STATUS', type: 'Other', units: WAITING + ', ' + READY, on_change: true }],
      },
      mode_definition: [{
        mode_name: MODE, mode_type: 'MODE_TYPE_DEFAULT',
        mode_description: 'Reports whether the replay viewer can open a recorded frame.',
        settle_time: { units: 'TIME_UNITS_MILLISECONDS', value: readyMs - startMs },
        // Mandatory schema fields even for a software observer with no spatial input.
        task: {
          concurrent_tasks: 0,
          region_definition: {
            region_type: ['REGION_TYPE_AREA_OF_INTEREST'],
            region_area: [{ location_units: 'LOCATION_COORDINATE_SYSTEM_LAT_LNG_DEG_M', location_datum: 'LOCATION_DATUM_WGS84_E' }],
          },
        },
      }],
    },
  };
}

function status(nodeId, ms, value, info, system = 'SYSTEM_OK') {
  return {
    timestamp: timestamp(ms), node_id: nodeId,
    status_report: {
      report_id: reportId(ms), mode: MODE, system, info,
      status: [{ status_type: 'STATUS_TYPE_OTHER', status_level: 'STATUS_LEVEL_INFORMATION_STATUS', status_value: value }],
    },
  };
}

/** Observe one uninterrupted simulation run, from an empty recorder until the caller ends the capture. */
export function recorderReplay(sim, run) {
  if (sim.stepCount() !== 0 || sim.rec.frames.length) throw new Error('A recorder cold start is required');
  const startMs = Math.round(sim.state.time * 1000);
  let reset = false;
  const onReset = () => { reset = true; };
  sim.on('reset', onReset);
  try { run(); } finally { sim.off('reset', onReset); }
  if (reset) throw new Error('Recorder reset during capture');
  const frames = sim.rec.frames;
  if (!frames.length) throw new Error('No replay frame was recorded');
  if (frames.length !== Math.floor(sim.stepCount() / SNAPSHOT_EVERY)) throw new Error('Incomplete recorder history');

  const readyMs = Math.round(frames[0].t * 1000);
  const endMs = Math.round(sim.state.time * 1000);
  if (![startMs, readyMs, endMs].every(Number.isSafeInteger) || readyMs <= startMs || readyMs > endMs) {
    throw new Error('First frame falls outside the measured startup interval');
  }
  const nodeId = randomUUID();
  const messages = [registration(nodeId, startMs, readyMs),
    status(nodeId, startMs, WAITING, 'INFO_NEW'), status(nodeId, readyMs, READY, 'INFO_NEW')];
  // Availability persists until reset or shutdown. The observer repeats that
  // known state on its own declared cadence, even between recorded frames.
  const periodMs = FUSION.statusInterval * 1000;
  if (!Number.isSafeInteger(periodMs) || periodMs <= 0) throw new Error('Invalid recorder status interval');
  for (let ms = readyMs + periodMs; ms <= endMs; ms += periodMs) {
    messages.push(status(nodeId, ms, READY, 'INFO_UNCHANGED'));
  }
  messages.push(status(nodeId, endMs, READY, 'INFO_NEW', 'SYSTEM_GOODBYE'));
  return messages;
}
