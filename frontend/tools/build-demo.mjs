// Builds the demo you hand over. Usage, from the frontend folder:
//
//   node tools/build-demo.mjs                 write demo-maps/index.json from the packs in demo-maps/, then build the folder
//   node tools/build-demo.mjs --manifest      only write demo-maps/index.json (the dev server and the built folder both read it)
//   node tools/build-demo.mjs --slim <pack.sgmap> [...]   slim full packs into demo-maps/ first (needs uv; see docs/DEMO.md)
//   node tools/build-demo.mjs --zip           build the folder, then zip it as Bombadil-Demo.zip, which the live demo offers as a download
//
// A map is a slim pack in demo-maps/ (<name>.sgmap). Its look comes from demo-maps/maps.config.json (name, blurb, scenario seed),
// which this script adds a stub to for a new pack. Its starter defence is <name>.laydown.json, the one you made by hand with
// ?author, or <name>.auto.laydown.json, the one the generator made. The finished folder is Bombadil-Demo/.

import { spawnSync } from 'node:child_process';
import { copyFileSync, cpSync, existsSync, mkdirSync, readFileSync, readdirSync, renameSync, rmSync, statSync, writeFileSync } from 'node:fs';
import { basename, join, resolve } from 'node:path';
import { decodePack } from '../src/api/pack-store.js';

const here = resolve(import.meta.dirname, '..');
const mapsDir = join(here, 'demo-maps'), configFile = join(mapsDir, 'maps.config.json'), outDir = join(here, 'Bombadil-Demo');
const args = process.argv.slice(2), zip = args.includes('--zip');

const readJson = (file, fallback) => { try { return JSON.parse(readFileSync(file, 'utf8')); } catch { return fallback; } };
const sgmaps = () => readdirSync(mapsDir).filter((f) => f.endsWith('.sgmap')).sort();
const laydownFor = (file) => {
  const stem = file.replace(/\.sgmap$/, '');
  return [`${stem}.laydown.json`, `${stem}.auto.laydown.json`].find((f) => existsSync(join(mapsDir, f))) ?? null;
};

// One manifest entry: what the pack store lists (hash and the rest, from the pack itself), and what the start card shows.
export async function entryFor(file, config, seeds) {
  const data = readFileSync(join(mapsDir, file));
  const { pack } = await decodePack(data.buffer.slice(data.byteOffset, data.byteOffset + data.byteLength));
  const { header } = pack, mine = config[file] ?? {}, laydown = laydownFor(file);
  // the scenario seed: yours in maps.config.json, else the one the starter defence file carries or was tuned on, else 1
  const tuned = (laydown && readJson(join(mapsDir, laydown), {}).seed) ?? seeds[file.replace(/\.sgmap$/, '')]?.seed;
  return {
    file, hash: pack.hash, name: mine.name || String(header.name || file).slice(0, 80), blurb: mine.blurb || '',
    east: header.east, north: header.north, half: header.half, tier: header.tier, lidarHalf: header.lidarHalf || 0,
    seed: String(mine.seed ?? tuned ?? '1'), laydown, bytes: data.length,
  };
}

async function writeManifest() {
  const config = readJson(configFile, {}), seeds = readJson(join(mapsDir, 'demo-seeds.json'), {});
  const maps = [];
  for (const file of sgmaps()) {
    // a stub for you to fill in. No seed: it comes from demo-seeds.json (what the starter defence was tuned on), unless you set one here
    if (!config[file]) config[file] = { name: '', blurb: 'A real place, built from open map data.' };
    maps.push(await entryFor(file, config, seeds));
  }
  writeFileSync(configFile, JSON.stringify(config, null, 2) + '\n');
  writeFileSync(join(mapsDir, 'index.json'), JSON.stringify({ maps }, null, 1) + '\n');
  for (const m of maps) console.log(`${m.file}: "${m.name}", ${(m.bytes / 1e6).toFixed(1)} MB, starter defence ${m.laydown ?? 'NONE (the player starts on an empty site)'}`);
  if (!maps.length) console.log('No .sgmap files in demo-maps/. Slim some first: node tools/build-demo.mjs --slim <pack.sgmap>');
  return maps;
}

const run = (cmd, argv, cwd = here) => {
  const r = spawnSync(cmd, argv, { cwd, stdio: 'inherit', shell: process.platform === 'win32' });
  if (r.status !== 0) { console.error(`${cmd} ${argv.join(' ')} failed`); process.exit(r.status || 1); }
};

if (args[0] === '--slim') {
  mkdirSync(mapsDir, { recursive: true });
  for (const pack of args.slice(1).filter((a) => a !== '--zip')) {
    const out = join(mapsDir, basename(pack));
    const mapbuild = [join(here, 'tools', 'mapbuild'), join(here, '..', 'tools', 'mapbuild')].find((p) => existsSync(p)); // the demo project has it beside tools/, the game's repo one level up
    if (!mapbuild) { console.error('The map builder (tools/mapbuild) is not here.'); process.exit(1); }
    run('uv', ['--directory', mapbuild, 'run', 'python', '-m', 'mapbuild.slim', '--pack', resolve(pack), '--out', out, '--keep-satellite', '--drop-map']); // the demo only ever shows the satellite view, so the OS map pictures would be downloaded for nothing
  }
}

mkdirSync(mapsDir, { recursive: true });
const maps = await writeManifest();
if (args[0] === '--manifest') process.exit(0);

// the page, then the folder
run('npx', ['vite', 'build', '--mode', 'demo']);
rmSync(outDir, { recursive: true, force: true });
cpSync(join(here, 'dist-demo'), outDir, { recursive: true });
copyFileSync(join(outDir, 'demo.html'), join(outDir, 'index.html'));
rmSync(join(outDir, 'demo.html'));
mkdirSync(join(outDir, 'maps'), { recursive: true });
copyFileSync(join(mapsDir, 'index.json'), join(outDir, 'maps', 'index.json'));
for (const m of maps) {
  copyFileSync(join(mapsDir, m.file), join(outDir, 'maps', m.file));
  if (m.laydown) copyFileSync(join(mapsDir, m.laydown), join(outDir, 'maps', m.laydown));
}
const launcher = join(here, 'demo-launcher');
for (const f of readdirSync(launcher)) copyFileSync(join(launcher, f), join(outDir, f));
const total = maps.reduce((n, m) => n + m.bytes, 0);
console.log(`\nBuilt ${outDir}: ${maps.length} maps, ${(total / 1e6).toFixed(0)} MB of maps. Copy that whole folder; the player double-clicks "Start Demo.bat".`);
if (!statSync(join(outDir, 'index.html')).size) process.exit(1);

// The whole folder in one file, for another computer: the live demo's start screen offers it (vite.config.js serves it at
// /download/). Unzip, then double-click "Start Demo.bat". Windows and macOS have a tar that writes zips; elsewhere, zip.
if (zip) {
  const file = join(here, 'Bombadil-Demo.zip'), part = `${file}.part`;
  rmSync(part, { force: true });
  const made = spawnSync('tar', ['-a', '-c', '-f', part, 'Bombadil-Demo'], { cwd: here, stdio: 'inherit' }).status === 0
    || spawnSync('zip', ['-r', '-q', part, 'Bombadil-Demo'], { cwd: here, stdio: 'inherit' }).status === 0;
  if (!made) { console.error('Could not zip the folder: neither tar nor zip worked.'); process.exit(1); }
  renameSync(part, file); // whole or not at all, so a download never gets half a zip
  console.log(`Zipped it: ${file}, ${(statSync(file).size / 1e6).toFixed(0)} MB.`);
}
