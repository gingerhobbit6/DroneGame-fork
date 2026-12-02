// For whoever is preparing the demo, not for the player: open the page with ?author, set a map up by hand (Show advanced has every
// system), then save it as that map's starter defence. The file goes in frontend/demo-maps, where the demo build picks it up.

import { useEffect, useState } from 'react';
import { GAME_VERSION } from '../sim/config/index.js';
import { worldId } from '../sim/world-pack.js';
import { download, useGame, useTick } from '../ui/hooks.js';

export const isAuthoring = (search = globalThis.location?.search ?? '') => new URLSearchParams(search).has('author');

// the manifest entry whose world this is, or undefined
export const mapOfWorld = (maps, world) => maps?.find((m) => worldId(m.hash, m.east, m.north) === world);

// the file the author saves: the same shape as a saved laydown, which opening a laydown and the demo's start both read
export const starterFile = (sim, map) => ({ name: `${map.name}: starter defence`, world: sim.state.terrainSeed, spec: sim.currentLaydown(), game_version: GAME_VERSION });

export function AuthorBar() {
  useTick();
  const game = useGame();
  const [maps, setMaps] = useState(null);
  const [note, setNote] = useState('');
  useEffect(() => { game.api.maps().then(setMaps, () => setMaps([])); }, [game]);
  const { sim } = game;
  if (!sim.state.started) return null;
  const map = mapOfWorld(maps, sim.state.terrainSeed), count = sim.currentLaydown().structures.length;
  const save = () => {
    download(`${map.file.replace(/\.sgmap$/, '')}.laydown.json`, JSON.stringify(starterFile(sim, map), null, 1), 'application/json');
    setNote(`Saved ${count} systems. Move the file into frontend/demo-maps, then run the demo build.`);
  };
  return (
    <div id="author-bar" className="panel">
      <div className="label">AUTHOR</div>
      {map ? <button className="primary" disabled={!count} onClick={save}>Save as the starter defence for {map.name}</button> : <span className="muted">This is not one of the demo maps.</span>}
      {note && <p className="hint" role="status">{note}</p>}
    </div>
  );
}
