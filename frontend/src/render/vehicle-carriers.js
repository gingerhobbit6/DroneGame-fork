// Inexpensive distant/loading fallbacks for the seven additional carriers.
// Dimensions are approximate; the compact Blender assets provide nearby detail.
// Geometry is in SYSTEM_UNIT_M units (2.2 metres), with the front along +Z.

const { PI } = Math;
const wheel = (k, r, w, x, y, z) => k.cyl('dark', r, w, x, y, z, { rz: PI / 2, seg: 12 });

// Boxer: 7.93 m long, 2.99 m wide and 2.37 m tall, on four axles, a drive module with a sloped nose and a mission module behind it.
export function boxer(k) {
  for (const z of [1.25, 0.55, -0.35, -1.05]) for (const x of [-0.6, 0.6]) wheel(k, 0.27, 0.16, x, 0.27, z);
  k.box('drab', 1.2, 0.4, 3.4, 0, 0.52, 0); // lower hull, between the wheels
  k.box('drab', 1.36, 0.4, 2.7, 0, 0.9, -0.4); // drive module and mission module
  k.box('drab', 1.36, 0.36, 0.85, 0, 0.8, 1.3, { rx: 0.45 }); // sloped nose
  k.box('dark', 0.5, 0.08, 0.3, 0.3, 1.0, 1.0, { rx: 0.45 }); // driver's vision blocks, to one side
  k.box('drab', 1.3, 0.06, 1.7, 0, 1.11, -0.85); // mission module roof
  return { roof: 1.14, z: -0.85 };
}

// MAN SV 6-tonne (HX60 4x4): 7.6 m long, 2.55 m wide, a tall cab over the front axle and a flatbed with dropsides behind it.
export function mansv(k) {
  for (const z of [1.15, -0.9]) for (const x of [-0.5, 0.5]) wheel(k, 0.28, 0.16, x, 0.28, z);
  k.box('dark', 0.5, 0.18, 3.3, 0, 0.5, 0); // chassis rails
  k.box('drab', 1.16, 0.72, 0.85, 0, 0.98, 1.3); // cab
  k.box('dark', 1.08, 0.26, 0.03, 0, 1.12, 1.73); // windscreen
  k.box('drab', 1.16, 0.08, 2.35, 0, 0.72, -0.5); // flatbed
  for (const x of [-0.565, 0.565]) k.box('drab', 0.03, 0.22, 2.35, x, 0.87, -0.5); // dropsides
  k.box('drab', 1.16, 0.22, 0.03, 0, 0.87, -1.66); // tailboard
  return { roof: 0.76, z: -0.5 };
}

// Land Rover Wolf (Defender 110): 4.55 m long, 1.79 m wide and 2.03 m tall, a flat-fronted cab and an open load bed.
export function landrover(k) {
  for (const z of [0.63, -0.63]) for (const x of [-0.36, 0.36]) wheel(k, 0.18, 0.11, x, 0.18, z);
  k.box('drab', 0.81, 0.26, 2.07, 0, 0.38, 0); // chassis and lower body
  k.box('drab', 0.74, 0.16, 0.5, 0, 0.59, 0.76); // bonnet
  k.box('drab', 0.81, 0.4, 0.62, 0, 0.71, 0.2); // cab
  k.box('dark', 0.72, 0.2, 0.03, 0, 0.76, 0.52); // upright windscreen
  for (const x of [-0.39, 0.39]) k.box('drab', 0.03, 0.14, 0.9, x, 0.58, -0.56); // bed sides
  k.box('drab', 0.81, 0.14, 0.03, 0, 0.58, -1.02); // tailgate
  return { roof: 0.51, z: -0.56 };
}

// Supacat Jackal 2: 5.39 m long, 2.0 m wide and about 2 m tall, open-topped on tall wheels, with a roll cage and a rear deck.
export function jackal(k) {
  for (const z of [0.8, -0.75]) for (const x of [-0.37, 0.37]) wheel(k, 0.22, 0.14, x, 0.22, z);
  k.box('drab', 0.85, 0.28, 2.45, 0, 0.48, 0); // hull tub
  k.box('drab', 0.8, 0.14, 0.6, 0, 0.66, 0.85, { rx: 0.2 }); // bonnet
  for (const x of [-0.41, 0.41]) k.box('drab', 0.03, 0.16, 1.5, x, 0.7, -0.3); // side panels
  for (const z of [0.45, -0.2]) for (const x of [-0.39, 0.39]) k.box('dark', 0.04, 0.3, 0.04, x, 0.77, z); // roll cage posts
  for (const z of [0.45, -0.2]) k.box('dark', 0.82, 0.04, 0.04, 0, 0.92, z); // roll cage bars
  return { roof: 0.62, z: -0.75 };
}

// Foxhound: 5.32 m long, 2.1 m wide and 2.35 m tall, a crew pod on a V-shaped hull, with a short bonnet.
export function foxhound(k) {
  for (const z of [0.83, -0.83]) for (const x of [-0.39, 0.39]) wheel(k, 0.22, 0.14, x, 0.22, z);
  k.box('drab', 0.6, 0.26, 2.3, 0, 0.42, 0); // the V hull, narrow between the wheels
  k.box('drab', 0.95, 0.52, 1.55, 0, 0.8, -0.35); // crew pod
  k.box('drab', 0.9, 0.24, 0.7, 0, 0.64, 0.82); // bonnet
  k.box('dark', 0.85, 0.22, 0.04, 0, 0.88, 0.44, { rx: -0.25 }); // windscreen
  return { roof: 1.06, z: -0.4 };
}

// Ford Transit, long and high-roofed: 5.98 m long, 2.06 m wide and 2.77 m tall, a plain panel van. Its paint is the config's.
export function van(k) {
  for (const z of [0.9, -0.75]) for (const x of [-0.4, 0.4]) wheel(k, 0.16, 0.11, x, 0.16, z);
  k.box('drab', 0.94, 1.02, 2.2, 0, 0.75, -0.26); // load body, its high roof running over the cab
  k.box('drab', 0.94, 0.5, 0.52, 0, 0.49, 1.1); // bonnet
  k.box('dark', 0.86, 0.42, 0.04, 0, 0.98, 0.9, { rx: -0.35 }); // windscreen
  for (const x of [-0.475, 0.475]) k.box('dark', 0.02, 0.26, 0.4, x, 0.9, 0.55); // cab windows: the load body has none
  return { roof: 1.26, z: -0.4 };
}

// An 18-tonne DAF LF box lorry: about 9.1 m long, 2.55 m wide and 3.5 m tall, a box body behind a cab over the front axle.
export function lorry(k) {
  for (const z of [1.55, -1.0]) for (const x of [-0.5, 0.5]) wheel(k, 0.23, 0.14, x, 0.23, z);
  k.box('dark', 0.5, 0.16, 4.0, 0, 0.42, 0); // chassis rails
  k.box('drab', 1.1, 0.85, 0.78, 0, 0.9, 1.68); // cab
  k.box('dark', 1.02, 0.3, 0.03, 0, 1.08, 2.08); // windscreen
  k.box('drab', 1.16, 1.09, 3.25, 0, 1.045, -0.44); // box body
  return { roof: 1.59, z: -0.5 };
}
