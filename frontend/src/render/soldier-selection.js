// Keep only the nearest detail slots. A bounded max-heap avoids sorting a 25,000-person crowd.
export const SOLDIER_DETAIL_LIMIT = 128;
export const SOLDIER_DETAIL_METRES = 120;

export function selectSoldierSlots(placed, count, camera, range, limit = SOLDIER_DETAIL_LIMIT) {
  if (!camera || ![camera.x, camera.y, camera.z, range].every(Number.isFinite) || range <= 0 || limit <= 0) return [];
  const heap = [], maximum = range * range;
  const worse = (a, b) => a.distance > b.distance || (a.distance === b.distance && a.slot > b.slot);
  const swap = (a, b) => { [heap[a], heap[b]] = [heap[b], heap[a]]; };
  for (let slot = 0; slot < count; slot++) {
    const at = slot * 6;
    const distance = (placed[at] - camera.x) ** 2 + (placed[at + 1] - camera.y) ** 2 + (placed[at + 2] - camera.z) ** 2;
    if (!Number.isFinite(distance) || distance > maximum) continue;
    const entry = { slot, distance };
    if (heap.length < limit) {
      heap.push(entry);
      for (let i = heap.length - 1; i > 0;) {
        const parent = (i - 1) >> 1;
        if (!worse(heap[i], heap[parent])) break;
        swap(i, parent); i = parent;
      }
    } else if (worse(heap[0], entry)) {
      heap[0] = entry;
      for (let i = 0;;) {
        let next = i;
        for (const child of [2 * i + 1, 2 * i + 2]) if (child < heap.length && worse(heap[child], heap[next])) next = child;
        if (next === i) break;
        swap(i, next); i = next;
      }
    }
  }
  return heap.map(entry => entry.slot).sort((a, b) => a - b);
}
