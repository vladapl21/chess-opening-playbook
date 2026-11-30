/* The Opening Playbook's service worker: the app opens without a connection, and a second visit doesn't wait.

   - The page: from the network whenever it answers within a few seconds (so a new version shows on the next opening),
     otherwise the copy kept from the last visit. The copy is replaced only when the page has changed.
   - The engine's files, the icons and the manifest never change under their names: kept the first time they are used.
   - The fonts and the accounts library come from other hosts under addresses that don't change either: kept, and
     looked up again in the background.
   - Everything else is left alone: accounts and progress (Supabase), games from chess.com and Lichess.

   Nothing here knows the site's address: it works under any domain and in any folder. Change V to drop every copy. */
const V = 'pb1', PAGES = V + '-pages', KEPT = V + '-kept';
const SCOPE = new URL(self.registration.scope).pathname;
const CDN = ['fonts.googleapis.com', 'fonts.gstatic.com', 'cdn.jsdelivr.net'];
const WAIT = 3500;      // how long the network has to answer before the kept page is shown

self.addEventListener('install', () => self.skipWaiting());
self.addEventListener('activate', e => e.waitUntil((async () => {
  for (const k of await caches.keys()) if (!k.startsWith(V + '-')) await caches.delete(k);
  await self.clients.claim();
})()));

const tag = r => r && (r.headers.get('etag') || r.headers.get('last-modified'));

// the page: the network first, the kept copy when it is slow or away
async function page(req){
  const u = new URL(req.url), key = u.origin + u.pathname, c = await caches.open(PAGES), hit = await c.match(key);
  const net = fetch(req).then(res => {
    if (res.ok && res.type === 'basic' && !(tag(res) && tag(res) === tag(hit))) c.put(key, res.clone()).catch(() => {});
    return res;
  });
  if (!hit) return net;
  let timer;
  const late = new Promise(done => { timer = setTimeout(() => done(hit), WAIT); });
  return Promise.race([net.then(res => res.ok ? res : hit, () => hit), late]).finally(() => clearTimeout(timer));
}
// a file that never changes under its name: kept once
async function kept(req){
  const c = await caches.open(KEPT), hit = await c.match(req.url);
  if (hit) return hit;
  const res = await fetch(req);
  if (res.ok) c.put(req.url, res.clone()).catch(() => {});
  return res;
}
// from another host: the kept copy at once, and a fresh one fetched behind it
async function cdn(req){
  const c = await caches.open(KEPT), hit = await c.match(req.url);
  const net = fetch(req.url, {mode: 'cors', credentials: 'omit'}).then(res => { if (res.ok) c.put(req.url, res.clone()).catch(() => {}); return res; });
  if (!hit) return net;
  net.catch(() => {});
  return hit;
}

self.addEventListener('fetch', e => {
  const req = e.request; if (req.method !== 'GET') return;
  const u = new URL(req.url);
  if (u.origin === location.origin){
    if (!u.pathname.startsWith(SCOPE)) return;
    if (req.mode === 'navigate') return e.respondWith(page(req));
    if (/\/engine\/[^/]+\.(js|wasm)$|\.(png|svg|webmanifest)$/.test(u.pathname)) return e.respondWith(kept(req));
    return;
  }
  if (CDN.includes(u.hostname)) e.respondWith(cdn(req));
});
