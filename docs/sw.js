/* mychessprep's service worker: the app opens without a connection, and a second visit doesn't wait.

   - The page: from the network whenever it answers within a few seconds (so a new version shows on the next opening),
     otherwise the copy kept from the last visit. The copy is replaced only when the page has changed.
   - The engine's files never change under their names: kept the first time they are used.
   - The manifest and the pictures can change under theirs (the app's name did). The manifest comes from the network,
     and its kept copy only when there is none; a picture comes from its kept copy at once, with a fresh one fetched
     behind it for the next time.
   - The fonts and the accounts library come from other hosts under addresses that don't change either: kept, and
     looked up again in the background.
   - Everything else is left alone: accounts and progress (Supabase), games from chess.com and Lichess.
   - The first visit loads before this worker is there to see it, so the page then says what to keep (a message with
     a list): the page itself, taken from the browser's own cache, the engine's files, and what came from the other
     hosts. The app opens with no connection from the first visit on.

   - On the website a place in the app is a path (/drill, /unit/b-caro). Every such address is the one page: asked
     for at the site's root and kept once, so any of them opens with no connection too.

   Nothing here knows the site's address: it works under any domain and in any folder. Change V to drop every copy. */
const V = 'pb1', PAGES = V + '-pages', KEPT = V + '-kept';
const SCOPE = new URL(self.registration.scope).pathname;
const CDN = ['fonts.googleapis.com', 'fonts.gstatic.com', 'cdn.jsdelivr.net'];
const WAIT = 3500;      // how long the network has to answer before the kept page is shown
const REAL = /^(v1|engine|img)(\/|$)|\.[a-z0-9]+$/i;      // not a place in the app: a kept copy of the site, a folder of files, a file by its name

self.addEventListener('install', () => self.skipWaiting());
self.addEventListener('activate', e => e.waitUntil((async () => {
  for (const k of await caches.keys()) if (!k.startsWith(V + '-')) await caches.delete(k);
  await self.clients.claim();
})()));

const tag = r => r && (r.headers.get('etag') || r.headers.get('last-modified'));

// the page: the network first, the kept copy when it is slow or away
async function page(req){
  // a place in the app is a path on the website (/drill, /unit/b-caro): all of them are the one page at the site's root,
  // asked for and kept once. A real file or folder (v1/, 404.html) is its own page.
  const at = new URL(req.url), rest = at.pathname.slice(SCOPE.length), app = rest !== '' && !REAL.test(rest);
  const u = app ? new URL(SCOPE, at.origin) : at, key = u.origin + u.pathname, c = await caches.open(PAGES), hit = await c.match(key);
  const net = fetch(app ? key : req).then(res => {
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
// the kept copy at once, and a fresh one fetched behind it: what comes from another host, and this site's pictures
async function renew(req, own){
  const c = await caches.open(KEPT), hit = await c.match(req.url);
  const net = (own ? fetch(req) : fetch(req.url, {mode: 'cors', credentials: 'omit'})).then(res => { if (res.ok) c.put(req.url, res.clone()).catch(() => {}); return res; });
  if (!hit) return net;
  net.catch(() => {});
  return hit;
}
// the manifest: the network's, so a new name or icon is there at once; the kept copy with no connection
async function fresh(req){
  const c = await caches.open(KEPT);
  try {
    const res = await fetch(req);
    if (res.ok){ c.put(req.url, res.clone()).catch(() => {}); return res; }
    return (await c.match(req.url)) || res;
  } catch(err){
    const hit = await c.match(req.url); if (hit) return hit;
    throw err;
  }
}

const ENGINE = /\/engine\/[^/]+\.(js|wasm)$/, PICTURE = /\.(png|svg)$/, MANIFEST = /\.webmanifest$/;
const keepable = p => ENGINE.test(p) || PICTURE.test(p) || MANIFEST.test(p);
// the page's list of what loaded before this worker was in charge: each kept once, whatever fails left for next time
self.addEventListener('message', e => {
  const list = e.data && e.data.keep; if (!Array.isArray(list)) return;
  e.waitUntil((async () => {
    for (const raw of list.slice(0, 40)){
      try {
        const u = new URL(raw, self.registration.scope);
        if (u.origin === location.origin){
          if (!u.pathname.startsWith(SCOPE)) continue;
          if (keepable(u.pathname)){ await kept(new Request(u.href)); continue; }
          if (!(u.pathname.endsWith('/') || u.pathname.endsWith('.html'))) continue;
          const c = await caches.open(PAGES), key = u.origin + u.pathname; if (await c.match(key)) continue;
          const res = await fetch(new Request(key, {cache: 'force-cache'}));       // the copy the browser has just loaded, not a second download
          if (res.ok && res.type === 'basic') await c.put(key, res);
        } else if (CDN.includes(u.hostname)){
          const c = await caches.open(KEPT); if (await c.match(u.href)) continue;
          const res = await fetch(u.href, {mode: 'cors', credentials: 'omit'}); if (res.ok) await c.put(u.href, res);
        }
      } catch(err){}
    }
  })());
});

self.addEventListener('fetch', e => {
  const req = e.request; if (req.method !== 'GET') return;
  const u = new URL(req.url);
  if (u.origin === location.origin){
    if (!u.pathname.startsWith(SCOPE)) return;
    if (req.mode === 'navigate') return e.respondWith(page(req));
    if (ENGINE.test(u.pathname)) return e.respondWith(kept(req));
    if (MANIFEST.test(u.pathname)) return e.respondWith(fresh(req));
    if (PICTURE.test(u.pathname)) return e.respondWith(renew(req, true));
    return;
  }
  if (CDN.includes(u.hostname)) e.respondWith(renew(req));
});
