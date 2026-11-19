// The demo's start card: three real places to defend. Choosing one loads its map pack, puts the ready-made defence on it and opens the
// game on the first wave, with the next wave starting by itself and the clock at twice normal speed.

import { useEffect, useState } from 'react';
import { Mark } from '../ui/account/parts.jsx';
import { cleanSeed } from '../game.js';
import { worldId } from '../sim/world-pack.js';
import { useGame } from '../ui/hooks.js';
import { useDemo } from './demo-context.js';

// What it takes to open a map: its pack, the world, and the laydown if there is one. Returns why not, or null.
export async function openDemoMap(game, map) {
  const { api, commands } = game;
  const world = worldId(map.hash, map.east, map.north);
  const missing = await game.ensureWorld(world);
  if (missing) return missing;
  let spec = null;
  if (map.laydown) {
    const reply = await fetch(`${api.base}${encodeURIComponent(map.laydown)}`);
    if (!reply.ok) return 'The ready-made defence for this map is missing.';
    const body = await reply.json();
    spec = body?.spec || body; // a saved laydown holds its spec, a bare one is the spec
  }
  const problem = commands.deploy(cleanSeed(String(map.seed ?? '1')), world) || (spec ? commands.loadLaydown(spec, world) : null);
  if (problem) return problem;
  commands.setAutoStart(true);
  game.setSpeed(2);
  return null;
}

function MapCard({ map, busy, disabled, onPlay }) {
  return (
    <div className="demo-map" data-map={map.file}>
      <h2>{map.name}</h2>
      <p>{map.blurb}</p>
      <button className="primary" disabled={disabled} onClick={() => onPlay(map)}>{busy ? 'Opening the map…' : 'Defend this place'}</button>
    </div>
  );
}

export function DemoStart() {
  const game = useGame();
  const { setAdvanced } = useDemo();
  const [maps, setMaps] = useState(null);
  const [error, setError] = useState(null);
  const [busy, setBusy] = useState(null);
  useEffect(() => {
    let live = true;
    game.api.maps().then((list) => { if (live) setMaps(list); }, (e) => { if (live) setError(e.message); });
    return () => { live = false; };
  }, [game]);
  const play = async (map) => {
    setBusy(map.file); setError(null);
    try {
      const problem = await openDemoMap(game, map);
      if (problem) setError(problem);
    } catch (e) { setError(e.message || 'That map could not be opened.'); }
    setBusy(null);
  };
  return (
    <div className="card welcome demo-start">
      <div className="wz-debrief-head wz-brand"><Mark size={30} />BOMBADIL</div>
      <h1>Defend a site</h1>
      <p className="lead">Small drones are coming for a power site. Your sensors find them and your weapons stop them. A ready-made defence is waiting on each map: add one thing, press Start, and see how it does.</p>
      {error && <p className="warn" role="alert">{error}</p>}
      {!maps && !error && <p className="muted">Looking for the maps…</p>}
      <div className="demo-maps">
        {(maps ?? []).map((map) => <MapCard key={map.file} map={map} busy={busy === map.file} disabled={!!busy} onPlay={play} />)}
      </div>
      <p className="muted">A game and a teaching tool built from public information, not a model to base real decisions on.</p>
      <button className="quiet" onClick={() => setAdvanced(true)}>I know the game: show me everything</button>
    </div>
  );
}
