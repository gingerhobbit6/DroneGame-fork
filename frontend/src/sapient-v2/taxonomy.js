// BSI Flex 335 v2.0 Table 96 names. Game labels remain unchanged in sim/.
const core = (name) => ({ type: `sapient_core:${name}` });
const child = (name) => ({ ...core(name), level: 1 });
const confidence = (item) => Number.isFinite(item?.confidence) && item.confidence >= 0 && item.confidence <= 1
  ? { confidence: item.confidence } : {};
const firstChild = (item) => Array.isArray(item?.sub_class) ? item.sub_class[0] : undefined;
const note = (code, detail) => ({ code, detail });

const airClasses = (includeUav) => ({ ...core('Air vehicle'), ...(includeUav ? {
  sub_class: [child('UAV rotary wing'), child('UAV fixed wing')],
} : {}) });
const birdClass = () => ({ ...core('Animal'), sub_class: [child('Bird')] });

/** Registration must advertise only classes this node's reports can carry. */
export function registeredClassesFor(nodeType) {
  const aerialOnly = nodeType === 'NODE_TYPE_ACOUSTIC';
  const canSeeBirds = ['NODE_TYPE_CAMERA', 'NODE_TYPE_RADAR', 'NODE_TYPE_FUSION_NODE'].includes(nodeType);
  const classes = [airClasses(!aerialOnly)];
  if (canSeeBirds) classes.push(birdClass());
  return [{ class_definition: classes }];
}

export function projectClassification(classes) {
  if (!Array.isArray(classes)) throw new TypeError('Classification must be a list');
  const result = [], warnings = [];
  for (const item of classes) {
    if (item?.type === 'Unknown') {
      warnings.push(note('CLASSIFICATION_OMITTED', 'Unknown is deprecated and cannot be inferred as Other'));
      continue;
    }
    if (item?.type === 'Animal') {
      const out = { ...core('Animal'), ...confidence(item) };
      const sub = firstChild(item);
      if (sub?.type === 'Bird') {
        out.sub_class = [{ ...child('Bird'), ...confidence(sub) }];
        if (firstChild(sub)) warnings.push(note('CLASSIFICATION_DETAIL_OMITTED', 'Bird model is outside the core taxonomy'));
      } else if (sub) warnings.push(note('CLASSIFICATION_DETAIL_OMITTED', `Unsupported Animal subclass: ${sub.type}`));
      result.push(out);
    } else if (item?.type === 'Air Vehicle') {
      const out = { ...core('Air vehicle'), ...confidence(item) };
      const sub = firstChild(item), airframe = firstChild(sub);
      if (sub?.type === 'UAV' && ['Multirotor', 'Fixed wing'].includes(airframe?.type)) {
        out.sub_class = [{ ...child(airframe.type === 'Multirotor' ? 'UAV rotary wing' : 'UAV fixed wing'), ...confidence(airframe) }];
        if (firstChild(airframe)) warnings.push(note('CLASSIFICATION_DETAIL_OMITTED', 'UAV model is outside the core taxonomy'));
      } else if (sub) warnings.push(note('CLASSIFICATION_DETAIL_OMITTED', `Ambiguous or unsupported Air vehicle subclass: ${sub.type}`));
      result.push(out);
    } else {
      warnings.push(note('CLASSIFICATION_OMITTED', `Unsupported top-level class: ${item?.type}`));
    }
  }
  return { classes: result, warnings };
}

const BEHAVIOUR = new Set(['Walking', 'Running', 'Crawling', 'Climbing', 'Digging', 'Throwing', 'Loitering', 'Active', 'Passive', 'Other']);

export function projectBehaviours(behaviours) {
  if (!Array.isArray(behaviours)) throw new TypeError('Behaviour must be a list');
  const result = [], motion = [], warnings = [];
  for (const item of behaviours) {
    if (!item || typeof item.type !== 'string') throw new TypeError('Behaviour must have a type');
    if (BEHAVIOUR.has(item.type)) result.push({ type: item.type, ...confidence(item) });
    else if (item.type === 'Approaching' || item.type === 'Departing') {
      result.push({ type: 'Active', ...confidence(item) });
      motion.push({ type: 'simulation_motion', value: item.type });
      warnings.push(note('BEHAVIOUR_MAPPED', `${item.type} represented as Active with simulation_motion metadata`));
    } else throw new TypeError(`Unmapped behaviour: ${item.type}`);
  }
  return { behaviours: result, motion, warnings };
}
