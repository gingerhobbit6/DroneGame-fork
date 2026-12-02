// The demo's live dev server on the usual Bombadil port, 8200, for this machine and your Tailscale network at once, and nowhere
// else: not the Wi-Fi, not the wider internet. Edits reload on every device that has it open, and the dev options show.
//
//   npm.cmd run demo:remote
//
// Then open http://localhost:8200/demo.html here, or http://<Tailscale address>:8200/demo.html (or the machine's MagicDNS name,
// such as trace.tail6b29bc.ts.net) from a phone or laptop signed in to the same tailnet. As with the Bombadil server, SITEGUARD_HOST
// names the addresses to serve ("127.0.0.1,100.x.y.z"; it finds the Tailscale address if unset) and SITEGUARD_EXTRA_HOSTS any
// further names to accept. Every address (0.0.0.0) is refused. PORT changes the port. The Bombadil server cannot run at the same
// time on the same port.
//
// Vite listens on 127.0.0.1; for each other address a Python relay (tailnet-relay.py) passes connections straight through to it,
// websockets and all, so hot reload works from every device. PYTHON names the interpreter if `python` is not the right one.

import { spawn } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import { networkInterfaces } from 'node:os';
import { createGzip } from 'node:zlib';
import { createServer } from 'vite';

const port = Number(process.env.PORT) || 8200;
const listed = (text) => (text ?? '').split(',').map((s) => s.trim()).filter(Boolean);
const inTailnet = (ip) => { const [a, b] = ip.split('.').map(Number); return a === 100 && b >= 64 && b <= 127; };
const tailscale = Object.values(networkInterfaces()).flat().find((n) => n && n.family === 'IPv4' && !n.internal && inTailnet(n.address))?.address;

const hosts = listed(process.env.SITEGUARD_HOST);
if (!hosts.length) hosts.push('127.0.0.1', ...(tailscale ? [tailscale] : []));
if (hosts.some((h) => ['0.0.0.0', '::', '*'].includes(h))) {
  console.error('SITEGUARD_HOST must name addresses of this machine, not every address (0.0.0.0).');
  process.exit(1);
}
const others = hosts.filter((h) => h !== '127.0.0.1' && h !== 'localhost');
if (!others.length) console.warn('No Tailscale address found: serving this machine only. Start Tailscale, or set SITEGUARD_HOST.');

// The dev server sends the page's code uncompressed: about 19 MB in 246 files, three.js alone 6 MB. Over Tailscale (often through one
// of its relay servers) that is most of the wait, so text is gzipped on the way out, to about a fifth. Map packs are already
// compressed and pass straight through, as does anything with no body (a 304).
const TEXT = /javascript|css|html|json|svg|text\//;
const squeeze = () => ({
  name: 'demo-remote-gzip',
  configureServer(server) {
    server.middlewares.use((req, res, next) => {
      if (!/\bgzip\b/.test(req.headers['accept-encoding'] ?? '') || req.url.startsWith('/maps/') || req.url.startsWith('/download/')) { next(); return; }
      const write = res.write.bind(res), end = res.end.bind(res);
      let gzip = null, decided = false;
      const decide = () => {
        if (decided) return gzip;
        decided = true;
        if (res.headersSent || res.statusCode !== 200 || res.getHeader('Content-Encoding') || !TEXT.test(String(res.getHeader('Content-Type') ?? ''))) return null;
        res.removeHeader('Content-Length');
        res.setHeader('Content-Encoding', 'gzip');
        res.setHeader('Vary', 'Accept-Encoding');
        gzip = createGzip({ level: 6 });
        gzip.on('data', (chunk) => write(chunk));
        gzip.on('end', () => end());
        return gzip;
      };
      res.write = (chunk, encoding, done) => (decide() ? gzip.write(chunk, encoding, done) : write(chunk, encoding, done));
      res.end = (chunk, encoding, done) => {
        if (typeof chunk === 'function') { done = chunk; chunk = undefined; }
        if (!decide()) return end(chunk, encoding, done);
        if (chunk != null) gzip.write(chunk, typeof encoding === 'string' ? encoding : undefined);
        if (done) res.once('finish', done);
        gzip.end();
        return res;
      };
      next();
    });
  },
});

const vite = await createServer({
  mode: 'demo',
  plugins: [squeeze()],
  server: { host: '127.0.0.1', port, strictPort: true, allowedHosts: ['.ts.net', ...listed(process.env.SITEGUARD_EXTRA_HOSTS)] },
});
await vite.listen();

// Python relays the other addresses: Windows Firewall here lets Python through on Private networks (Tailscale is one) and blocks
// Node.js there. The relay stops when this does.
if (others.length) {
  const relay = spawn(process.env.PYTHON || 'python', [fileURLToPath(new URL('./tailnet-relay.py', import.meta.url)), String(port), ...others], { stdio: 'inherit' });
  relay.on('exit', (code) => { if (code) { console.error('The Python relay stopped, so other devices cannot reach the demo.'); process.exit(1); } });
  for (const signal of ['SIGINT', 'SIGTERM']) process.on(signal, () => { relay.kill(); process.exit(0); });
  process.on('exit', () => relay.kill());
}

console.log('\nBombadil demo, live:');
for (const host of hosts) console.log(`  http://${host === '127.0.0.1' ? 'localhost' : host}:${port}/demo.html`);
for (const name of listed(process.env.SITEGUARD_EXTRA_HOSTS)) console.log(`  http://${name}:${port}/demo.html`);
console.log('Ctrl+C stops it.\n');
