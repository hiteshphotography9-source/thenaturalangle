/* TNA Studio Desk: always opens the newest version when online, the saved copy when offline. Sheet sync calls are never cached. */
const CACHE = 'tna-desk-v10';
const SHELL = ['manifest.webmanifest', 'icon-192.png', 'icon-512.png'];
self.addEventListener('install', e => { e.waitUntil(caches.open(CACHE).then(c => c.addAll(SHELL)).catch(() => {}).then(() => self.skipWaiting())); });
self.addEventListener('activate', e => {
  e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k !== CACHE).map(k => caches.delete(k))))
    .then(() => self.clients.claim())
    // pages still showing an older version reload themselves once, so nobody has to clear anything
    // (not awaited: the reload needs this worker active, so waiting for it here would freeze the page)
    .then(() => self.clients.matchAll({ type: 'window' })).then(cs => { cs.forEach(c => c.navigate(c.url).catch(() => {})); }));
});
self.addEventListener('fetch', e => {
  const req = e.request, url = new URL(req.url);
  if (req.method !== 'GET') return;
  const fonts = /^fonts\.(googleapis|gstatic)\.com$/.test(url.hostname);
  if (url.origin !== location.origin && !fonts) return;            // Google Sheet sync and WhatsApp: straight to the network
  if (req.mode === 'navigate') {
    // newest page from the network (skipping the browser's own cache); saved copy only when offline or very slow
    e.respondWith(caches.open(CACHE).then(async c => {
      const net = fetch(req.url, { cache: 'no-store', credentials: 'same-origin' }).then(res => { if (res.ok) c.put('./', res.clone()); return res; });
      const slow = new Promise(r => setTimeout(r, 6000)).then(() => c.match('./'));
      try { const res = await Promise.race([net, slow.then(h => h || net)]); return res || await net; }
      catch (err) { return (await c.match('./')) || Response.error(); }
    }));
    return;
  }
  e.respondWith(caches.open(CACHE).then(async c => {
    const hit = await c.match(req);
    const net = fetch(req).then(res => { if (res.ok || res.type === 'opaque') c.put(req, res.clone()); return res; }).catch(() => hit);
    return hit || net;
  }));
});
