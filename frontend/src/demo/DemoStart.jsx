// The demo's start card: five real places to defend. Choosing one loads its map pack and opens the game on a blank site (the dev
// options can put the ready-made defence on it instead), with the clock at twice normal speed. The player launches each attack from the panel on the right.

import { useEffect, useState } from 'react';
import { Mark } from '../ui/account/parts.jsx';
import { cleanSeed } from '../game.js';
import { worldId } from '../sim/world-pack.js';
import { useGame } from '../ui/hooks.js';
import { useDemo } from './demo-context.js';
import { DEMO_ATTACK, isStrike } from './representative-attack.js';
import { demoSettings } from './demo-context.js';

// What it takes to open a map: its pack, the world, and the laydown if there is one. Returns why not, or null.
export async function openDemoMap(game, map) {
  const { api, commands } = game;
  const world = worldId(map.hash, map.east, map.north);
  const missing = await game.ensureWorld(world);
  if (missing) return missing;
  let spec = null;
  const { drones, starter } = demoSettings(game.storage);
  if (map.laydown && starter) { // blank unless the dev options ask for the ready-made defence
    const reply = await fetch(`${api.base}${encodeURIComponent(map.laydown)}`);
    if (!reply.ok) return 'The ready-made defence for this map is missing.';
    const body = await reply.json();
    spec = body?.spec || body; // a saved laydown holds its spec, a bare one is the spec
  }
  const problem = commands.deploy(cleanSeed(String(map.seed ?? '1')), world) || (spec ? commands.loadLaydown(spec, world) : null);
  if (problem) return problem;
  commands.setAttack(drones.some(isStrike) ? drones : DEMO_ATTACK); // what an unnamed track is judged to be follows the drones that come
  commands.setAutoStart(false); // no waves of their own: the player launches each attack from the panel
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

// The whole demo as one zip, for playing on another computer with no connection: offered only where the live demo server has one
// built (npm run demo:zip), so a copy that was itself downloaded shows no button.
export const DEMO_ZIP = './download/Bombadil-Demo.zip';
function DownloadDemo() {
  const [zip, setZip] = useState(null);
  useEffect(() => {
    let live = true;
    fetch(DEMO_ZIP, { method: 'HEAD' }).then((r) => {
      if (live && r.ok && /zip/.test(r.headers.get('Content-Type') ?? '')) setZip({ mb: Math.round(Number(r.headers.get('Content-Length')) / 1e6), built: r.headers.get('Last-Modified') });
    }, () => {});
    return () => { live = false; };
  }, []);
  if (!zip) return null;
  const built = zip.built ? new Date(zip.built).toLocaleString([], { dateStyle: 'medium', timeStyle: 'short' }) : null;
  return (
    <p className="demo-download">
      <a id="demo-download" className="button" href={DEMO_ZIP} download="Bombadil-Demo.zip">Download the whole demo{zip.mb ? ` (${zip.mb} MB)` : ''}</a>
      <span className="muted"> To play on another computer with no connection: unzip it, then double-click Start Demo.bat.{built ? ` Built ${built}.` : ''}</span>
    </p>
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
      <p className="lead">Small drones are coming for a power site. Your sensors find them and your weapons stop them. Each map starts empty: build a defence, launch some drones, and see how it does.</p>
      {error && <p className="warn" role="alert">{error}</p>}
      {!maps && !error && <p className="muted">Looking for the maps…</p>}
      <div className="demo-maps">
        {(maps ?? []).map((map) => <MapCard key={map.file} map={map} busy={busy === map.file} disabled={!!busy} onPlay={play} />)}
      </div>
      <p className="muted">A game and a teaching tool built from public information, not a model to base real decisions on.</p>
      <button className="quiet" onClick={() => setAdvanced(true)}>I know the game: show me everything</button>
      <DownloadDemo />
    </div>
  );
}
