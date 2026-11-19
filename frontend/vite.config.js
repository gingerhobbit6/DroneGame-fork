import { createReadStream, existsSync, statSync } from 'node:fs';
import { extname, join, resolve } from 'node:path';
import { defineConfig } from 'vite';

// The browser only ever talks to one origin, so the backend needs no CORS.
const proxy = { '/api': 'http://127.0.0.1:8200' };

const TYPES = { '.json': 'application/json', '.sgmap': 'application/octet-stream' };

// The demo's map packs live in demo-maps/ and are served at /maps/ while developing (the demo build script copies them into the
// finished folder). Only the demo's page asks for them.
const demoMaps = () => ({
  name: 'demo-maps',
  configureServer(server) {
    server.middlewares.use('/maps', (req, res, next) => {
      const file = resolve(join('demo-maps', decodeURIComponent((req.url || '/').split('?')[0])));
      if (!file.startsWith(resolve('demo-maps')) || !existsSync(file) || !statSync(file).isFile()) { next(); return; }
      res.setHeader('Content-Type', TYPES[extname(file)] || 'application/octet-stream');
      createReadStream(file).pipe(res);
    });
  },
});

// `vite build --mode demo` makes the demo page (dist-demo/demo.html, renamed to index.html by tools/build-demo.mjs).
export default defineConfig(({ mode }) => ({
  server: { host: '127.0.0.1', port: 5199, strictPort: true, proxy },
  preview: { host: '127.0.0.1', port: 5199, strictPort: true, proxy },
  ...(mode === 'demo' ? { base: './', plugins: [demoMaps()], build: { outDir: 'dist-demo', emptyOutDir: true, rollupOptions: { input: resolve('demo.html') } } } : {}),
}));
