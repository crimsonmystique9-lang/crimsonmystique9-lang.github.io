/* FortFlix.io Web App service worker
 * - HTML + JSON: network-first, fall back to cache (offline viewing)
 * - App shell + images: cache-first, refreshed in the background
 * Bump VERSION when app files change. */
var VERSION = 'ff-webapp-v4';
var SHELL = [
  '/app/', '/app/index.html', '/app/app.css?v=4', '/app/app.js?v=4', '/app/vidme-collab-config.js?v=4',
  '/app/icons/icon-192.png', '/app/icons/icon-512.png', '/manifest.webmanifest',
  '/img/icon-180.png', '/app/img/hero-banner.webp', '/app/img/hero-banner-s.webp', '/favicon.ico',
  '/codes.json', '/data/releases.json'
];
self.addEventListener('install', function (e) {
  e.waitUntil(caches.open(VERSION).then(function (c) {
    return Promise.all(SHELL.map(function (u) { return c.add(new Request(u, { cache: 'reload' })).catch(function () {}); }));
  }).then(function () { return self.skipWaiting(); }));
});
self.addEventListener('activate', function (e) {
  e.waitUntil(caches.keys().then(function (ks) {
    return Promise.all(ks.filter(function (k) { return k !== VERSION; }).map(function (k) { return caches.delete(k); }));
  }).then(function () { return self.clients.claim(); }));
});
function isData(req, url) {
  return req.mode === 'navigate' || req.destination === 'document' || /\.html$/.test(url.pathname) || /\.json$|\.webmanifest$/.test(url.pathname) || url.pathname.endsWith('/');
}
self.addEventListener('fetch', function (e) {
  var req = e.request;
  if (req.method !== 'GET') return;
  var url = new URL(req.url);
  if (url.origin !== location.origin) return; /* downloads (GitHub Releases) go straight to the network */
  if (isData(req, url)) {
    e.respondWith(fetch(req).then(function (res) {
      if (res && res.ok) { var copy = res.clone(); caches.open(VERSION).then(function (c) { c.put(req, copy); }); }
      return res;
    }).catch(function () {
      return caches.match(req, { ignoreSearch: true }).then(function (hit) {
        if (hit) return hit;
        if (req.mode === 'navigate') return caches.match('/app/');
        return new Response('', { status: 504, statusText: 'Offline' });
      });
    }));
    return;
  }
  e.respondWith(caches.match(req, { ignoreSearch: true }).then(function (hit) {
    var net = fetch(req).then(function (res) {
      if (res && res.ok) { var copy = res.clone(); caches.open(VERSION).then(function (c) { c.put(req, copy); }); }
      return res;
    }).catch(function () { return hit; });
    return hit || net;
  }));
});
