// Aid-port service worker: opens the help page offline, and sends queued reports when the signal returns.
const CACHE = "aidport-v1", DB = "aidport-queue", STORE = "reports";

self.addEventListener("install", e => {
  e.waitUntil(caches.open(CACHE).then(c => c.add("/")).catch(() => {}).then(() => self.skipWaiting()));
});
self.addEventListener("activate", e => {
  e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k !== CACHE).map(k => caches.delete(k)))).then(() => self.clients.claim()));
});

function offlinePage() {
  return new Response('<!doctype html><meta name="viewport" content="width=device-width,initial-scale=1"><body style="background:#000;color:#fff;font-family:sans-serif;padding:24px"><h2>You are offline</h2><p>Call the helpline: <a style="color:#ff1f1f" href="tel:+919711077372">9711077372</a></p>', {headers: {"Content-Type": "text/html"}});
}
function cacheHome(res) {
  // keep only a clean copy of the home page (no flash messages, no "request received" card)
  res.clone().text().then(t => {
    if (!t.includes('class="msg') && !t.includes("Request received")) caches.open(CACHE).then(c => c.put("/", new Response(t, {headers: {"Content-Type": "text/html; charset=utf-8"}})));
  });
}
self.addEventListener("fetch", e => {
  const r = e.request, u = new URL(r.url);
  if (r.method !== "GET") return;
  if (r.mode === "navigate" && u.origin === location.origin) {
    e.respondWith(fetch(r).then(res => { if (res.ok && u.pathname === "/") cacheHome(res); return res; })
      .catch(() => caches.match("/").then(m => m || offlinePage())));
    return;
  }
  if (u.hostname === "fonts.googleapis.com" || u.hostname === "fonts.gstatic.com") {
    e.respondWith(caches.open(CACHE).then(c => c.match(r).then(hit => hit || fetch(r).then(res => { c.put(r, res.clone()); return res; }).catch(() => hit))));
  }
});

// ---- queued reports (IndexedDB shared with the page) ----
function idb() {
  return new Promise((res, rej) => {
    const q = indexedDB.open(DB, 1);
    q.onupgradeneeded = () => q.result.createObjectStore(STORE, {keyPath: "id", autoIncrement: true});
    q.onsuccess = () => res(q.result); q.onerror = () => rej(q.error);
  });
}
async function all() {
  const db = await idb();
  return new Promise((res, rej) => { const r = db.transaction(STORE).objectStore(STORE).getAll(); r.onsuccess = () => res(r.result); r.onerror = () => rej(r.error); });
}
async function del(id) {
  const db = await idb();
  return new Promise((res, rej) => { const r = db.transaction(STORE, "readwrite").objectStore(STORE).delete(id); r.onsuccess = () => res(); r.onerror = () => rej(r.error); });
}
async function flush() {
  let sent = 0;
  for (const it of await all()) {
    const r = await fetch("/api/report/", {method: "POST", headers: {"Content-Type": "application/json"}, body: JSON.stringify(it.data), credentials: "same-origin"});
    if (r.ok) { sent++; await del(it.id); }
    else if (r.status === 409 || r.status === 400) await del(it.id);   // duplicate or unfixable: drop
    else throw new Error("retry later");
  }
  if (sent) (await self.clients.matchAll()).forEach(c => c.postMessage({type: "queue-flushed"}));
}
self.addEventListener("sync", e => { if (e.tag === "send-report") e.waitUntil(flush()); });
