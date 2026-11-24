// Opt-in simulation replay over the same-origin bridge. No message returns to the game.
import { hasRealMapGeodesy, projectSapientV2, SapientProjectionError } from '../sapient-v2/project.js';

const MAX_PENDING = 256;
const MAX_BUFFERED_BYTES = 1024 * 1024;
const OUTBOUND = new Set(['registration', 'status_report', 'detection_report']);

export function bootstrapEntries(entries, activeIds) {
  const latest = new Map();
  for (const entry of entries) {
    if (!activeIds.has(entry.from)) continue;
    const record = entry.type === 'registration' ? {} : latest.get(entry.from) || {};
    if (entry.type === 'registration') record.registration = entry;
    if (entry.type === 'status_report' && entry.msg.status_report.system !== 'SYSTEM_GOODBYE') record.status = entry;
    latest.set(entry.from, record);
  }
  return [...latest.values()].flatMap(({ registration, status }) => registration && status ? [registration, status] : []);
}

export function startSapientV2Stream({ geo, entries, activeIds, fusionId, listeners, onEvent, socketFactory = (url) => new WebSocket(url), location = globalThis.location }) {
  if (!hasRealMapGeodesy(geo)) throw new SapientProjectionError('REAL_GEODESY_REQUIRED', 'A real map pack is required');
  const protocol = location.protocol === 'https:' ? 'wss:' : 'ws:';
  const socket = socketFactory(`${protocol}//${location.host}/api/v1/sapient-v2/stream`);
  const pending = [];
  let stopped = false, opened = false, sent = 0, excluded = 0;
  let lastSeq = entries.at(-1)?.seq || 0;
  const report = (event) => { try { onEvent(event); } catch { /* UI notices cannot interrupt a game send */ } };

  function stop(reason = 'stopped') {
    if (stopped) return;
    stopped = true;
    listeners.delete(observe);
    pending.length = 0;
    try { socket.close(); } catch { /* transport is already gone */ }
    report({ kind: 'closed', reason, sent, excluded });
  }

  function flush() {
    if (!opened || stopped) return;
    while (pending.length) {
      if (socket.bufferedAmount > MAX_BUFFERED_BYTES) { stop('backpressure'); return; }
      try { socket.send(pending.shift()); sent++; }
      catch { stop('send-failed'); return; }
    }
  }

  function receive(entry) {
    // The game calls listeners inside its send path; projection or transport errors must never escape into it.
    try {
      if (!OUTBOUND.has(entry.type) || entry.from === entry.to || entry.from === fusionId) return;
      if (entry.type !== 'registration' && !activeIds.has(entry.from)) return;
      const { message, warnings } = projectSapientV2(entry.msg, { geo });
      if (entry.type === 'registration') activeIds.add(entry.from);
      if (pending.length >= MAX_PENDING) { stop('queue-full'); return; }
      pending.push(JSON.stringify({ message, source: 'real-map-pack' }));
      if (warnings.length) queueMicrotask(() => report({ kind: 'warning', count: warnings.length }));
      queueMicrotask(flush);
    } catch (error) {
      excluded++;
      const code = error.code || 'PROJECTION_ERROR';
      queueMicrotask(() => report({ kind: 'excluded', code }));
    }
  }

  function observe(entry) {
    if (entry.seq <= lastSeq) { stop('run-reset'); return; }
    lastSeq = entry.seq;
    receive(entry);
  }

  const currentNodes = activeIds.size;
  const bootstrap = bootstrapEntries(entries, activeIds);
  activeIds.clear();
  for (const entry of bootstrap) receive(entry);
  if (bootstrap.length / 2 < currentNodes) report({ kind: 'bootstrap-incomplete', missing: currentNodes - bootstrap.length / 2 });
  listeners.add(observe);
  socket.onopen = () => { opened = true; report({ kind: 'open' }); flush(); };
  socket.onmessage = ({ data }) => {
    try { const event = JSON.parse(data); report(event && typeof event === 'object' ? event : { kind: 'error', code: 'BAD_BRIDGE_RESPONSE' }); }
    catch { report({ kind: 'error', code: 'BAD_BRIDGE_RESPONSE' }); }
  };
  socket.onerror = () => report({ kind: 'error', code: 'BRIDGE_CONNECTION' });
  socket.onclose = () => stop('connection-closed');
  return { stop, get counts() { return { sent, excluded, pending: pending.length }; } };
}
