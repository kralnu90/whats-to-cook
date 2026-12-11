// Bump VERSION to push an update to installed copies.
const VERSION = 'v0.4.0';
const CACHE = 'wfd-' + VERSION;
const ASSETS = ['./', './index.html', './manifest.json', './icons/icon.svg', './icons/icon-192.png', './icons/icon-512.png',
  './ml/worker.js', './ml/ort.wasm.min.js', './ml/ort-wasm-simd-threaded.mjs', './ml/labels.json', './ml/text.bin'];
// The big food spotter files (spotter.onnx, the .wasm) are downloaded on demand by the page into the 'wfd-ml-' cache.

self.addEventListener('install', (e) => {
  e.waitUntil(caches.open(CACHE).then((c) => c.addAll(ASSETS)).then(() => self.skipWaiting()));
});

self.addEventListener('activate', (e) => {
  e.waitUntil(
    caches.keys()
      .then((keys) => Promise.all(keys.filter((k) => k !== CACHE && !k.startsWith('wfd-ml-')).map((k) => caches.delete(k))))
      .then(() => self.clients.claim())
  );
});

// Same-origin only: network first so updates show, cache when offline.
self.addEventListener('fetch', (e) => {
  const req = e.request;
  const url = new URL(req.url);
  if (req.method !== 'GET' || url.origin !== self.location.origin) return;
  // version.json is how the app spots updates: never cache it.
  if (url.pathname.endsWith('/version.json')) return;
  // The page manages the food spotter's big files itself.
  if (url.pathname.endsWith('.onnx') || url.pathname.endsWith('.wasm')) return;
  e.respondWith(
    fetch(req)
      .then((res) => {
        const copy = res.clone();
        caches.open(CACHE).then((c) => c.put(req, copy));
        return res;
      })
      .catch(() => caches.match(req, { ignoreSearch: true }).then((r) => r || caches.match('./index.html')))
  );
});
