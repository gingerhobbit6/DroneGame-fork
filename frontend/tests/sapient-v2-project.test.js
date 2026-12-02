import { describe, expect, it } from 'vitest';
import { hasRealMapGeodesy, projectSapientV2, SapientProjectionError } from '../src/sapient-v2/project.js';

const UUID = 'e6a0486b-5a95-4059-a3f7-e750f0686a6e';
const REPORT = '01KCEQ93ZE0QRD5Z7E5Q4A0J6K';
const GEO = { e0: 500000, n0: 200000, packEast: 500000, packNorth: 200000, H0: 10,
  geoidSeparation: 45, lonFit: [0, 1, 0, 0, 0, 0], latFit: [51, 0, 1, 0, 0, 0] };
const REAL = { geo: GEO };
const loc = { x: -0.12, y: 51.5, z: 82, coordinate_system: 'LOCATION_COORDINATE_SYSTEM_LAT_LNG_DEG_M', datum: 'LOCATION_DATUM_WGS84_E' };
const detection = (body = {}) => ({ timestamp: '2026-01-01T00:00:00.000Z', node_id: UUID, detection_report: {
  report_id: REPORT, object_id: REPORT, range_bearing: { azimuth: 45, coordinate_system: 'RANGE_BEARING_COORDINATE_SYSTEM_DEGREES_M' }, ...body,
} });
const withLocation = (location) => {
  const message = detection({ location });
  delete message.detection_report.range_bearing;
  return message;
};
const projected = (message) => projectSapientV2(message, REAL);
const errorCode = (call) => {
  try { call(); } catch (error) {
    expect(error).toBeInstanceOf(SapientProjectionError);
    return error.code;
  }
  throw new Error('Expected projection to reject the message');
};

