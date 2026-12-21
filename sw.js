// アイプリQR：電波がなくても開けるように、画面と道具をスマホに保存しておく
const SHELL = 'aipri-shell-v6';
// 33a 絵の保存先の名前をかえた：前の aipri-img-v2（最大 3000 まい・300MB くらい）は activate で消える
const IMGS = 'aipri-img-v3';
const SHELL_FILES = ['./', './index.html', './manifest.webmanifest', './icon-180.png', './icon-192.png', './icon-512.png',
  'https://cdn.jsdelivr.net/npm/jsqr@1.4.0/dist/jsQR.js', 'https://cdn.jsdelivr.net/npm/qrcode-generator@1.4.4/qrcode.js'];
// 33a スマホの容量をつかいすぎていた（3000 まい＝300MB くらい）。一覧の小さい絵はデータに入っているので、ためる絵は 200 まい（20MB くらい）まで
const IMG_MAX = 200;

self.addEventListener('install', e => {
  e.waitUntil(caches.open(SHELL).then(c => Promise.all(SHELL_FILES.map(u =>
    fetch(u, { mode: u.startsWith('http') ? 'no-cors' : 'same-origin' }).then(r => c.put(u, r)).catch(() => {})))).then(() => self.skipWaiting()));
});
self.addEventListener('activate', e => {
  e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k !== SHELL && k !== IMGS).map(k => caches.delete(k)))).then(() => self.clients.claim()));
});

// すぐ出して、うしろで新しいものに入れかえる（次に開いたときに新しくなる）
function staleWhileRevalidate(req, cacheName, key) {
  return caches.open(cacheName).then(c => c.match(key || req).then(hit => {
    const net = fetch(req, { cache: 'no-cache' }).then(r => { if (r && (r.ok || r.type === 'opaque')) c.put(key || req, r.clone()); return r; }).catch(() => hit);
    return hit || net;
  }));
}
function networkFirst(req, key, ms) {
  return caches.open(SHELL).then(c => new Promise(resolve => {
    let done = false;
    const fallback = () => c.match(key).then(hit => { if (!done) { done = true; resolve(hit || fetch(req)); } });
    const t = setTimeout(fallback, ms);
    fetch(req, { cache: 'no-store' }).then(r => {
      if (r && r.ok) c.put(key, r.clone());
      if (!done) { done = true; clearTimeout(t); resolve(r); }
    }).catch(() => { clearTimeout(t); fallback(); });
  }));
}
let trimTimer = null;
function trimImages() {
  clearTimeout(trimTimer);
  trimTimer = setTimeout(() => caches.open(IMGS).then(c => c.keys().then(ks => {
    if (ks.length > IMG_MAX) return Promise.all(ks.slice(0, ks.length - IMG_MAX).map(k => c.delete(k)));
  })), 5000);
}

self.addEventListener('fetch', e => {
  const req = e.request;
  if (req.method !== 'GET') return;
  const url = new URL(req.url);
  // GAS の API はさわらない
  if (/script\.google(usercontent)?\.com$/.test(url.hostname)) return;
  // 画面そのものは、まず新しいものを取りにいく（3秒で来なければ、保存しておいた画面を出す）。電波がなくても開ける
  if (req.mode === 'navigate') { e.respondWith(networkFirst(req, './index.html', 3000)); return; }
  if (url.origin === location.origin || /cdn\.jsdelivr\.net|fonts\.(googleapis|gstatic)\.com/.test(url.hostname)) {
    e.respondWith(staleWhileRevalidate(req, SHELL)); return;
  }
  if (req.destination === 'image') {
    // 絵：保存してあればそれを出し、うらで取りなおす（中身の見えない opaque の応答がこわれていても、つぎは直る）
    e.respondWith(caches.open(IMGS).then(c => c.match(req).then(hit => {
      const net = fetch(req).then(r => {
        if (r && (r.ok || r.type === 'opaque')) { c.put(req, r.clone()); trimImages(); }
        return r;
      });
      if (hit) { e.waitUntil(net.catch(() => {})); return hit; }
      return net.catch(() => Response.error());
    })));
  }
});
