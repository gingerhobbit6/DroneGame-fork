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

// where a listed pack's bytes come from
export const demoFetchFile = (base = './maps/') => (file) => fetch(`${base}${encodeURIComponent(file)}`);
