// lite's frame gate for the game view (lite.js has the rules): a frame at about 30 a second, and only if something has changed (the
// simulation moved, the camera moved, the player is at the mouse or keys, an effect is moving), or the idle beat has come round. A
// frame it stops does no update and no draw, and its time is carried to the next, so effects and glides keep true time. After each
// drawn frame the watchdog checks the frame rate. With lite off every frame goes through and nothing is watched.

import { createWatchdog, frameDue, needsDraw, sameNumbers } from './lite.js';

// busy(): something is moving that the next frame must show. pose(out): writes the camera's position, target, zoom and aspect into
// eight numbers. time(): the simulation's clock. onLevel(level): the watchdog says to step down to this level.
export function createFrameGate(lite, { busy, pose, time, onLevel }) {
  let on = true, owed = 0, lastMs = 0, inputMs = 0, lastTime = NaN, moved = true, idleSkip = false;
  let now$ = new Float64Array(8), last$ = new Float64Array(8);
  const dog = createWatchdog();
  const wake = () => { moved = true; }; // something outside the checks changed the picture: draw the next frame
  if (lite) {
    const touched = () => { inputMs = performance.now(); };
    for (const type of ['pointermove', 'pointerdown', 'pointerup', 'wheel', 'keydown', 'keyup']) addEventListener(type, touched, { capture: true, passive: true });
    document.addEventListener('visibilitychange', () => { dog.rest(); wake(); });
  }
  function open() {
    const now = performance.now();
    if (!frameDue(now, lastMs)) return false; // the cap: this frame is early
    if (!needsDraw({ nowMs: now, lastMs, inputMs, still: !moved && time() === lastTime, busy: busy() })) { idleSkip = true; return false; }
    return true;
  }
  return {
    wake,
    get on() { return on; },
    get fps() { return dog.fps; },
    // At the start of a frame: the seconds it stands for (any skipped frames' too), or null to skip it.
    begin(real) {
      if (!lite) return real;
      on = open();
      if (!on) { owed += real; return null; }
      const due = Math.min(real + owed, 0.1);
      owed = 0;
      return due;
    },
    // After a drawn frame: has the camera moved, and is the frame rate holding up?
    drawn() {
      if (!lite) return;
      const now = performance.now();
      pose(now$);
      moved = !sameNumbers(now$, last$);
      [now$, last$] = [last$, now$];
      lastTime = time();
      if (idleSkip) dog.rest(); // the gap before this frame was a still scene, not slowness
      else { const next = dog.frame((now - lastMs) / 1000); if (next !== null) onLevel(next); }
      idleSkip = false;
      lastMs = now;
    },
  };
}
