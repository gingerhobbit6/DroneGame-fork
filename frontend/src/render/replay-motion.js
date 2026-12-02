// Rotor and wheel phase follows recorded simulation state, including when the
// timeline is scrubbed backwards. A paused replay cannot accumulate animation.
export function replayMotion(handle, time, wheelTravelMetres = 0) {
  if (!handle) return;
  const phase = Number.isFinite(time) ? time : 0;
  const radius = Math.max(.15, (handle.spec.max[1] - handle.spec.min[1]) * .2);
  for (const motion of handle.motions) {
    const angle = motion.name.startsWith('wheel') ? wheelTravelMetres / radius : phase * motion.speed;
    motion.object.rotation[motion.axis] = (motion.restAngle ?? 0) + angle % (Math.PI * 2);
  }
}
