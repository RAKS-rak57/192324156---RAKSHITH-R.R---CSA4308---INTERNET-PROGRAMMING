const CACHE = 'notes-v1';
const SHELL = ['./', 'index.html', 'offline.html', 'style.css', 'app.js', 'data.json',
  'manifest.webmanifest', 'icons/icon-192.png', 'icons/icon-512.png'];

self.addEventListener('install', e => {
  e.waitUntil(caches.open(CACHE).then(c => c.addAll(SHELL)).then(() => self.skipWaiting()));
});

self.addEventListener('activate', e => {
  e.waitUntil(caches.keys()
    .then(keys => Promise.all(keys.filter(k => k !== CACHE).map(k => caches.delete(k))))
    .then(() => self.clients.claim()));
});

async function save(req, res) {
  if (res.ok) await (await caches.open(CACHE)).put(req, res.clone());
  return res;
}
const cacheFirst = async req => (await caches.match(req)) || save(req, await fetch(req));
const networkFirst = async req => {
  try { return await save(req, await fetch(req)); }
  catch { return (await caches.match(req)) || caches.match('offline.html'); }
};
const staleWhileRevalidate = async (e, req) => {
  const cached = await caches.match(req);
  const fresh = fetch(req).then(res => save(req, res));
  if (cached) { e.waitUntil(fresh.catch(() => {})); return cached; }
  return fresh;
};

self.addEventListener('fetch', e => {
  const req = e.request;
  if (req.method !== 'GET' || new URL(req.url).origin !== location.origin) return;
  if (req.mode === 'navigate') e.respondWith(networkFirst(req));           // pages
  else if (req.url.endsWith('data.json')) e.respondWith(staleWhileRevalidate(e, req)); // data
  else e.respondWith(cacheFirst(req));                                     // static files
});

self.addEventListener('push', e => {
  const data = e.data ? e.data.json() : { title: 'Campus Notes', body: 'New update' };
  e.waitUntil(self.registration.showNotification(data.title, { body: data.body, icon: 'icons/icon-192.png' }));
});

self.addEventListener('notificationclick', e => {
  e.notification.close();
  e.waitUntil(self.clients.openWindow('index.html'));
});
