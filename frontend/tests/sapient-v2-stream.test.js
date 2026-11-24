import { describe, expect, it } from 'vitest';
import { bootstrapEntries, startSapientV2Stream } from '../src/ui/sapient-v2-stream.js';

const GEO = { e0: 500000, n0: 200000, packEast: 500000, packNorth: 200000, H0: 10,
  geoidSeparation: 45, lonFit: [0, 1, 0, 0, 0, 0], latFit: [51, 0, 1, 0, 0, 0] };
const NODE = 'e6a0486b-5a95-4059-a3f7-e750f0686a6e';
const FUSION = 'a6a0486b-5a95-4059-a3f7-e750f0686a6e';
const MISSING = 'b6a0486b-5a95-4059-a3f7-e750f0686a6e';
const base = { timestamp: '2026-01-01T00:00:00.000Z', node_id: NODE };
const registration = { ...base, registration: { icd_version: 'BSI Flex 335 v2.0',
  node_definition: [{ node_type: 'NODE_TYPE_RADAR' }], mode_definition: [{ detection_definition: [] }] } };
const status = { ...base, status_report: { report_id: '01KCEQ93ZE0QRD5Z7E5Q4A0J6K',
  system: 'SYSTEM_OK', info: 'INFO_NEW', mode: 'Detect' } };
const entry = (seq, type, msg, from = NODE) => ({ seq, type, msg, from, to: FUSION });

class Socket {
  sent = [];
  bufferedAmount = 0;
  close() { this.closed = true; }
  send(value) { this.sent.push(JSON.parse(value)); }
}

describe('opt-in v2 stream', () => {
  it('bootstraps only currently registered edge nodes in registration/status order', () => {
    const entries = [entry(1, 'status_report', status), entry(2, 'registration', registration),
      entry(3, 'status_report', status), entry(4, 'registration', { ...registration, node_id: FUSION }, FUSION)];
    expect(bootstrapEntries(entries, new Set([NODE])).map((item) => item.seq)).toEqual([2, 3]);
  });

  it('sends projected observations only after opening and never applies peer messages to the game', async () => {
    const listeners = new Set(), events = [], socket = new Socket();
    const stream = startSapientV2Stream({ geo: GEO, entries: [entry(1, 'registration', registration), entry(2, 'status_report', status)],
      activeIds: new Set([NODE]), fusionId: FUSION, listeners, onEvent: (event) => events.push(event),
      socketFactory: () => socket, location: { protocol: 'http:', host: '127.0.0.1:5199' } });
    expect(socket.sent).toHaveLength(0);
    expect(listeners.size).toBe(1);
    socket.onopen();
    expect(socket.sent.map((frame) => Object.keys(frame.message)[2])).toEqual(['registration', 'status_report']);
    expect(socket.sent.every((frame) => frame.source === 'real-map-pack')).toBe(true);
    for (const listener of listeners) listener(entry(3, 'detection_report', { ...base, detection_report: { report_id: 'bad' } }));
    await Promise.resolve();
    expect(stream.counts.excluded).toBe(1);
    socket.onmessage({ data: JSON.stringify({ kind: 'peer', type: 'task' }) });
    expect(events.at(-1)).toEqual({ kind: 'peer', type: 'task' });
    stream.stop();
    expect(listeners.size).toBe(0);
    expect(socket.closed).toBe(true);
  });

  it('rejects fictional geodesy and stops safely when its queue fills', () => {
    expect(() => startSapientV2Stream({ geo: null })).toThrow('A real map pack is required');
    const listeners = new Set(), events = [], socket = new Socket();
    startSapientV2Stream({ geo: GEO, entries: [], activeIds: new Set(), fusionId: FUSION, listeners,
      onEvent: (event) => events.push(event), socketFactory: () => socket, location: { protocol: 'http:', host: 'localhost' } });
    for (let i = 1; i <= 257; i++) for (const listener of listeners) listener(entry(i, 'registration', registration));
    expect(socket.closed).toBe(true);
    expect(events.at(-1).reason).toBe('queue-full');
    expect(listeners.size).toBe(0);
  });

  it('skips nodes whose registration was truncated and closes before a reset can mix runs', async () => {
    const listeners = new Set(), events = [], socket = new Socket();
    startSapientV2Stream({ geo: GEO, entries: [entry(1, 'registration', registration), entry(2, 'status_report', status)],
      activeIds: new Set([NODE, MISSING]), fusionId: FUSION, listeners, onEvent: (event) => events.push(event),
      socketFactory: () => socket, location: { protocol: 'http:', host: 'localhost' } });
    expect(events.some((event) => event.kind === 'bootstrap-incomplete' && event.missing === 1)).toBe(true);
    socket.onopen();
    for (const listener of listeners) listener(entry(3, 'detection_report', { ...base, node_id: MISSING }, MISSING));
    await Promise.resolve();
    expect(socket.sent).toHaveLength(2);
    for (const listener of listeners) listener(entry(1, 'registration', registration));
    expect(socket.closed).toBe(true);
    expect(events.at(-1).reason).toBe('run-reset');
  });
});
