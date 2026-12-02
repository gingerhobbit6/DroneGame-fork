import { createReadStream, existsSync, statSync } from 'node:fs';
import { extname, join, resolve } from 'node:path';
import { defineConfig } from 'vite';

// The browser only ever talks to one origin, so the backend needs no CORS.
const proxy = { '/api': { target: 'http://127.0.0.1:8200', ws: true } };

const TYPES = { '.json': 'application/json', '.sgmap': 'application/octet-stream' };

// The demo's map packs live in demo-maps/ and are served at /maps/ while developing (the demo build script copies them into the
// finished folder). Only the demo's page asks for them.
const demoMaps = () => ({
  name: 'demo-maps',
  configureServer(server) {
    server.middlewares.use('/maps', (req, res, next) => {
      const file = resolve(join('demo-maps', decodeURIComponent((req.url || '/').split('?')[0])));
      if (!file.startsWith(resolve('demo-maps')) || !existsSync(file) || !statSync(file).isFile()) { next(); return; }
      // A pack is tens of megabytes, so the browser keeps it and only asks whether it has changed: an unchanged one comes back as
      // a 304 with no body, which matters over a slow link (demo:remote). The tag changes whenever the file is rebuilt.
      const { size, mtimeMs } = statSync(file), tag = `"${size.toString(36)}-${Math.floor(mtimeMs).toString(36)}"`;
      res.setHeader('ETag', tag);
      res.setHeader('Cache-Control', 'no-cache');
      if (req.headers['if-none-match'] === tag) { res.statusCode = 304; res.end(); return; }
      res.setHeader('Content-Type', TYPES[extname(file)] || 'application/octet-stream');
      res.setHeader('Content-Length', size);
      createReadStream(file).pipe(res);
    });
    // The finished demo, zipped (npm run demo:zip), for the start screen's download button. Only that one file: 404 until it is built.
    server.middlewares.use('/download/Bombadil-Demo.zip', (req, res, next) => {
      const file = resolve('Bombadil-Demo.zip');
      if (!['GET', 'HEAD'].includes(req.method) || !existsSync(file)) { next(); return; }
      const { size, mtime } = statSync(file);
      res.setHeader('Content-Type', 'application/zip');
      res.setHeader('Content-Disposition', 'attachment; filename="Bombadil-Demo.zip"');
      res.setHeader('Content-Length', size);
      res.setHeader('Last-Modified', mtime.toUTCString());
      res.setHeader('Cache-Control', 'no-cache');
      if (req.method === 'HEAD') { res.end(); return; }
      createReadStream(file).pipe(res);
    });
  },
});

// `vite build --mode demo` makes the demo page (dist-demo/demo.html, renamed to index.html by tools/build-demo.mjs).
// Folders the page is never built from. A change there (the map builder's Python environment holds HTML templates, and a changed HTML
// file reloads every open page) must not restart a page halfway through downloading a map.
const watch = { ignored: ['**/tools/**', '**/demo-maps/**', '**/demo-maps-retired/**', '**/dist-demo/**', '**/Bombadil-Demo/**', '**/docs/**', '**/.claude/**'] };

export default defineConfig(({ mode }) => ({
  build: { rollupOptions: { input: { game: 'index.html', apache: 'apache.html', drones: 'drones.html', people: 'people.html' } } },
  server: { host: '127.0.0.1', port: 5199, strictPort: true, proxy, watch },
  preview: { host: '127.0.0.1', port: 5199, strictPort: true, proxy },
  ...(mode === 'demo' ? { base: './', plugins: [demoMaps()], build: { outDir: 'dist-demo', emptyOutDir: true, rollupOptions: { input: resolve('demo.html') } } } : {}),
}));
