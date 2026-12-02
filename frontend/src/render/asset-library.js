import catalogue from './asset-catalogue.json';
import { instantiateAsset } from './asset-instance.js';
import { loadRuntimeAsset } from './asset-loader.js';

export const RUNTIME_ASSETS = catalogue;
export const assetSpec = id => Object.hasOwn(catalogue, id) ? catalogue[id] : null;

// One owner per game scene. Requesting a template does not create an instance;
// scene adapters keep their cheap representation until instantiate succeeds.
export function createAssetLibrary({ load = loadRuntimeAsset, maxResident = 12, maxInstances = 64, concurrency = 2,
  maxResidentBytes = 64 * 1024 * 1024, registry = RUNTIME_ASSETS, envMap = null } = {}) {
  if (![maxResident, maxInstances, concurrency, maxResidentBytes].every(value => Number.isSafeInteger(value) && value > 0)) throw new Error('Invalid runtime asset limits.');
  const entries = new Map(), handles = new Set(), queue = [];
  let running = 0, sequence = 0, disposed = false, budgetEpoch = 0;
  const known = id => Object.hasOwn(registry, id);
  const residents = () => [...entries.values()].filter(entry => entry.status === 'ready');
  const residentBytes = () => residents().reduce((sum, entry) => sum + entry.template.residentBytes, 0);

  function evictOne() {
    const candidate = residents().filter(entry => entry.refs === 0).sort((a, b) => a.used - b.used)[0];
    if (!candidate) return false;
    entries.delete(candidate.id); candidate.template.dispose(); budgetEpoch++;
    return true;
  }

  function pump() {
    if (disposed) return;
    while (queue.length && running < concurrency) {
      if (residents().length + running >= maxResident && !evictOne()) return;
      const entry = queue.shift();
      running++; entry.status = 'loading';
      Promise.resolve().then(() => load(entry.id, registry[entry.id], { signal: entry.controller.signal })).then(template => {
        if (disposed) { template.dispose(); throw new Error('Runtime asset library disposed.'); }
        while (residentBytes() + template.residentBytes > maxResidentBytes && evictOne()) { /* release idle templates first */ }
        if (residentBytes() + template.residentBytes > maxResidentBytes) {
          template.dispose(); entry.status = 'deferred'; entry.epoch = budgetEpoch; entry.resolve(null); return;
        }
        template.setEnvironment?.(envMap);
        entry.template = template; entry.status = 'ready'; entry.used = ++sequence; entry.resolve(true);
      }).catch(error => {
        entry.status = 'failed'; entry.error = error.message; entry.reject(error);
      }).finally(() => { running--; pump(); });
    }
  }

  function request(id) {
    if (disposed) return Promise.reject(new Error('Runtime asset library disposed.'));
    if (!known(id)) return Promise.reject(new Error('Unknown runtime asset.'));
    let entry = entries.get(id);
    if (entry?.status === 'deferred' && entry.epoch !== budgetEpoch) { entries.delete(id); entry = null; }
    if (entry) { entry.used = ++sequence; return entry.promise; }
    // Camera motion may briefly ask for many different types. Keep that queue
    // bounded as well as the resident models; callers can try again next frame.
    if (queue.length >= maxResident) return Promise.resolve(null);
    entry = { id, status: 'queued', refs: 0, used: ++sequence, controller: new AbortController() };
    entry.promise = new Promise((resolve, reject) => { entry.resolve = resolve; entry.reject = reject; });
    entries.set(id, entry); queue.push(entry); pump(); return entry.promise;
  }

  function instantiate(id, options = {}) {
    const entry = entries.get(id);
    if (disposed || entry?.status !== 'ready' || handles.size >= maxInstances) return null;
    entry.refs++; entry.used = ++sequence;
    const handle = instantiateAsset(entry.template, () => {
      entry.refs--; handles.delete(handle); entry.used = ++sequence; budgetEpoch++; pump();
    }, options);
    handles.add(handle); return handle;
  }

  return {
    request, instantiate,
    retry(id) {
      const entry = entries.get(id);
      if (entry && ['failed', 'deferred'].includes(entry.status)) entries.delete(id);
      return request(id);
    },
    stats() {
      return { disposed, resident: residents().length, residentBytes: residentBytes(), instances: handles.size, loading: running,
        queued: queue.length, failed: [...entries.values()].filter(entry => entry.status === 'failed').map(entry => ({ id: entry.id, error: entry.error })),
        maxResident, maxInstances, maxResidentBytes,
        ids: residents().map(entry => entry.id) };
    },
    dispose() {
      if (disposed) return;
      disposed = true;
      for (const handle of [...handles]) handle.release();
      for (const entry of queue.splice(0)) { entry.status = 'failed'; entry.reject(new Error('Runtime asset library disposed.')); }
      for (const entry of entries.values()) { entry.controller.abort(); entry.template?.dispose(); }
      entries.clear();
    },
  };
}