describe('optional SAPIENT v2 output projection', () => {
  it('does not mutate or replace the game classification used by replay digests', () => {
    const internal = detection({ classification: [{ type: 'Air Vehicle', confidence: .95, sub_class: [{ type: 'UAV', confidence: .9, level: 1,
      sub_class: [{ type: 'Multirotor', confidence: .8, level: 2, sub_class: [{ type: 'Mavic', level: 3 }] }] }] }] });
    const before = JSON.stringify(internal);
    const { message, warnings } = projected(internal);
    expect(message.detection_report.classification).toEqual([{ type: 'sapient_core:Air vehicle', confidence: .95,
      sub_class: [{ type: 'sapient_core:UAV rotary wing', level: 1, confidence: .8 }] }]);
    expect(warnings).toContainEqual({ code: 'CLASSIFICATION_DETAIL_OMITTED', detail: 'UAV model is outside the core taxonomy' });
    expect(JSON.stringify(internal)).toBe(before);
    expect(message).not.toBe(internal);
  });

  it('omits ambiguous Unknown and explains that loss', () => {
    const { message, warnings } = projected(detection({ classification: [{ type: 'Unknown', confidence: .4 }] }));
    expect(message.detection_report).not.toHaveProperty('classification');
    expect(warnings[0].code).toBe('CLASSIFICATION_OMITTED');
  });

  it('maps supported bird and fixed-wing classes', () => {
    const bird = projected(detection({ classification: [{ type: 'Animal', sub_class: [{ type: 'Bird', level: 1 }] }] }));
    expect(bird.message.detection_report.classification).toEqual([{ type: 'sapient_core:Animal', sub_class: [{ type: 'sapient_core:Bird', level: 1 }] }]);
    const fixed = projected(detection({ classification: [{ type: 'Air Vehicle', sub_class: [{ type: 'UAV', level: 1,
      sub_class: [{ type: 'Fixed wing', level: 2 }] }] }] }));
    expect(fixed.message.detection_report.classification[0].sub_class[0].type).toBe('sapient_core:UAV fixed wing');
  });

  it('reports discarded subclass detail without inventing a taxonomy entry', () => {
    const { message, warnings } = projected(detection({ classification: [
      { type: 'Air Vehicle', sub_class: [{ type: 'Crewed aircraft' }] },
      { type: 'Animal', sub_class: [{ type: 'Mammal' }] },
      { type: 'Unlisted class' },
    ] }));
    expect(message.detection_report.classification).toEqual([
      { type: 'sapient_core:Air vehicle' }, { type: 'sapient_core:Animal' },
    ]);
    expect(warnings.map((item) => item.code)).toEqual([
      'CLASSIFICATION_DETAIL_OMITTED', 'CLASSIFICATION_DETAIL_OMITTED', 'CLASSIFICATION_OMITTED',
    ]);
  });

  it('maps game-only motion to core Active and declares its metadata', () => {
    const { message, warnings } = projected(detection({ behaviour: [{ type: 'Departing', confidence: .7 }, { type: 'Loitering', confidence: .5 }] }));
    expect(message.detection_report.behaviour).toEqual([{ type: 'Active', confidence: .7 }, { type: 'Loitering', confidence: .5 }]);
    expect(message.detection_report.object_info).toEqual([{ type: 'simulation_motion', value: 'Departing' }]);
    expect(warnings[0].code).toBe('BEHAVIOUR_MAPPED');
  });

  it('declares only reportable classes by node type and leaves input untouched', () => {
    const internal = { timestamp: '2026-01-01T00:00:00.000Z', node_id: UUID, registration: {
      icd_version: 'BSI Flex 335 v2.0',
      node_definition: [{ node_type: 'NODE_TYPE_FUSION_NODE' }],
      mode_definition: [{ detection_definition: [{ detection_class_definition: [{ class_definition: [{ type: 'Air Vehicle' }] }] }] }],
    } };
    const { message } = projected(internal);
    const definition = message.registration.mode_definition[0].detection_definition[0];
    expect(definition.detection_class_definition[0].class_definition[0].type).toBe('sapient_core:Air vehicle');
    expect(definition.detection_class_definition[0].class_definition[1].type).toBe('sapient_core:Animal');
    expect(definition.behaviour_definition).toEqual([{ type: 'Active' }, { type: 'Loitering' }]);
    expect(definition.detection_report[0].type).toBe('simulation_motion');
    expect(internal.registration.mode_definition[0].detection_definition[0]).not.toHaveProperty('behaviour_definition');
    const acoustic = structuredClone(internal);
    acoustic.registration.node_definition[0].node_type = 'NODE_TYPE_ACOUSTIC';
    const acousticClasses = projected(acoustic).message.registration.mode_definition[0].detection_definition[0].detection_class_definition[0].class_definition;
    expect(acousticClasses).toEqual([{ type: 'sapient_core:Air vehicle' }]);
  });

  it('requires a real pack fit and valid WGS84 location', () => {
    expect(hasRealMapGeodesy(GEO)).toBe(true);
    expect(hasRealMapGeodesy({ ...GEO, H0: NaN })).toBe(false);
    expect(errorCode(() => projectSapientV2(withLocation(loc), {}))).toBe('REAL_GEODESY_REQUIRED');
    expect(errorCode(() => projected(withLocation({ ...loc, y: 200 })))).toBe('INVALID_LOCATION');
    expect(errorCode(() => projected(withLocation({ ...loc, datum: 'LOCATION_DATUM_UNSPECIFIED' })))).toBe('INVALID_LOCATION');
    const task = { timestamp: '2026-01-01T00:00:00Z', node_id: UUID, task: {
      task_id: REPORT, control: 'CONTROL_START', command: { look_at: { location_list: { locations: [{ ...loc, x: 181 }] } } },
    } };
    expect(errorCode(() => projected(task))).toBe('INVALID_LOCATION');
  });

  it('rejects malformed detections, unsupported motion and simulated JSON Error packets', () => {
    expect(errorCode(() => projected(detection({ behaviour: [{ type: 'Teleporting' }] })))).toBe('UNMAPPED_BEHAVIOUR');
    expect(errorCode(() => projected(detection({ classification: null })))).toBe('INVALID_CLASSIFICATION');
    expect(projected(detection({ behaviour: [] })).message.detection_report).not.toHaveProperty('behaviour');
    expect(errorCode(() => projected(detection({ report_id: '' })))).toBe('INVALID_MESSAGE');
    expect(errorCode(() => projected(detection({ location: loc })))).toBe('INVALID_MESSAGE');
    expect(errorCode(() => projected({ timestamp: '2026-01-01T00:00:00Z', node_id: UUID, error: { packet: 'e30=' } })))
      .toBe('UNSUPPORTED_ERROR_PACKET');
    const malformedRegistration = { node_id: UUID, timestamp: '2026-01-01T00:00:00Z', registration: {
      icd_version: 'BSI Flex 335 v2.0', node_definition: [{ node_type: 'NODE_TYPE_CAMERA' }], mode_definition: [null],
    } };
    expect(errorCode(() => projected(malformedRegistration))).toBe('INVALID_MESSAGE');
    const cyclic = detection();
    cyclic.detection_report.self = cyclic.detection_report;
    expect(errorCode(() => projected(cyclic))).toBe('INVALID_MESSAGE');
  });

  it.each([
    undefined, 0, '2026-01-01', '2026-01-01T00:00:00',
    '2026-02-29T00:00:00Z', '2026-12-31T24:00:00Z', '2026-12-31T23:59:60Z',
    '0000-12-31T23:59:59Z', '0001-01-01T00:00:00+00:01', '9999-12-31T23:59:59-00:01',
    '2026-01-01T00:00:00+00:60', '2026-01-01T00:00:00.0000000001Z', '2026-01-01T00:00:00Z\n',
  ])('excludes an invalid protobuf timestamp %j', (timestamp) => {
    expect(errorCode(() => projected({ ...detection(), timestamp }))).toBe('INVALID_MESSAGE');
  });

  it.each([
    ['0001-01-01T00:00:00Z', '0001-01-01T00:00:00Z'],
    ['9999-12-31T23:59:59.999999999Z', '9999-12-31T23:59:59.999999999Z'],
    ['2024-02-29T01:00:00.123456789+02:30', '2024-02-28T22:30:00.123456789Z'],
    ['2026-01-01T00:00:00.1234-05:00', '2026-01-01T05:00:00.123400Z'],
  ])('exports %s as UTC without losing precision', (timestamp, utc) => {
    const original = { ...detection(), timestamp };
    expect(projected(original).message.timestamp).toBe(utc);
    expect(original.timestamp).toBe(timestamp);
  });

  it('checks identifiers, permitted envelope fields and the optional information string', () => {
    const valid = { ...detection(), node_id: UUID.toUpperCase(), destination_id: UUID, additional_information: 'fixture' };
    expect(projected(valid).message).toEqual(valid);
    for (const fields of [{ node_id: undefined }, { destination_id: 'bad' }, { node_id: [UUID] },
      { node_id: UUID.replace('-4059-', '-1059-') }, { destination_id: UUID.replace('-a3f7-', '-13f7-') },
      { node_id: UUID + '\n' },
      { extra: 'unknown' }, { additional_information: 0 }]) {
      expect(errorCode(() => projected({ ...valid, ...fields }))).toBe('INVALID_MESSAGE');
    }
  });

  it('uses the registration version checked by the Dstl harness', () => {
    const base = { node_id: UUID, timestamp: '2026-01-01T00:00:00Z' };
    const registration = { node_definition: [{ node_type: 'NODE_TYPE_RADAR' }], mode_definition: [{}] };
    for (const icd_version of [undefined, 'BSI_Flex_335_v2.0', 'BSI Flex 335 v1.0']) {
      expect(errorCode(() => projected({ ...base, registration: { ...registration, icd_version } }))).toBe('INVALID_MESSAGE');
    }
    expect(projected({ ...base, registration: { ...registration, icd_version: 'BSI Flex 335 v2.0' } })
      .message.registration.icd_version).toBe('BSI Flex 335 v2.0');
  });

  it('reports all explicit zero mode and command durations once per registration', () => {
    const duration = (value) => ({ units: 'TIME_UNITS_SECONDS', value });
    const withModes = (mode_definition) => ({ timestamp: '2026-01-01T00:00:00Z', node_id: UUID,
      registration: { icd_version: 'BSI Flex 335 v2.0', node_definition: [{ node_type: 'NODE_TYPE_RADAR' }], mode_definition } });
    const input = withModes([
      { settle_time: duration(0), task: { command: [{ completion_time: duration(2) }, { completion_time: duration(0) }] } },
      { settle_time: duration(3), task: { command: [{ completion_time: duration('-0.00e1') }] } },
    ]);
    const before = structuredClone(input);
    const { message, warnings } = projected(input);
    expect(warnings).toEqual([{ code: 'DSTL_ZERO_DURATION', detail: expect.stringContaining('Dstl v5.2.4'),
      paths: ['registration.mode_definition[0].settle_time.value',
        'registration.mode_definition[0].task.command[1].completion_time.value',
        'registration.mode_definition[1].task.command[0].completion_time.value'] }]);
    expect(message).toEqual(before);
    expect(input).toEqual(before);
    expect(projected(withModes([{ settle_time: duration(0.001), task: { command: [{ completion_time: duration(1) }] } }]))
      .warnings).toEqual([]);
    expect(projected(withModes([{}])).warnings).toEqual([]);
  });

  it('requires UUID v4 identifiers for every declared dependent node', () => {
    const registration = { icd_version: 'BSI Flex 335 v2.0',
      node_definition: [{ node_type: 'NODE_TYPE_RADAR' }], mode_definition: [{}] };
    const make = (dependent_nodes) => ({ timestamp: '2026-01-01T00:00:00Z', node_id: UUID,
      registration: { ...registration, dependent_nodes } });
    const valid = [UUID.replace(/^e/, 'b')];
    expect(projected(make(valid)).message.registration.dependent_nodes).toEqual(valid);
    for (const nodes of [UUID, [null], [valid[0], UUID.replace('-4059-', '-1059-')]]) {
      expect(errorCode(() => projected(make(nodes)))).toBe('INVALID_MESSAGE');
    }
  });

  it('requires the registration acknowledgement to name its destination for either outcome', () => {
    for (const acceptance of [true, false]) {
      const registration_ack = acceptance ? { acceptance } : { acceptance, ack_response_reason: ['Unsupported mode'] };
      const ack = { timestamp: '2026-01-01T00:00:00Z', node_id: UUID, registration_ack };
      expect(errorCode(() => projected(ack))).toBe('INVALID_MESSAGE');
      expect(errorCode(() => projected({ ...ack, destination_id: null }))).toBe('INVALID_MESSAGE');
      const valid = { ...ack, destination_id: UUID.replace(/^e/, 'c') };
      expect(projected(valid).message).toEqual(valid);
    }
  });

  it.each([
    ['status_report', { system: 'SYSTEM_OK', mode: 'Detect' }],
    ['status_report', { report_id: REPORT, active_task_id: 'bad' }],
    ['task', { task_id: '8' + '0'.repeat(25) }],
    ['task', { task_id: REPORT, region: [{}] }],
    ['task_ack', { task_id: '0'.repeat(25) + 'I' }],
    ['task_ack', { task_id: REPORT + '\n' }],
    ['alert', { alert_id: REPORT, region_id: 'bad' }],
    ['alert_ack', { alert_id: '' }],
    ['detection_report', { ...detection().detection_report, report_id: [REPORT] }],
    ['detection_report', { ...detection().detection_report, task_id: 'bad' }],
    ['detection_report', { ...detection().detection_report, prediction_location: 5 }],
    ['detection_report', { ...detection().detection_report, derived_detection: [{ object_id: REPORT }] }],
    ['alert', { alert_id: REPORT, associated_detection: [{ node_id: UUID, object_id: 'bad' }] }],
    ['alert', { alert_id: REPORT, associated_detection: [null] }],
    ['alert', { alert_id: REPORT, associated_detection: {} }],
  ])('checks required and optional identifiers on %s', (type, body) => {
    expect(errorCode(() => projected({ timestamp: '2026-01-01T00:00:00Z', node_id: UUID, [type]: body })))
      .toBe('INVALID_MESSAGE');
  });

  it('preserves lowercase ULIDs and rejects non-ASCII substitutions', () => {
    const lower = REPORT.toLowerCase();
    expect(projected(detection({ report_id: lower })).message.detection_report.report_id).toBe(lower);
    expect(errorCode(() => projected(detection({ report_id: lower.replace('k', '\u212a') })))).toBe('INVALID_MESSAGE');
  });

  it('checks timestamps on nested references, predictions and task metadata', () => {
    const when = '2026-01-01T01:00:00.000001+01:00';
    const ref = { node_id: UUID, object_id: REPORT, timestamp: when };
    const result = projected(detection({ derived_detection: [ref], associated_detection: [ref],
      prediction_location: { location: loc, predicted_timestamp: when } }));
    expect(result.message.detection_report.derived_detection[0].timestamp).toBe('2026-01-01T00:00:00.000001Z');
    expect(result.message.detection_report.prediction_location.predicted_timestamp).toBe('2026-01-01T00:00:00.000001Z');
    expect(ref.timestamp).toBe(when);
    const base = { timestamp: when, node_id: UUID, destination_id: null };
    const task = { task_id: REPORT, control: 'CONTROL_START', task_start_time: when, task_end_time: null,
      region: [{ type: 'REGION_TYPE_AREA_OF_INTEREST', region_id: REPORT, region_name: 'Test area',
        region_area: { location_list: { locations: [loc] } } }] };
    const output = projected({ ...base, task }).message;
    expect(output.task.task_start_time).toBe('2026-01-01T00:00:00.000001Z');
    expect(output.task).not.toHaveProperty('task_end_time');
    expect(output).not.toHaveProperty('destination_id');
    expect(errorCode(() => projected({ ...base, task: { ...task, task_end_time: '2026' } }))).toBe('INVALID_MESSAGE');
  });
});
