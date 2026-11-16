// The game's own way of loading a pack hands the simulation its outlines. It copies a pack field by field, and once left them behind:
// every test that built a world straight from a decoded pack passed, while the game itself still played on boxes.

import { describe, expect, it } from 'vitest';
import { createGame } from '../src/game.js';
import { terrainState } from '../src/sim/terrain.js';
import { worldId } from '../src/sim/world-pack.js';
import { CENTRE, COURTYARD, encodeOutlines, encodePack } from './support/fixture-pack.js';
import { createFakeApi, createFakeStorage } from './support/fake-api.js';

describe('a pack with outlines, loaded as the game loads it', () => {
  it('gives the world its buildings as they stand', async () => {
    const game = createGame({ seed: '1', terrainSeed: '1', api: createFakeApi(), storage: createFakeStorage() });
    const entry = await game.packs.importFile(new Blob([await encodePack({ outlines: encodeOutlines([COURTYARD, null]) })]));
    await game.loadPack(entry, true);
    expect(game.commands.deploy('1', worldId(entry.hash, CENTRE.east, CENTRE.north))).toBeNull();
    const data = terrainState.data;
    expect(data.outlines).toBeTruthy();
    expect(data.buildings[0].o).toBe(0);
    expect(data.onBuilding(-1000, 1000)).toBe(false); // the courtyard
    expect(data.roofAt(-985, 1000)).toBe(9);
    game.commands.reset('clear');
    game.commands.deploy('1', '1');
  });
});
