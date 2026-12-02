// The message log and inspector: what a middleware (or a packet capture) would see.

import { useEffect, useLayoutEffect, useRef, useState } from 'react';
import { bus } from '../../sim/sapient.js';
import { terrainState } from '../../sim/terrain.js';
import { hasRealMapGeodesy, projectSapientV2 } from '../../sapient-v2/project.js';
import { view } from '../../render/view.js';
import { annotate } from '../sapient-help.js';
import { startSapientV2Stream } from '../sapient-v2-stream.js';
import { download, useGame, useTick } from '../hooks.js';

const TYPES = [
  ['registration', 'Reg'], ['registration_ack', 'RegAck'], ['status_report', 'Status'], ['detection_report', 'Detect'],
  ['task', 'Task'], ['task_ack', 'TaskAck'], ['alert', 'Alert'], ['alert_ack', 'AlertAck'], ['error', 'Error'],
];
const MAX_ROWS = 150;
// Heartbeats and raw detections are nine rows in ten, and buried the decisions (tasks, answers and alerts). They start hidden.
const QUIET = ['status_report', 'detection_report'];
const count = (n) => n.toLocaleString('en-US');

export function summary(e) {
  const c = e.msg[e.type];
  switch (e.type) {
    case 'registration': return `${c.name} (${c.node_definition[0].node_type.replace('NODE_TYPE_', '')})`;
    case 'registration_ack': return c.acceptance ? 'accepted' : 'rejected';
    case 'status_report': return `${c.mode} · ${c.system.replace('SYSTEM_', '')}${c.info === 'INFO_NEW' ? ' · new' : ''}`;
    case 'detection_report': {
      const rb = c.range_bearing;
      const where = rb ? `az ${rb.azimuth.toFixed(1)}°${rb.range != null ? ` r ${Math.round(rb.range)} m` : ''}` : 'location';
      return `obj ${(c.object_id || '').slice(-5)} · ${where} · conf ${c.detection_confidence}`;
    }
    case 'task': return `${c.task_name}: ${c.control.replace('CONTROL_', '')}`;
    case 'task_ack': return `${c.task_status.replace('TASK_STATUS_', '')}${c.reason ? ': ' + c.reason.join('; ') : ''}`;
    case 'alert': return `${c.alert_type.replace('ALERT_TYPE_', '')}: ${c.description}`;
    case 'alert_ack': return c.alert_ack_status.replace('ALERT_ACK_STATUS_', '');
    case 'error': return c.error_message.join('; ');
    default: return '';
  }
}

function detailText(entry, explain) {
  if (!entry) return 'Select a message to see its JSON.';
  const n = entry.net;
  const netLine = n && !n.local ? `// network: ${n.dropped ? 'LOST (' + n.reason + ')' : 'delivered after ' + Math.round(n.delay * 1000) + ' ms'}\n` : '';
  return netLine + (explain ? annotate(entry.msg).join('\n') : JSON.stringify(entry.msg, null, 2));
}

