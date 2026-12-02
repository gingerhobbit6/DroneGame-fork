import { projectMetadata } from './envelope.js';
import { projectBehaviours, projectClassification, registeredClassesFor } from './taxonomy.js';

const CONTENT = [
  'registration', 'registration_ack', 'status_report', 'detection_report',
  'task', 'task_ack', 'alert', 'alert_ack', 'error',
];
const finiteSix = (value) => Array.isArray(value) && value.length === 6 && value.every(Number.isFinite);

export class SapientProjectionError extends Error {
  constructor(code, message) { super(message); this.name = 'SapientProjectionError'; this.code = code; }
}

const fail = (code, message) => { throw new SapientProjectionError(code, message); };

/** A real cut world carries the validated pack fit and height offset. */
export function hasRealMapGeodesy(geo) {
  return Boolean(geo && ['e0', 'n0', 'packEast', 'packNorth', 'H0', 'geoidSeparation'].every((key) => Number.isFinite(geo[key]))
    && finiteSix(geo.lonFit) && finiteSix(geo.latFit));
}

function checkLocation(value) {
  if (!value || typeof value !== 'object') fail('INVALID_LOCATION', 'Location must be an object');
  if (value.coordinate_system !== 'LOCATION_COORDINATE_SYSTEM_LAT_LNG_DEG_M'
    || value.datum !== 'LOCATION_DATUM_WGS84_E' || !Number.isFinite(value.x)
    || !Number.isFinite(value.y) || !Number.isFinite(value.z)
    || value.x < -180 || value.x > 180 || value.y < -90 || value.y > 90) {
    fail('INVALID_LOCATION', 'A WGS84 location must have finite longitude, latitude and ellipsoid height');
  }
}

function checkLocations(value) {
  const seen = new WeakSet();
  const visit = (part) => {
    if (!part || typeof part !== 'object' || seen.has(part)) return;
    seen.add(part);
    if (['x', 'y', 'z'].some((key) => Object.hasOwn(part, key))) checkLocation(part);
    if (Object.hasOwn(part, 'location')) checkLocation(part.location);
    if (Object.hasOwn(part, 'node_location')) checkLocation(part.node_location);
    if (Array.isArray(part.locations)) part.locations.forEach(checkLocation);
    for (const child of Object.values(part)) visit(child);
  };
  visit(value);
}

// ProtoJSON accepts numeric strings for float fields as well as JSON numbers.
const explicitZero = (value) => value === 0 || (typeof value === 'string' && /^-?0(?:\.0+)?(?:[eE][+-]?\d+)?$/.test(value));

function projectRegistration(body, warnings) {
  // Dstl's registration validator uses spaces. The descriptor file option uses underscores.
  if (body.icd_version !== 'BSI Flex 335 v2.0') fail('INVALID_MESSAGE', 'Registration icd_version must be BSI Flex 335 v2.0');
  if (!Array.isArray(body.mode_definition)) fail('INVALID_MESSAGE', 'Registration needs mode definitions');
  const nodeType = body.node_definition?.[0]?.node_type;
  if (!nodeType) fail('INVALID_MESSAGE', 'Registration needs a node type');
  const zeroDurations = [];
  for (const [modeIndex, mode] of body.mode_definition.entries()) {
    const path = `registration.mode_definition[${modeIndex}]`;
    if (explicitZero(mode.settle_time?.value)) zeroDurations.push(path + '.settle_time.value');
    const commands = mode.task?.command ?? [];
    for (const [commandIndex, command] of commands.entries()) {
      if (explicitZero(command.completion_time?.value)) zeroDurations.push(`${path}.task.command[${commandIndex}].completion_time.value`);
    }
    for (const detection of mode.detection_definition || []) {
      detection.detection_class_definition = registeredClassesFor(nodeType);
      if (nodeType === 'NODE_TYPE_FUSION_NODE') {
        detection.behaviour_definition = [{ type: 'Active' }, { type: 'Loitering' }];
        detection.detection_report = [...(detection.detection_report || []), {
          category: 'DETECTION_REPORT_CATEGORY_OBJECT', type: 'simulation_motion', units: 'Approaching, Departing',
        }];
      }
    }
  }
  if (zeroDurations.length) {
    warnings.push({ code: 'DSTL_ZERO_DURATION', detail: 'The Dstl v5.2.4 message validator rejects explicit zero duration values.',
      paths: zeroDurations });
  }
}

function projectDetection(body, warnings) {
  if (Boolean(body.location) === Boolean(body.range_bearing)) {
    fail('INVALID_MESSAGE', 'Detection needs exactly one location form');
  }
  if (Object.hasOwn(body, 'classification')) {
    let projected;
    try { projected = projectClassification(body.classification); }
    catch (error) { fail('INVALID_CLASSIFICATION', error.message); }
    warnings.push(...projected.warnings);
    if (projected.classes.length) body.classification = projected.classes;
    else delete body.classification;
  }
  if (Object.hasOwn(body, 'behaviour')) {
    let mapped;
    try { mapped = projectBehaviours(body.behaviour); }
    catch (error) { fail('UNMAPPED_BEHAVIOUR', error.message); }
    warnings.push(...mapped.warnings);
    if (mapped.behaviours.length) body.behaviour = mapped.behaviours;
    else delete body.behaviour;
    if (mapped.motion.length) body.object_info = [...(body.object_info || []), ...mapped.motion];
  }
}

/** Copy a game envelope for external export. Returns an explicit mapping report.
 * The caller passes the active terrain's geo object, which must be from a real pack.
 * This function is pure: it does not alter the simulation or send messages.
 */
export function projectSapientV2(message, { geo } = {}) {
  if (!hasRealMapGeodesy(geo)) fail('REAL_GEODESY_REQUIRED', 'Generated ground cannot be exported as WGS84');
  if (!message || typeof message !== 'object' || Array.isArray(message)) fail('INVALID_MESSAGE', 'Expected a SAPIENT envelope');
  const types = CONTENT.filter((key) => Object.hasOwn(message, key));
  if (types.length !== 1) fail('INVALID_MESSAGE', 'Expected exactly one message content field');
  const type = types[0];
  if (type === 'error') fail('UNSUPPORTED_ERROR_PACKET', 'The game Error contains base64 JSON, not original protobuf packet bytes');
  let output;
  try { output = structuredClone(message); } catch { fail('INVALID_MESSAGE', 'Message cannot be copied'); }
  const body = output[type];
  if (!body || typeof body !== 'object' || Array.isArray(body)) fail('INVALID_MESSAGE', `${type} must be an object`);
  const warnings = [];
  try {
    projectMetadata(output, type);
    checkLocations(output);
    if (type === 'registration') projectRegistration(body, warnings);
    if (type === 'detection_report') projectDetection(body, warnings);
    JSON.stringify(output);
  } catch (error) {
    if (error instanceof SapientProjectionError) throw error;
    fail('INVALID_MESSAGE', error.message);
  }
  return { message: output, warnings };
}
