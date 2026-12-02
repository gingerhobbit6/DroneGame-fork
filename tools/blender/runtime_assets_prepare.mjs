// Run from the repository root before the Blender derivative build.
import { createHash } from 'node:crypto';
import { existsSync, mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { isDeepStrictEqual } from 'node:util';
import { ASSETS } from '../../frontend/src/asset-preview/catalogue.js';

const hash = path => createHash('sha256').update(readFileSync(path)).digest('hex');
const args = process.argv.slice(2);
if (args.length && (args.length !== 2 || args[0] !== '--exclude')) throw new Error('Usage: runtime_assets_prepare.mjs [--exclude id,id]');
const excluded = new Set(args.length ? args[1].split(',') : []);
for (const id of excluded) if (!Object.hasOwn(ASSETS, id)) throw new Error(`Unknown excluded asset: ${id}`);
const inputPath = 'output/integration/assets/input.json';
const previous = excluded.size && existsSync(inputPath) ? JSON.parse(readFileSync(inputPath, 'utf8')) : {};
const equipmentMetadata = (id, asset) => {
  if (asset.exportCategory !== 'equipment') return {};
  const manifest = JSON.parse(readFileSync(`frontend/public/assets/${id}/manifest.json`, 'utf8'));
  if (manifest.category !== 'equipment' || !asset.equipment || !isDeepStrictEqual(manifest.equipment, asset.equipment)
    || !isDeepStrictEqual(manifest.articulation ?? {}, asset.articulation ?? {})) {
    throw new Error(`${id}: preview rig metadata differs from the original export manifest`);
  }
  return { equipment: asset.equipment, ...(asset.articulation ? { articulation: asset.articulation } : {}) };
};
const catalogue = { ...previous, ...Object.fromEntries(Object.entries(ASSETS).filter(([id]) => !excluded.has(id)).map(([id, asset]) => [id, {
  id, title: asset.title, mounted: !!asset.mountedSystem && asset.exportCategory !== 'equipment',
  category: asset.exportCategory === 'equipment' ? 'equipment'
    : asset.group === 'Ground systems' ? 'vehicle' : asset.exportCategory === 'projectile' ? 'projectile' : 'aircraft',
  ...equipmentMetadata(id, asset),
  motions: asset.motions.map(({ name, axis, speed }) => ({ name, axis, speed })),
  source: `art/${id}/${id}.blend`,
  reference: `frontend/public/assets/${id}/${id}.glb`,
  sourceSha256: hash(`art/${id}/${id}.blend`),
  referenceSha256: hash(`frontend/public/assets/${id}/${id}.glb`),
  manifestSha256: hash(`frontend/public/assets/${id}/manifest.json`),
}])) };
mkdirSync('output/integration/assets', { recursive: true });
writeFileSync(inputPath, JSON.stringify(catalogue, null, 2) + '\n');
console.log(JSON.stringify({ assets: Object.keys(catalogue).length, mounted: Object.values(catalogue).filter(a => a.mounted).length, excluded: [...excluded] }));
