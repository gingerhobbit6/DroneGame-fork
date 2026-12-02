import { describe, expect, it } from 'vitest';
import { AIRCRAFT } from '../src/sim/config/crewed.js';
import { createClassification } from '../src/sim/network/classification.js';
import { createFusion, kindOf, replaces } from '../src/sim/network/fusion.js';
import { createTasking } from '../src/sim/network/tasking.js';
import { createAuthority } from '../src/sim/network/authority.js';
import { threatLibrary } from '../src/sim/network/threats.js';

const aircraft = () => ({ def: AIRCRAFT.dauphin, neutral: true });
const sensor = kind => ({ def: { kind, microDoppler: 'yes' } });

describe('what sensors and fusion know about traffic', () => {
  it('can mistake traffic for a UAV and correct it with a resolved camera image', () => {
    const classify = createClassification({ confusion: () => true }, () => 0);
    const d = aircraft(), radar = sensor('radar');
    const mistaken = classify(radar, d, 400, 1000);
    const resolved = classify(sensor('camera'), d, 100, 1000);
    expect(kindOf(mistaken)).toBe('UAV');
    expect(kindOf(resolved)).toBe('Crewed aircraft');
    expect(replaces(mistaken, resolved)).toBe(true);
    expect(replaces(resolved, mistaken)).toBe(false);
  });
  it('does not reveal the civilian identity through a distant or acoustic detection', () => {
    const classify = createClassification({ confusion: () => true }, () => 1), d = aircraft();
    for (const kind of ['radar', 'camera', 'acoustic']) {
      const cls = classify(sensor(kind), d, 900, 1000);
      expect(kindOf(cls)).toBe('UAV');
      expect(JSON.stringify(cls)).not.toContain('Dauphin');
    }
    const classifiedRadar = classify(sensor('radar'), d, 400, 1000);
    expect(kindOf(classifiedRadar)).toBe('Crewed aircraft');
    expect(JSON.stringify(classifiedRadar)).not.toContain('Dauphin');
    const identifiedCamera = classify(sensor('camera'), d, 100, 1000);
    expect(JSON.stringify(identifiedCamera)).toContain('Dauphin');
    expect(replaces(identifiedCamera, classifiedRadar)).toBe(false);
  });
  it('leaves the combat random stream untouched when traffic and confusion are Off', () => {
    let draws = 0;
    const classify = createClassification({ confusion: () => false }, () => { draws++; return 0; });
    expect(kindOf(classify(sensor('radar'), aircraft(), 400, 1000))).toBe('Crewed aircraft');
    expect(draws).toBe(0);
  });
  it('forms hold-fire classification from the report, not the truth actor', () => {
    const classify = createClassification({ confusion: () => true }, () => 0);
    const d = { ...aircraft(), pos: { x: 0, y: 5, z: 0 } };
    const tr = { id: 'track', cls: classify(sensor('radar'), d, 400, 1000), status: 'confirmed' };
    const core = { ctx: { drones: [d] }, mpu: () => 20, T: () => 5,
      tracker: { tracks: new Map([[tr.id, tr]]), estimate: () => ({ east: 0, north: 0, up: 100, err: 1, vel: [1, 0, 0] }) },
      fromSite: () => ({ east: 0, north: 0 }), siteDist: () => 0 };
    const fusion = createFusion(core, { raiseAlert() {} });
    fusion.refreshTracks();
    expect(tr.drone).toBe(d); expect(tr.neutral).toBe(false);
    tr.cls = classify(sensor('camera'), d, 100, 1000);
    tr.killWatch = { t: 0 };
    fusion.refreshTracks(); expect(tr.neutral).toBe(true); expect(tr.airframe).toBe('Aircraft');
    expect(tr.killWatch).toBeNull();
    expect(threatLibrary(['fpv'])(tr)).toMatchObject({ harm: 0, jammable: false });
  });
});

function taskWorld() {
  const effector = { nodeId: 'gun', name: 'Gun', pos: { x: 0, y: 0, z: 0 }, task: null,
    rejected: new Map(), denied: new Set(), def: { role: 'effector', kind: 'gun', range: 4000, missileSpeed: 1000, pk: 1, shotCost: 10 } };
  const tr = { id: 'track', short: 'T1', status: 'confirmed', speed: 20, airframe: 'Multirotor',
    est: { east: 2000, north: 0, up: 100 }, drone: { id: 'aircraft', dead: false } };
  const messages = [], acks = [];
  const core = { ctx: { expected: () => ['fpv'], roundsCover: () => false, acceptTask: () => ({ ok: true }) },
    mpu: () => 20, T: () => 17, nodes: new Map([[effector.nodeId, effector]]),
    tracker: { tracks: new Map([[tr.id, tr]]) }, fusion: { nodeId: 'fusion' },
    send(msg) { messages.push(msg); return { dropped: false, delay: 0 }; },
    deliver(result, fn) { fn(); }, distToTrack: () => 1000, siteDist: () => 2000 };
  const tasking = createTasking(core, { raiseAlert() {} }, { sendStatus() {} },
    () => ({ pending: [], needsApproval: () => false }), () => [tr]);
  return { core, effector, tr, messages, acks, tasking };
}

describe('holding fire after civilian identification', () => {
  it('cancels an existing engagement, refuses new tasks and avoids kill confirmation', () => {
    const { effector, tr, messages, tasking } = taskWorld();
    tasking.tasking(); expect(effector.task.trackId).toBe(tr.id);
    tr.neutral = true;
    tasking.tasking();
    expect(effector.task).toBeNull();
    expect(messages.some(m => m.task?.control === 'CONTROL_STOP')).toBe(true);
    expect(tasking.assign(effector, tr)).toBe(false);
    tasking.approve(effector, tr); expect(effector.task).toBeNull();
    tr.drone.dead = true; tasking.tasking(); expect(tr.killWatch).toBeUndefined();
  });
  it('stands down a jammer when its only confirmed/coasting track is neutral', () => {
    const { effector, tr, tasking, messages } = taskWorld();
    Object.assign(effector, { mode: 'Jam', jamBands: new Set(['2.4']) });
    Object.assign(effector.def, { kind: 'jammer', trigger: 'fusion' });
    tr.neutral = true; tr.status = 'coasting';
    tasking.tasking();
    expect(effector.mode).toBe('Standby');
    expect(messages.some(m => m.task?.command?.mode_change === 'Standby')).toBe(true);
  });
  it('cancels a pending operator request as soon as the track becomes non-hostile', () => {
    const { core, effector, tr, acks } = taskWorld();
    const authority = createAuthority(core, { raiseAlert: () => 'request', ackAlert: (...args) => acks.push(args) }, () => {});
    authority.requestApproval(effector, tr); expect(authority.pending).toHaveLength(1);
    tr.neutral = true; authority.expireRequests();
    expect(authority.pending).toHaveLength(0);
    expect(acks).toEqual([['request', 'ALERT_ACK_STATUS_CANCELLED']]);
  });
});
