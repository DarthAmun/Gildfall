/* Lets the installed game start without internet. .github/build.py fills in FILES when the site is published.
   The page itself always comes from the internet when there is some, so nobody gets stuck on an old version.
   Everything else is kept under its fingerprint, so a changed picture is loaded again and an unchanged one never is. */
const FILES = {/*FILES*/};
const CACHE = 'guildfall', PAGE = new URL('./', location).href, at = p => new URL(p, PAGE).href, marked = p => at(p) + '?h=' + FILES[p];
const CORE = Object.keys(FILES).filter(p => !p.startsWith('art/') || /^art\/(parchment|peaks|oath|yard|kitchen)\.webp$/.test(p));

async function file(p) {
  const c = await caches.open(CACHE), had = await c.match(marked(p));
  if (had) return had;
  const r = await fetch(marked(p));
  if (r.ok) await c.put(marked(p), r.clone()).catch(() => {}); // a full disk must not hide the picture
  return r;
}
async function fresh() {
  const r = await fetch(PAGE, { cache: 'no-cache' });
  if (!r.ok) throw Error(r.status);
  const c = await caches.open(CACHE);
  await c.put(PAGE, r.clone()).catch(() => {});
  return r;
}
async function page(loading) {
  const old = await (await caches.open(CACHE)).match(PAGE);
  if (!old) return loading;
  const late = new Promise(ok => setTimeout(ok, 5000, old)); // a very slow connection counts as none
  return Promise.race([loading.catch(() => old), late]);
}

self.addEventListener('install', e => { self.skipWaiting(); e.waitUntil(Promise.all([fresh(), ...CORE.map(file)])) });
self.addEventListener('activate', e => e.waitUntil((async () => {
  const c = await caches.open(CACHE), keep = new Set([PAGE, ...Object.keys(FILES).map(marked)]);
  for (const k of await c.keys()) if (!keep.has(k.url)) await c.delete(k);
  await self.clients.claim();
})()));
self.addEventListener('fetch', e => {
  const u = new URL(e.request.url);
  if (e.request.method !== 'GET' || !u.href.startsWith(PAGE)) return;
  const p = decodeURIComponent(u.pathname.slice(new URL(PAGE).pathname.length));
  if (p === '' || p === 'index.html') { const l = fresh(); e.waitUntil(l.catch(() => {})); e.respondWith(e.request.mode === 'navigate' ? page(l) : l) }
  else if (Object.hasOwn(FILES, p)) e.respondWith(file(p));
});
// the page asks which files are still missing, and then loads them through file()
self.addEventListener('message', e => {
  if (e.data === 'missing') e.waitUntil((async () => {
    const have = new Set((await (await caches.open(CACHE)).keys()).map(k => k.url));
    e.ports[0].postMessage(Object.keys(FILES).filter(p => !have.has(marked(p))));
  })());
});
