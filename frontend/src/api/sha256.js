// SHA-256 in plain JavaScript, for a page the browser does not count as secure: crypto.subtle exists only on https and localhost, so a
// phone opening the demo over http on a Tailscale address has none (demo:remote). Slower than the browser's own, about a second
// for a map pack's grids on a phone, and the same answer.

const primes = [];
for (let n = 2; primes.length < 64; n++) if (primes.every((p) => n % p)) primes.push(n);
const fraction = (x) => ((x - Math.floor(x)) * 2 ** 32) >>> 0; // the first 32 bits after the point, as the standard defines its constants
const K = Uint32Array.from(primes, (p) => fraction(Math.cbrt(p)));
const START = Uint32Array.from(primes.slice(0, 8), (p) => fraction(Math.sqrt(p)));

// bytes: a Uint8Array. Returns the 32-byte digest as an ArrayBuffer, as crypto.subtle.digest does.
export function sha256(bytes) {
  const h = START.slice(), w = new Uint32Array(64);
  const block = (b, o) => {
    for (let i = 0; i < 16; i++, o += 4) w[i] = (b[o] << 24) | (b[o + 1] << 16) | (b[o + 2] << 8) | b[o + 3];
    for (let i = 16; i < 64; i++) {
      const x = w[i - 15], y = w[i - 2];
      const s0 = ((x >>> 7) | (x << 25)) ^ ((x >>> 18) | (x << 14)) ^ (x >>> 3);
      const s1 = ((y >>> 17) | (y << 15)) ^ ((y >>> 19) | (y << 13)) ^ (y >>> 10);
      w[i] = (w[i - 16] + s0 + w[i - 7] + s1) | 0;
    }
    let a = h[0], b2 = h[1], c = h[2], d = h[3], e = h[4], f = h[5], g = h[6], hh = h[7];
    for (let i = 0; i < 64; i++) {
      const S1 = ((e >>> 6) | (e << 26)) ^ ((e >>> 11) | (e << 21)) ^ ((e >>> 25) | (e << 7));
      const t1 = (hh + S1 + ((e & f) ^ (~e & g)) + K[i] + w[i]) | 0;
      const S0 = ((a >>> 2) | (a << 30)) ^ ((a >>> 13) | (a << 19)) ^ ((a >>> 22) | (a << 10));
      const t2 = (S0 + ((a & b2) ^ (a & c) ^ (b2 & c))) | 0;
      hh = g; g = f; f = e; e = (d + t1) | 0; d = c; c = b2; b2 = a; a = (t1 + t2) | 0;
    }
    h[0] += a; h[1] += b2; h[2] += c; h[3] += d; h[4] += e; h[5] += f; h[6] += g; h[7] += hh;
  };
  const n = bytes.length, whole = n - (n % 64);
  for (let o = 0; o < whole; o += 64) block(bytes, o);
  // the last part of a block, a 1 bit, zeros, and the length in bits as 64 bits
  const left = n - whole, tail = new Uint8Array(left < 56 ? 64 : 128), view = new DataView(tail.buffer);
  tail.set(bytes.subarray(whole));
  tail[left] = 0x80;
  view.setUint32(tail.length - 8, Math.floor(n / 2 ** 29));
  view.setUint32(tail.length - 4, (n * 8) >>> 0);
  for (let o = 0; o < tail.length; o += 64) block(tail, o);
  const out = new DataView(new ArrayBuffer(32));
  h.forEach((v, i) => out.setUint32(4 * i, v));
  return out.buffer;
}

// The browser's own where it has one, which is faster.
export const digest256 = (bytes) => (globalThis.crypto?.subtle?.digest ? globalThis.crypto.subtle.digest('SHA-256', bytes) : Promise.resolve(sha256(bytes)));
