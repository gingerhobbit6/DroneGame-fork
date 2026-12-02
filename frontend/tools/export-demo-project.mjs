// Makes (or refreshes) the demo as a project of its own, outside this repo, with only what the demo needs: the game's source, the demo
// page and its build, the map builder, and the demo's maps and tests. Run again after changing the game here to bring the fixes over.
//
//   node tools/export-demo-project.mjs [folder] [--packs <folder of .sgmap files>]
//
// folder: where the project goes. Default: Documents/BombadilDemo.
// What it replaces: src/, tools/, tests/, demo-launcher/, docs/, and the files at the top that come from here.
// What it never touches: your .git, node_modules, every .sgmap, demo-maps/maps.config.json and every <name>.laydown.json (the ones you
// made), Bombadil-Demo/ and dist-demo/. A pack from --packs is copied only if the project does not have it already.

import { spawnSync } from 'node:child_process';
import { copyFileSync, cpSync, existsSync, mkdirSync, readFileSync, readdirSync, rmSync, writeFileSync } from 'node:fs';
import { homedir } from 'node:os';
import { join, resolve } from 'node:path';

const frontend = resolve(import.meta.dirname, '..'), repo = resolve(frontend, '..');
const args = process.argv.slice(2);
const packsAt = args.includes('--packs') ? resolve(args[args.indexOf('--packs') + 1]) : null;
const target = resolve(args.find((a, i) => !a.startsWith('--') && args[i - 1] !== '--packs') ?? join(homedir(), 'Documents', 'BombadilDemo'));
if (target === repo || target.startsWith(repo + '\\') || target.startsWith(repo + '/')) { console.error('The demo project has to be outside this repo.'); process.exit(1); }

// what comes over from frontend/, replaced each time
const FOLDERS = ['src', 'demo-launcher'];
const FILES = ['demo.html', 'vite.config.js', 'vitest.config.js', 'package-lock.json'];
const TOOLS = ['build-demo.mjs', 'demo-laydowns.mjs', 'check-pack.mjs', 'demo-remote.mjs', 'tailnet-relay.py'];
const TESTS = ['demo.test.jsx', 'demo-laydowns.test.js', 'lite.test.js', 'demo-dev.test.js', 'grids-utm.test.js', 'sha256.test.js'];
const SKIP = new Set(['node_modules', '.venv', '__pycache__', '.pytest_cache', 'dist', 'dist-demo', 'Bombadil-Demo']);

const keep = (src) => !src.split(/[\\/]/).some((part) => SKIP.has(part));
const copyDir = (from, to) => cpSync(from, to, { recursive: true, filter: keep });

mkdirSync(target, { recursive: true });
for (const name of [...FOLDERS, 'tools', 'tests', 'docs']) rmSync(join(target, name), { recursive: true, force: true });
for (const name of FOLDERS) copyDir(join(frontend, name), join(target, name));
mkdirSync(join(target, 'tools'), { recursive: true });
for (const name of TOOLS) copyFileSync(join(frontend, 'tools', name), join(target, 'tools', name));
copyDir(join(repo, 'tools', 'mapbuild'), join(target, 'tools', 'mapbuild'));
mkdirSync(join(target, 'tests'), { recursive: true });
copyDir(join(frontend, 'tests', 'support'), join(target, 'tests', 'support'));
for (const name of TESTS) copyFileSync(join(frontend, 'tests', name), join(target, 'tests', name));
mkdirSync(join(target, 'docs'), { recursive: true });
copyFileSync(join(repo, 'docs', 'DEMO.md'), join(target, 'docs', 'DEMO.md'));
copyFileSync(join(repo, 'docs', 'MAPS.md'), join(target, 'docs', 'MAPS.md'));
for (const name of FILES) copyFileSync(join(frontend, name), join(target, name));

// the project's own package.json: the same dependencies (so the lockfile still fits), and only the demo's commands
const pkg = JSON.parse(readFileSync(join(frontend, 'package.json'), 'utf8'));
writeFileSync(join(target, 'package.json'), JSON.stringify({
  name: 'bombadil-demo', private: true, version: pkg.version, type: 'module',
  scripts: { dev: 'vite --mode demo', 'demo:dev': 'vite --mode demo', 'demo:build': 'node tools/build-demo.mjs', 'demo:zip': 'node tools/build-demo.mjs --zip', 'demo:remote': 'node tools/demo-remote.mjs', test: 'vitest run', 'check-pack': 'node tools/check-pack.mjs' },
  dependencies: pkg.dependencies, devDependencies: pkg.devDependencies,
}, null, 2) + '\n');

// the demo's maps: what the generator made comes over each time; what you made, and every pack, stays as it is
const maps = join(target, 'demo-maps');
mkdirSync(maps, { recursive: true });
const from = join(frontend, 'demo-maps');
if (existsSync(from)) for (const f of readdirSync(from)) if (f.endsWith('.auto.laydown.json') || f === 'demo-seeds.json') copyFileSync(join(from, f), join(maps, f));
if (packsAt) for (const f of readdirSync(packsAt)) if (f.endsWith('.sgmap') && !existsSync(join(maps, f))) { copyFileSync(join(packsAt, f), join(maps, f)); console.log(`copied ${f}`); }

if (!existsSync(join(target, 'README.md'))) {
  writeFileSync(join(target, 'README.md'), `# Bombadil demo

A short, simple version of the Bombadil counter-drone game for someone who has never played it: five real places to defend,
and a single "Show advanced" button for the full game. It runs in the browser with no server.

This folder is exported from the main game's repo with \`node tools/export-demo-project.mjs\`. Its source (\`src/\`, \`tools/\`, \`tests/\`, \`docs/\`) is
replaced each time that runs, so make code changes in the main repo. What is yours here: \`demo-maps/\` (the maps, \`maps.config.json\` and your
\`<map>.laydown.json\` files).

\`\`\`powershell
npm ci
npm run demo:dev        # http://localhost:5199/demo.html  (add ?author to save a map's starter defence)
npm run demo:build      # makes Bombadil-Demo/: copy it to the other computer, and they double-click "Start Demo.bat"
npm run demo:zip        # the same, zipped too, for the Download button of npm run demo:remote
npm test
\`\`\`

Everything else, including adding a new map, is in [docs/DEMO.md](docs/DEMO.md).
`);
}
if (!existsSync(join(target, '.gitignore'))) writeFileSync(join(target, '.gitignore'), 'node_modules/\ndist-demo/\nBombadil-Demo/\nBombadil-Demo.zip\ncoverage/\n# map packs are big and built locally: keep them out of git\n*.sgmap\ndemo-maps/index.json\n.venv/\n__pycache__/\n');
if (!existsSync(join(target, '.git'))) spawnSync('git', ['init', '-q'], { cwd: target, stdio: 'inherit' });

console.log(`Exported the demo project to ${target}`);
