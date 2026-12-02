# The demo build

A separate page and folder for someone who has never seen the game and will play for about ten minutes. It opens on a choice of three real places, each with a ready-made defence. The player adds one thing, presses **Start the attack**, and sees how it went. There is no login, no money to manage and no network to wire. Everything else is behind one button, **Show advanced**, which gives the full game on the same map.

It is the same code as the full game. Nothing under `frontend/src/sim` changes, so the rules, runs and replays are the same, and the demo build never talks to the backend.

## What the player sees

| Screen | What it shows |
|---|---|
| Start card | The maps, each with a **Defend this place** button |
| Simple screen | Site health, wave, drones stopped and got through, money left; **Start the attack**, speed, zoom and start over; four things to add (radar, camera, jammer, interceptor); three short tips before the first wave |
| Results | Waves held, drones stopped and got through, one suggestion, **Try again**, **Another map**, **Show advanced**, and the full report folded away |
| Show advanced | The full toolbar, controls, SAPIENT panels, overlays, wizard and shortcuts. **Back to simple** returns. The choice is remembered in that browser |

The simple screen keeps only the camera keys, Space and Esc as shortcuts. The map's data credit stays on screen (the **©** mark).

## Making the folder

Run these from `frontend/`:

```powershell
npm ci
node tools/build-demo.mjs
```

It writes `demo-maps/index.json`, builds the page with `vite build --mode demo`, and assembles **`frontend/Bombadil-Demo/`**: the page, `maps/` and the launcher. Copy that whole folder to the other computer. The player double-clicks **Start Demo.bat**, which runs `serve.ps1`, a small server built into Windows PowerShell that serves the folder to their own browser at `http://localhost:8765`. Nothing is installed and nothing leaves the computer. On a Mac or Linux they run `serve.sh` (needs python3). A page opened straight from the disk will not work, because browsers will not load modules or map files from `file://`.

For development, `npm run demo:dev` serves the demo at `http://localhost:5199/demo.html` with `demo-maps/` at `/maps/`.

## As a project of its own

The demo can live outside this repo, with only what it needs. From `frontend/`:

```powershell
node tools/export-demo-project.mjs "$HOME/Documents/BombadilDemo" --packs <folder of slim .sgmap files>
```

This copies the game's source, the demo page and build, the map builder, the demo tests and the generated starter defences into that folder (and runs `git init` if it is not a repository). Run it again after a fix here to bring the fix over. It replaces `src/`, `tools/`, `tests/`, `demo-launcher/` and `docs/`, and never touches `.git`, `node_modules`, any `.sgmap`, `maps.config.json` or your `<map>.laydown.json` files. Make code changes in this repo, and map and starter-defence changes in the project. The project has its own README and the same commands (`npm ci`, `npm run demo:dev`, `npm run demo:build`).

## Setting up each map's starter defence

You choose what each map starts with.

1. Open `http://localhost:5199/demo.html?author` (or the built page with `?author` on the end).
2. Choose the map. It opens with its current starter defence, if there is one.
3. Click **Show advanced**. Remove what you do not want, place what you do, wire it, and check it against a wave or two.
4. A small **AUTHOR** panel at the bottom left says **Save as the starter defence for** that map. Click it. The browser downloads `<map>.laydown.json`.
5. Move that file into `frontend/demo-maps/` and run `node tools/build-demo.mjs` again.

The demo uses, in this order, `<map>.laydown.json` (yours), then `<map>.auto.laydown.json` (made by `tools/demo-laydowns.mjs`), then an empty site. Leave a little of the budget spare, so the one thing a new player adds makes a difference. The author panel appears only with `?author`.

## Adding a new map

1. Build the full pack as usual ([MAPS.md](MAPS.md)). A British lidar pack takes hours the first time.
2. Slim it and add it to the demo:

   ```powershell
   node tools/build-demo.mjs --slim "$HOME/site-guard-maps/packs/your_pack.sgmap"
   ```

   This runs `tools/mapbuild`'s `slim` command, which keeps the ground exactly and shrinks the pictures and the number of buildings drawn. The slim pack lands in `frontend/demo-maps/`. Each pack serves one start point, its middle, so each map has one fixed site.
3. Open `demo-maps/maps.config.json`. The build adds a stub for the new pack. Fill in its `name` (the card's title, otherwise the pack's own name), `blurb` (one plain sentence) and `seed` (the scenario seed: the same seed and defence always give the same attack).
4. Set up its starter defence as above, or let `tools/demo-laydowns.mjs <pack.sgmap>` make a first one.
5. Run `node tools/build-demo.mjs`.

Every map in `demo-maps/` is listed, in file-name order. To drop one, delete its `.sgmap`.

## Light on weak computers

The demo turns on `view.lite`, which the 3D view reads when it is made: no antialiasing or shadows, a smaller map picture, a coarser ground mesh, fewer trees and buildings drawn, and a frame-rate cap. These change only how things are drawn, never the rules. Slim packs help a second way: a world is cut from a pack at about 2,700 by 2,700 points, and fewer buildings and smaller pictures mean less to hold and draw.

## Licences

`LICENCES.txt` in the folder lists the data credits. Check it against the data your maps were built from before you hand the demo to anyone. The map's own credit line, behind the **©**, is the one the licences ask to be shown with the map.

## Where it lives

| What | Where |
|---|---|
| The page | `frontend/demo.html`, `frontend/src/demo/main.jsx` |
| Guest and files instead of the backend | `src/demo/demo-api.js` |
| The simple screen, start card, tips and results | `src/demo/SimplePanels.jsx`, `SimpleToolbar.jsx`, `DemoStart.jsx`, `DemoCoach.jsx`, `DemoResult.jsx` |
| The switch and the author panel | `src/demo/demo-context.js`, `DemoRoot.jsx`, `AuthorBar.jsx` |
| Where the full screen and the simple one split | `Screen` in `src/ui/App.jsx`, the start and end cards in `src/ui/Overlay.jsx`, `view.demo` and `view.advanced` in `src/render/view.js` |
| The build and the launcher | `frontend/tools/build-demo.mjs`, `frontend/demo-launcher/`, the `demo` mode in `frontend/vite.config.js` |
| Tests | `frontend/tests/demo.test.jsx` |
