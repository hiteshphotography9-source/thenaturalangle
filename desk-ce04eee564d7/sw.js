/* TNA Studio Desk: opens fast and works offline. Sheet sync calls are never cached. */
const CACHE = 'tna-desk-v2';
const SHELL = ['./', 'manifest.webmanifest', 'icon-192.png', 'icon-512.png'];
self.addEventListener('install', e => { e.waitUntil(caches.open(CACHE).then(c => c.addAll(SHELL)).then(() => self.skipWaiting())); });
self.addEventListener('activate', e => { e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k !== CACHE).map(k => caches.delete(k)))).then(() => self.clients.claim())); });
self.addEventListener('fetch', e => {
  const req = e.request, url = new URL(req.url);
  if (req.method !== 'GET') return;
  const fonts = /^fonts\.(googleapis|gstatic)\.com$/.test(url.hostname);
  if (url.origin !== location.origin && !fonts) return;            // Google Sheet sync and WhatsApp: straight to the network
  if (req.mode === 'navigate') {
    // show the saved app at once, fetch the newest in the background, tell the page if it changed
    e.respondWith(caches.open(CACHE).then(async c => {
      const hit = await c.match('./');
      const net = fetch(req).then(async res => {
        if (res.ok) {
          const fresh = res.clone(), was = hit ? await hit.clone().text() : null;
          await c.put('./', res.clone());
          if (was !== null && was !== await fresh.text()) (await self.clients.matchAll()).forEach(cl => cl.postMessage({ type: 'updated' }));
        }
        return res;
      }).catch(() => hit);
      if (hit) { e.waitUntil(net); return hit; }
      return net;
    }));
    return;
  }
  e.respondWith(caches.open(CACHE).then(async c => {
    const hit = await c.match(req);
    const net = fetch(req).then(res => { if (res.ok || res.type === 'opaque') c.put(req, res.clone()); return res; }).catch(() => hit);
    return hit || net;
  }));
});
