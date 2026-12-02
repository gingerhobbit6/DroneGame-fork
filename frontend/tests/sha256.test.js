// sha256.js: the pack check's fallback where crypto.subtle is missing (a phone on http over Tailscale), against Node's own SHA-256.
import { createHash } from 'node:crypto';
import { existsSync, readFileSync } from 'node:fs';
import { describe, expect, it, vi } from 'vitest';
import { digest256, sha256 } from '../src/api/sha256.js';
import { decodePack } from '../src/api/pack-store.js';
import { encodePack } from './support/fixture-pack.js';

const MOJAVE = 'demo-maps/mojave_ivanpah.sgmap'; // built locally and kept out of git, so only checked where it is

// Decodes a pack as a browser with no crypto.subtle does.
async function decodeWithoutSubtle(data) {
  vi.stubGlobal('crypto', {});
  try {
    expect(globalThis.crypto.subtle).toBeUndefined();
    return await decodePack(data);
  } finally {
    vi.unstubAllGlobals();
  }
}

const hex = (buffer) => Buffer.from(buffer).toString('hex');
const node = (bytes) => createHash('sha256').update(bytes).digest('hex');

describe('sha256', () => {
  it('gives the standard answers', () => {
    expect(hex(sha256(new Uint8Array()))).toBe('e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855');
    expect(hex(sha256(new TextEncoder().encode('abc')))).toBe('ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad');
  });

  it('agrees with Node at every length round a block edge, and on a large buffer', () => {
    const bytes = Uint8Array.from({ length: 300 }, (_, i) => (i * 131 + 7) & 255);
    for (let n = 0; n <= 200; n++) expect(hex(sha256(bytes.subarray(0, n)))).toBe(node(bytes.subarray(0, n)));
    const big = new Uint8Array(5_000_003).map((_, i) => (i * 2654435761) >>> 24);
    expect(hex(sha256(big))).toBe(node(big));
  });

  it('opens a map pack with no crypto.subtle, as a phone on http does', async () => {
    const data = await encodePack();
    const { pack } = await decodeWithoutSubtle(data);
    expect(pack.hash).toBe((await decodePack(data)).pack.hash);
    vi.stubGlobal('crypto', {});
    try {
      expect(hex(await digest256(new Uint8Array([1, 2, 3])))).toBe(node(new Uint8Array([1, 2, 3])));
    } finally {
      vi.unstubAllGlobals();
    }
  });

  it.skipIf(!existsSync(MOJAVE))('opens the real Mojave demo pack with no crypto.subtle', async () => {
    const data = readFileSync(MOJAVE);
    const { pack } = await decodeWithoutSubtle(data.buffer.slice(data.byteOffset, data.byteOffset + data.byteLength));
    expect(pack.hash).toBe('a85d3a4e44af139dab255e374869544d');
  }, 60000);
});
