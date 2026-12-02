// Framing hints describe the artwork envelope, not operating specifications.
const dot = (a, b) => a.reduce((sum, value, index) => sum + value * b[index], 0);
const normalise = (a) => a.map((value) => value / Math.hypot(...a));
const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];

function overview(name, direction, dimensions, centre, fitAspect = 1.25) {
  const towardCamera = normalise(direction);
  const right = normalise(cross([0, 1, 0], towardCamera));
  const up = cross(towardCamera, right), tangent = Math.tan(21 * Math.PI / 180);
  let distance = 0;
  // Fit all eight corners with breathing room, including depth perspective.
  for (const x of [-1, 1]) for (const y of [-1, 1]) for (const z of [-1, 1]) {
    const corner = [x, y, z].map((sign, axis) => sign * dimensions[axis] / 2);
    const projected = Math.max(Math.abs(dot(corner, right)) / fitAspect, Math.abs(dot(corner, up)));
    distance = Math.max(distance, dot(corner, towardCamera) + projected / (tangent * 0.8));
  }
  return { name, position: centre.map((value, axis) => value + towardCamera[axis] * distance), target: [...centre], fitAspect };
}

export function rotorMotions(names = ['rotor_fl', 'rotor_fr', 'rotor_rl', 'rotor_rr']) {
  return names.map((name, index) => ({ key: name, name, axis: 'y', speed: names.length === 4 ? [28, -28, -28, 28][index] : (index % 2 ? -28 : 28) }));
}

export const propellerMotion = (speed = -32) => ({ key: 'propeller', name: 'propeller', axis: 'z', speed });

export const wheelMotions = (positions) => positions.map((position) => ({
  key: `wheel_${position}`, name: `wheel_${position}`, axis: 'x', speed: 4,
}));

export function modelEntry({ id, title, subtitle, study, origin, group, dimensions, centre = [0, 0.7, 0], motions,
  detailTarget, detailPosition, detailName = 'CAMERA DETAIL', control = 'Spin rotors' }) {
  const extent = Math.max(...dimensions);
  return {
    id, title, subtitle, study: String(study).padStart(2, '0'), origin, group,
    url: `/assets/${id}/${id}.glb`, href: `/drones.html?asset=${id}`,
    dimensions, centre, scale: extent / 14.6, lightTarget: [...centre], groundToModel: true,
    minDistance: extent * 0.1, maxDistance: extent * 4, maxDimension: extent * 3,
    control, detail: 'Detail', detailLabel: `${detailName.charAt(0)}${detailName.slice(1).toLowerCase()} view`, motions,
    views: {
      quarter: overview('THREE-QUARTER VIEW', [0.8, 0.5, 1], dimensions, centre),
      side: overview('SIDE PROFILE', [1, 0.13, 0], dimensions, centre),
      front: overview('FRONT VIEW', [0, 0.12, 1], dimensions, centre),
      top: overview('TOP VIEW', [0, 1, -0.001], dimensions, centre),
      detail: { name: detailName, position: detailPosition, target: detailTarget },
    },
  };
}

export function groundModelEntry(options) {
  const { motions, patrolVehicle = false, representativeCarrier = false, representativeSystem = false, exportCategory = 'vehicle', equipment, articulation } = options;
  return {
    ...modelEntry({ ...options, group: 'Ground systems', control: motions.length ? 'Spin wheels' : '' }),
    patrolVehicle, mountedSystem: !patrolVehicle, representativeCarrier, representativeSystem, exportCategory,
    ...(equipment ? { equipment } : {}),
    ...(articulation ? { articulation } : {}),
  };
}
