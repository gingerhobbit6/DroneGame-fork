// @vitest-environment jsdom
import { cleanup, fireEvent, render } from '@testing-library/react';
import { afterEach, expect, it, vi } from 'vitest';
import { bus } from '../src/sim/sapient.js';
import { terrainState } from '../src/sim/terrain.js';
import { MessagesTab } from '../src/ui/dock/MessagesTab.jsx';
import { GameContext } from '../src/ui/hooks.js';

const GEO = { e0: 500000, n0: 200000, packEast: 500000, packNorth: 200000, H0: 10,
  geoidSeparation: 45, lonFit: [0, 1, 0, 0, 0, 0], latFit: [51, 0, 1, 0, 0, 0] };
const NODE = 'e6a0486b-5a95-4059-a3f7-e750f0686a6e';
const status = { timestamp: '2026-01-01T00:00:00Z', node_id: NODE, status_report: {
  report_id: '01KCEQ93ZE0QRD5Z7E5Q4A0J6K', system: 'SYSTEM_OK', info: 'INFO_NEW', mode: 'Detect',
} };
const originalTerrain = terrainState.data;

function mount(toast = vi.fn()) {
  const net = { nodes: new Map(), gui: { nodeId: 'gui', name: 'GUI' }, fusion: { nodeId: 'fusion' }, nameOf: () => 'Radar' };
  const sim = { net, on: vi.fn(), off: vi.fn() };
  const game = { sim, commands: { clearMessages: vi.fn(), injectFault: vi.fn() }, toast };
  render(<GameContext.Provider value={game}><MessagesTab active={false} /></GameContext.Provider>);
  return toast;
}

afterEach(() => {
  cleanup(); vi.restoreAllMocks(); terrainState.data = originalTerrain;
  bus.entries.length = 0; bus.seq = 0; bus.counts = {};
});

it('makes one v2 download per click and offers the conversion report separately', () => {
  terrainState.data = { geo: GEO };
  bus.entries.push({ seq: 1, t: 0, type: 'status_report', from: NODE, to: 'fusion', msg: status });
  bus.seq = 1;
  URL.createObjectURL = vi.fn(() => 'blob:test'); URL.revokeObjectURL = vi.fn();
  const click = vi.spyOn(HTMLAnchorElement.prototype, 'click').mockImplementation(() => {});
  const toast = mount();
  const report = document.getElementById('log-report-v2');
  expect(report.disabled).toBe(true);
  fireEvent.click(document.getElementById('log-export-v2'));
  expect(toast).toHaveBeenCalledWith('Exported 1 retained v2 message (0 excluded).');
  expect(click).toHaveBeenCalledTimes(1);
  expect(report.disabled).toBe(false);
  fireEvent.click(report);
  expect(click).toHaveBeenCalledTimes(2);
});

it('blocks v2 export on generated terrain', () => {
  terrainState.data = { geo: null };
  const toast = mount();
  fireEvent.click(document.getElementById('log-export-v2'));
  expect(toast).toHaveBeenCalledWith(expect.stringContaining('real map pack'));
  expect(document.getElementById('log-report-v2').disabled).toBe(true);
});

it.each([1, 2])('shows the warning for %i affected registrations and records each field in the v2 report', async (affected) => {
  terrainState.data = { geo: GEO };
  const duration = { units: 'TIME_UNITS_SECONDS', value: 0 };
  const registration = { timestamp: status.timestamp, node_id: NODE, registration: {
    icd_version: 'BSI Flex 335 v2.0', name: 'Replay fixture', node_definition: [{ node_type: 'NODE_TYPE_RADAR' }],
    mode_definition: [{ settle_time: duration, task: { command: [{ completion_time: duration }] } }],
  } };
  for (let seq = 1; seq <= affected; seq++) {
    bus.entries.push({ seq, t: 0, type: 'registration', from: NODE, to: 'fusion', msg: registration });
  }
  bus.seq = affected;
  URL.createObjectURL = vi.fn(() => 'blob:test'); URL.revokeObjectURL = vi.fn();
  vi.spyOn(HTMLAnchorElement.prototype, 'click').mockImplementation(() => {});
  const toast = mount();
  fireEvent.click(document.getElementById('log-export-v2'));
  const label = affected === 1 ? '1 registration' : '2 registrations';
  expect(toast).toHaveBeenCalledWith(expect.stringContaining(`Dstl flags zero durations in ${label}. See the V2 report.`));
  fireEvent.click(document.getElementById('log-report-v2'));
  const reportBlob = URL.createObjectURL.mock.calls[1][0];
  const report = JSON.parse(await reportBlob.text());
  expect(report.exported).toBe(affected);
  expect(report.warnings).toEqual({ DSTL_ZERO_DURATION: affected });
  expect(report.warningDetails).toEqual(bus.entries.map(({ seq }) => ({ seq, nodeId: NODE, code: 'DSTL_ZERO_DURATION',
    detail: expect.stringContaining('Dstl v5.2.4'), paths: ['registration.mode_definition[0].settle_time.value',
      'registration.mode_definition[0].task.command[0].completion_time.value'] })));
});
