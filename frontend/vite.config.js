import { defineConfig } from 'vite';

// The browser only ever talks to one origin, so the backend needs no CORS.
const proxy = { '/api': { target: 'http://127.0.0.1:8200', ws: true } };

export default defineConfig({
  build: { rollupOptions: { input: { game: 'index.html', apache: 'apache.html', drones: 'drones.html', people: 'people.html' } } },
  server: { host: '127.0.0.1', port: 5199, strictPort: true, proxy },
  preview: { host: '127.0.0.1', port: 5199, strictPort: true, proxy },
});
