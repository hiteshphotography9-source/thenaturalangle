// Lets the page open without internet. The page itself is always taken fresh from the network when there is one.
const C = 'tour-calculator-1';
self.addEventListener('install', () => self.skipWaiting());
self.addEventListener('activate', (e) => e.waitUntil(caches.keys().then((k) => Promise.all(k.filter((x) => x.startsWith('tour-calculator-') && x !== C).map((x) => caches.delete(x)))).then(() => self.clients.claim())));
self.addEventListener('fetch', (e) => {
  const r = e.request, u = new URL(r.url);
  if (r.method !== 'GET') return;
  const keep = (res) => { if (res.ok || res.type === 'opaque') { const c = res.clone(); e.waitUntil(caches.open(C).then((x) => x.put(r.mode === 'navigate' ? './' : r, c))); } return res; };
  if (r.mode === 'navigate') return e.respondWith(fetch(r).then(keep).catch(() => caches.match('./').then((m) => m || Response.error())));
  if (u.origin === location.origin || /(^|\.)(googleapis|gstatic)\.com$/.test(u.hostname) && u.hostname.startsWith('fonts.')) e.respondWith(caches.match(r).then((m) => m || fetch(r).then(keep)));
});
