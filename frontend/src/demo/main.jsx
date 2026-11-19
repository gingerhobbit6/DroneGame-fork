// The demo's entry: the same game, with a guest instead of a login, map packs read from files beside the page, and the drawing
// lightened for weak graphics. ?author adds the bar for saving a map's starter defence.

import { createRoot } from 'react-dom/client';
import { createGame } from '../game.js';
import { view } from '../render/view.js';
import '../style.css';
import '../ui/unit-panels.css';
import '../ui/assistant/wizard.css';
import '../ui/map-panels.css';
import '../ui/catalogue.css';
import '../mobile.css';
import './demo.css';
import { createDemoApi, demoFetchFile } from './demo-api.js';
import { DemoRoot } from './DemoRoot.jsx';

const base = new URL('./maps/', document.baseURI).href;
view.lite = true; // read when the 3D view is made, so it goes first
const game = createGame({ seed: '1', terrainSeed: '1', api: createDemoApi(base), fetchFile: demoFetchFile(base) });
createRoot(document.getElementById('root')).render(<DemoRoot game={game} />);
addEventListener('pagehide', game.pageClosing);

if (import.meta.env.DEV) window.game = game;
