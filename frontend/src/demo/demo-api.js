// The demo's stand-in for the backend: a guest who is always signed in, nothing saved, and the map packs read from files beside the
// page (maps/index.json lists them). Same shape as api/client.js, so the game cannot tell the difference.

import { ApiError } from '../api/client.js';

export const GUEST = { id: 1, username: 'guest', display_name: 'Guest' };
const NOT_HERE = 'Saving is turned off in the demo.';

// a table that holds nothing and refuses to keep anything, so a run that ends is simply not recorded
const emptyTable = () => ({
  list: async () => [],
  get: async () => { throw new ApiError('That no longer exists.', false, 404); },
  create: async () => { throw new ApiError(NOT_HERE, false); },
  replace: async () => { throw new ApiError(NOT_HERE, false); },
  remove: async () => { throw new ApiError(NOT_HERE, false); },
  page: async () => ({ items: [], total: 0 }),
});

// base: the folder the packs and the manifest are in, with a trailing slash
export function createDemoApi(base = './maps/') {
  let manifest = null;
  const load = () => (manifest ??= fetch(`${base}index.json`).then((r) => {
    if (!r.ok) throw new ApiError('The demo maps are missing from this folder.', true);
    return r.json();
  }).catch((e) => { manifest = null; throw e instanceof ApiError ? e : new ApiError('The demo maps could not be read.', true); }));
  const refuse = async () => { throw new ApiError(NOT_HERE, false); };
  return {
    base,
    // the full list the start screen shows: each entry also carries `laydown` and `seed`, which the pack store ignores
    maps: async () => (await load()).maps,
    laydowns: emptyTable(), figureSets: emptyTable(), runs: emptyTable(), units: emptyTable(),
    packs: { list: async () => (await load()).maps.map(({ hash, name, east, north, half, tier, lidarHalf, file }) => ({ hash, name, east, north, half, tier, lidarHalf, file })), downloads: async () => null, buildStatus: refuse, build: refuse },
    lab: { list: async () => ({ laydowns: [], report: false }), get: async () => { throw new ApiError('That no longer exists.', false, 404); } },
    auth: {
      health: async () => ({ ok: true }),
      me: async () => GUEST,
      register: refuse, signIn: refuse, signOut: async () => null, reset: refuse, updateProfile: refuse, changePassword: refuse, newRecoveryCode: refuse, deleteAccount: refuse,
    },
  };
}

// Packs this browser has already downloaded, kept in IndexedDB with the server's tag for them. A pack is tens of megabytes: browsers
// will not keep one in their own cache, and Cache Storage needs https, which a Tailscale address over http is not (demo:remote).
const KEPT_DB = 'bombadil-demo-maps', KEPT = 'packs';
export function keptPacks(idb = globalThis.indexedDB) {
  if (!idb) return null;
  const use = (mode, fn) => new Promise((resolve, reject) => {
    const open = idb.open(KEPT_DB, 1);
    open.onupgradeneeded = () => open.result.createObjectStore(KEPT);
    open.onerror = () => reject(open.error);
    open.onsuccess = () => {
      const db = open.result, tx = db.transaction(KEPT, mode), request = fn(tx.objectStore(KEPT));
      tx.oncomplete = () => { db.close(); resolve(request.result); };
      tx.onerror = tx.onabort = () => { db.close(); reject(tx.error); };
    };
  });
  return { get: (file) => use('readonly', (s) => s.get(file)), put: (file, kept) => use('readwrite', (s) => s.put(kept, file)) };
}

// where a listed pack's bytes come from: the copy this browser kept, if the server says it is still the same (a 304 with no body),
// otherwise the server's, which is then kept. Without a tag from the server (a plain file host), or with storage blocked, it
// simply downloads.
export const demoFetchFile = (base = './maps/', kept = keptPacks()) => async (file) => {
  const url = `${base}${encodeURIComponent(file)}`;
  const have = kept && await kept.get(file).catch(() => null);
  const reply = await (have?.etag && have.blob ? fetch(url, { headers: { 'If-None-Match': have.etag } }) : fetch(url));
  // what the pack store reads of a reply (api/pack-store.js fileOf): no body stream, so it takes the blob whole, with no copy
  const asReply = (blob) => ({ ok: true, status: 200, headers: new Headers({ 'Content-Length': String(blob.size) }), blob: async () => blob });
  if (reply.status === 304 && have?.blob) return asReply(have.blob);
  const etag = reply.ok && kept ? reply.headers?.get?.('ETag') : null;
  if (!etag) return reply;
  const blob = await reply.blob();
  await kept.put(file, { etag, blob }).catch(() => {}); // a full or blocked store just means downloading it again next time
  return asReply(blob);
};
