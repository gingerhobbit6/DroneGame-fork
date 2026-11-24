// Metadata on the game's snake_case projection, from the pinned Dstl v2 schemas.
// BSI Flex 335 v2.0, 6.2.4 assigns UUID v4 to node identifiers.
const NODE_UUID = /^[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$/i;
const ULID = /^[0-7][0-9A-HJKMNP-TV-Z]{25}$/i;
const TIMESTAMP = /^(\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2})(?:\.(\d{1,9}))?(Z|[+-](?:[01]\d|2[0-3]):[0-5]\d)$/;
const ENVELOPE_FIELDS = new Set(['timestamp', 'node_id', 'destination_id', 'additional_information']);
const REQUIRED_ULIDS = {
  status_report: ['report_id'], detection_report: ['report_id', 'object_id'],
  task: ['task_id'], task_ack: ['task_id'], alert: ['alert_id'], alert_ack: ['alert_id'],
};
const OPTIONAL_ULIDS = { status_report: 'active_task_id', detection_report: 'task_id', alert: 'region_id' };

function checkId(value, field, pattern) {
  if (typeof value !== 'string' || !pattern.test(value)) {
    throw new Error(`${field} must be a ${pattern === NODE_UUID ? 'UUID v4' : 'ULID'}`);
  }
}

// A ProtoJSON null on an optional field means absent. Work only on the export copy.
function present(message, field) {
  if (message[field] != null) return true;
  delete message[field];
  return false;
}

function normaliseTimestamp(value, field) {
  const invalid = () => new Error(`${field} must be a valid protobuf timestamp`);
  const match = typeof value === 'string' && TIMESTAMP.exec(value);
  if (!match) throw invalid();
  const [, clock, fraction = '', zone] = match;
  const local = new Date(clock + 'Z');
  // Date alone rolls invalid days and 24:00 forward. Round trip the local time first.
  if (!Number.isFinite(local.getTime()) || !local.getUTCFullYear() || local.toISOString().slice(0, 19) !== clock) {
    throw invalid();
  }
  const utc = zone === 'Z' ? local : new Date(clock + zone);
  if (utc.getUTCFullYear() < 1 || utc.getUTCFullYear() > 9999) throw invalid();
  // JS Date holds milliseconds. Keep the fractional text separately to preserve nanoseconds.
  const suffix = fraction ? '.' + fraction.padEnd(Math.ceil(fraction.length / 3) * 3, '0') : '';
  return utc.toISOString().slice(0, 19) + suffix + 'Z';
}

function optionalTimestamp(message, field) {
  if (present(message, field)) message[field] = normaliseTimestamp(message[field], field);
}

function isMessage(value) {
  return value !== null && typeof value === 'object' && Object.getPrototypeOf(value) === Object.prototype;
}

function repeated(message, field) {
  if (!present(message, field)) return [];
  const rows = message[field];
  if (!Array.isArray(rows)) throw new Error(`${field} must be an array`);
  return rows;
}

function repeatedMessages(message, field) {
  const rows = repeated(message, field);
  if (!rows.every(isMessage)) throw new Error(`${field} must contain messages`);
  return rows;
}

function checkReferences(message, field) {
  for (const ref of repeatedMessages(message, field)) {
    checkId(ref.node_id, field + '.node_id', NODE_UUID);
    checkId(ref.object_id, field + '.object_id', ULID);
    optionalTimestamp(ref, 'timestamp');
  }
}

/** Validate metadata and write UTC timestamps on an already-cloned export envelope. */
export function projectMetadata(message, type) {
  for (const key of Object.keys(message)) {
    if (key !== type && !ENVELOPE_FIELDS.has(key)) throw new Error(`Unknown SAPIENT envelope field ${key}`);
  }
  message.timestamp = normaliseTimestamp(message.timestamp, 'timestamp');
  checkId(message.node_id, 'node_id', NODE_UUID);
  if (type === 'registration_ack' || present(message, 'destination_id')) {
    checkId(message.destination_id, 'destination_id', NODE_UUID);
  }
  if (present(message, 'additional_information') && typeof message.additional_information !== 'string') {
    throw new Error('additional_information must be a string');
  }

  const body = message[type];
  for (const field of REQUIRED_ULIDS[type] || []) checkId(body[field], type + '.' + field, ULID);
  const optionalId = OPTIONAL_ULIDS[type];
  if (optionalId && present(body, optionalId)) checkId(body[optionalId], type + '.' + optionalId, ULID);

  if (type === 'registration') {
    for (const id of repeated(body, 'dependent_nodes')) checkId(id, 'registration.dependent_nodes', NODE_UUID);
  }
  if (type === 'task') {
    optionalTimestamp(body, 'task_start_time');
    optionalTimestamp(body, 'task_end_time');
    for (const region of repeatedMessages(body, 'region')) checkId(region.region_id, 'region.region_id', ULID);
  }
  if (type === 'alert' || type === 'detection_report') checkReferences(body, 'associated_detection');
  if (type === 'detection_report') {
    checkReferences(body, 'derived_detection');
    if (present(body, 'prediction_location')) {
      if (!isMessage(body.prediction_location)) throw new Error('prediction_location must be a message');
      optionalTimestamp(body.prediction_location, 'predicted_timestamp');
    }
  }
}
