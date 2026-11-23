// Inexpensive distant silhouettes while the shared Blender model is not in use.
import { kit } from './drone-models.js';

function helicopter(k, def) {
  const length = def.size, tandem = def.id === 'chinook';
  const body = length * (tandem ? .52 : .65), radius = body * .085;
  k.lathe('body', [[-body * .48, radius * .4], [-body * .32, radius],
    [body * .32, radius], [body * .5, radius * .3]], { squash: 1.15 });
  k.box('dark', radius * 1.3, radius * 1.2, radius * .1, 0, radius * .12, body * .47);
  if (tandem) {
    for (const z of [-body * .4, body * .36]) k.prop(length * .6, 0, radius * 1.65, z, 'y', 3);
  } else {
    k.strut('body', [0, radius * .2, -body * .3], [0, radius * .8, -length * .43], radius * .5);
    k.fin('body', [[-length * .44, 0], [-length * .39, radius * 2.8], [-length * .34, 0]], radius * .15);
    k.prop(length * .8, 0, radius * 1.7, body * .03, 'y', def.id === 'merlin' ? 5 : 4);
  }
  for (const x of [-radius, radius]) for (const z of [-body * .3, body * .2]) k.ball('dark', radius * .22, x, -radius, z);
}

function aeroplane(k, def) {
  const length = def.size, span = length * (def.id === 'typhoon' ? .686 : .92), r = length * .043;
  k.lathe('body', [[-length * .5, r * .12], [-length * .35, r * .7],
    [length * .28, r], [length * .45, r * .65], [length * .5, 0]]);
  const sweep = def.id === 'a400m' ? .05 : .2;
  k.wing('body', [[0, length * .18], [span / 2, -length * sweep], [span / 2, -length * (sweep + .06)],
    [0, -length * .2], [-span / 2, -length * (sweep + .06)], [-span / 2, -length * sweep]], length * .008);
  k.fin('body', [[-length * .47, 0], [-length * .4, length * .2], [-length * .28, 0]], length * .008);
  k.wing('body', [[0, -length * .32], [span * .2, -length * .46], [-span * .2, -length * .46]], length * .006,
    def.id === 'a400m' ? length * .16 : r);
  if (def.id === 'boeing747') {
    k.box('body', r * 1.3, r * .6, length * .23, 0, r * .85, length * .25);
  }
  if (def.id === 'a400m' || def.id === 'boeing747') {
    for (const x of [-.32, -.17, .17, .32]) {
      k.cyl('dark', r * .5, length * .1, span * x, -r, length * .02, { rx: Math.PI / 2 });
      if (def.id === 'a400m') k.prop(length * .12, span * x, -r, length * .08, 'z', 4);
    }
  }
  if (def.id === 'typhoon') k.wing('body', [[0, length * .3], [span * .2, length * .21], [-span * .2, length * .21]], length * .006);
}

export function buildTrafficModel(def, mats) {
  const k = kit();
  if (def.model === 'bird') {
    const s = def.size;
    k.ball('body', s * .08, 0, 0, 0);
    k.wing('body', [[0, s * .07], [s * .5, -s * .05], [s * .2, -s * .12], [0, -s * .04],
      [-s * .2, -s * .12], [-s * .5, -s * .05]], s * .012);
  } else if (def.model === 'heli') helicopter(k, def);
  else aeroplane(k, def);
  return k.finish(mats);
}