export function MessagesTab({ active }) {
  useTick(active);
  const { sim, commands, toast } = useGame();
  const { net } = sim;
  const [off, setOff] = useState(() => new Set(QUIET));
  const [nodeFilter, setNodeFilter] = useState('all');
  const [frozen, setFrozen] = useState(null); // the log as it was when Freeze was pressed, so the filters still work on it
  const [selected, setSelected] = useState(null);
  const [explain, setExplain] = useState(false);
  const [streamStatus, setStreamStatus] = useState('');
  const [v2Report, setV2Report] = useState(null);
  const stream = useRef(null);
  const list = useRef(null);

  useEffect(() => {
    const stop = () => { stream.current?.stop('run-reset'); stream.current = null; };
    sim.on('reset', stop);
    return () => { sim.off('reset', stop); stream.current?.stop(); stream.current = null; };
  }, [sim]);

  // while rewinding, the live log shows only what had been sent up to the moment being reviewed
  const matches = (e) => !off.has(e.type) && (frozen || view.replayT == null || e.t <= view.replayT) && (nodeFilter === 'all' || e.from === nodeFilter || e.to === nodeFilter);
  const source = frozen || bus.entries, shown = [];
  for (let i = source.length - 1; i >= 0 && shown.length < MAX_ROWS; i--) if (matches(source[i])) shown.push(source[i]);
  shown.reverse();

  const lastSeq = shown.length ? shown[shown.length - 1].seq : 0;
  const stick = useRef(true);
  useLayoutEffect(() => { // stay at the bottom unless the player has scrolled up
    const el = list.current;
    if (stick.current) el.scrollTop = el.scrollHeight;
  }, [lastSeq]);

  const toggleType = (t) => setOff((prev) => { const next = new Set(prev); if (next.has(t)) next.delete(t); else next.add(t); return next; });
  const exportV2 = () => {
    const lines = [], exclusions = {}, warnings = {};
    const warningDetails = [];
    const geo = terrainState.data?.geo;
    if (!hasRealMapGeodesy(geo)) { toast('SAPIENT v2 export needs a real map pack with a verified coordinate fit'); return; }
    for (const entry of bus.entries) {
      try {
        const result = projectSapientV2(entry.msg, { geo });
        lines.push(JSON.stringify(result.message));
        for (const warning of result.warnings) {
          warnings[warning.code] = (warnings[warning.code] || 0) + 1;
          if (warning.paths?.length) warningDetails.push({ seq: entry.seq, nodeId: result.message.node_id, ...warning });
        }
      } catch (error) {
        const code = error.code || 'PROJECTION_ERROR';
        exclusions[code] = (exclusions[code] || 0) + 1;
      }
    }
    if (!lines.length) { toast('No retained messages can be exported as SAPIENT v2'); return; }
    download('sapient-v2-projection.ndjson', lines.join('\n') + '\n', 'application/x-ndjson');
    setV2Report({
      standard: 'BSI Flex 335 v2.0', scope: 'Retained game messages, projected to protobuf JSON',
      retained: bus.entries.length, totalEmitted: bus.seq, exported: lines.length,
      exclusions, warnings, warningDetails, generatedAt: new Date().toISOString(),
    });
    const messageLabel = lines.length === 1 ? 'message' : 'messages';
    const summary = `Exported ${count(lines.length)} retained v2 ${messageLabel} (${count(bus.entries.length - lines.length)} excluded).`;
    const affected = warnings.DSTL_ZERO_DURATION;
    const registrationLabel = affected === 1 ? 'registration' : 'registrations';
    toast(affected ? `${summary} Dstl flags zero durations in ${count(affected)} ${registrationLabel}. See the V2 report.` : summary);
  };
  const toggleStream = () => {
    if (stream.current) { stream.current.stop(); stream.current = null; return; }
    const geo = terrainState.data?.geo;
    if (!hasRealMapGeodesy(geo)) { toast('SAPIENT v2 stream needs a real map pack with a verified coordinate fit'); return; }
    try {
      setStreamStatus('Opening the local bridge');
      stream.current = startSapientV2Stream({
        geo, entries: bus.entries.slice(), activeIds: new Set(net.nodes.keys()), fusionId: net.fusion.nodeId,
        listeners: bus.listeners, onEvent: (event) => {
          if (event.kind === 'open') setStreamStatus('Connecting to the local bridge');
          if (event.kind === 'ready') setStreamStatus('Bridge ready: sending simulated observations');
          if (event.kind === 'error') setStreamStatus(`Bridge error: ${event.code || 'unknown'}`);
          if (event.kind === 'bootstrap-incomplete') setStreamStatus(`${event.missing} nodes lack retained registration and will not be streamed`);
          if (event.kind === 'peer') setStreamStatus(`Peer sent ${event.type || 'a message'}; no external task is applied to the game`);
          if (event.kind === 'closed') { setStreamStatus(`Stream closed (${event.reason})`); stream.current = null; }
        },
      });
    } catch (error) { setStreamStatus(error.message); }
  };
  return (
    <>
      <div className="msg-tools">
        <div id="chips">
          {TYPES.map(([t, label]) => <button key={t} className={`chip t-${t}${off.has(t) ? ' off' : ''}`} data-type={t} aria-pressed={!off.has(t)} title={off.has(t) ? 'Hidden. Click to show these' : 'Shown. Click to hide these'} onClick={() => toggleType(t)}>{label} <b>{bus.counts[t] || 0}</b></button>)}
        </div>
        <div className="row">
          <select id="node-filter" value={nodeFilter} onChange={(e) => setNodeFilter(e.target.value)}>
            <option value="all">All nodes</option>
            {[...net.nodes.values(), net.gui].map((n) => <option key={n.nodeId} value={n.nodeId}>{n.name}</option>)}
          </select>
          <button id="log-freeze" className={frozen ? 'active' : ''} title="Stop new messages joining the list, to read it. The filters still work." onClick={() => setFrozen((f) => (f ? null : bus.entries.slice()))}>{frozen ? 'Resume' : 'Freeze'}</button>
          <button id="log-clear" onClick={() => { commands.clearMessages(); setSelected(null); setFrozen((f) => f && []); }}>Clear</button>
          <button id="log-export" title={`Download the messages still kept (the newest ${count(bus.max)} at most) as newline-delimited JSON`} onClick={() => download('sapient-log.ndjson', bus.entries.map((e) => JSON.stringify(e.msg)).join('\n'), 'application/x-ndjson')}>Export</button>
          <button id="log-export-v2" title="Download a BSI Flex 335 v2.0 protobuf JSON projection of retained messages. The separate V2 report button gives conversion details. Requires a real map pack; this is not a live interface." onClick={exportV2}>Export v2</button>
          <button id="log-report-v2" disabled={!v2Report} title="Download the conversion report for the most recent v2 export" onClick={() => download('sapient-v2-projection-report.json', JSON.stringify(v2Report, null, 2) + '\n', 'application/json')}>V2 report</button>
          <button id="log-stream-v2" title="Opt-in outbound stream of simulated v2 observations to the operator-configured bridge. No external tasks affect the game." onClick={toggleStream}>{stream.current ? 'Stop v2 stream' : 'Start v2 stream'}</button>
          <button id="log-fault" title="Send a malformed report to see the middleware's Error reply" onClick={() => commands.injectFault()}>Inject fault</button>
          <label className="muted" title="Show a plain-English note beside each field"><input type="checkbox" id="log-explain" checked={explain} onChange={(e) => setExplain(e.target.checked)} /> Explain</label>
        </div>
        {bus.entries.length < bus.seq && <div id="log-kept" className="muted">Keeping {count(bus.entries.length)} of {count(bus.seq)} messages. Older ones can no longer be listed, rewound to or exported.</div>}
        {streamStatus && <div id="log-stream-status" className="muted" role="status">{streamStatus}</div>}
      </div>
      <div id="msg-list" ref={list} onScroll={(e) => { const el = e.currentTarget; stick.current = el.scrollTop + el.clientHeight >= el.scrollHeight - 30; }}>
        {shown.map((e) => (
          <div key={e.seq} className={`row t-${e.type}${selected && selected.seq === e.seq ? ' sel' : ''}`} onClick={() => setSelected(e)}>
            <span className="tm">{e.t.toFixed(1)}s</span>
            <span className="ft">{net.nameOf(e.from)} → {net.nameOf(e.to)}</span>
            <span className="ty">{e.type}</span>
            <span className="sm">{e.net && e.net.dropped && <><b className="dropmark" title={e.net.reason}>✗ {e.net.reason}</b> </>}{summary(e)}</span>
          </div>
        ))}
      </div>
      <pre id="msg-detail" className={selected ? '' : 'empty'}>{detailText(selected, explain)}</pre>
    </>
  );
}
