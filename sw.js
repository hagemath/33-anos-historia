/* =============================================================
   sw.js — cache simples para uso offline (site 100% estático)
   ============================================================= */
const CACHE = 'historia-humana-v1';
const ASSETS = [
  './',
  'index.html','linha.html','mapa.html','relogio.html','dados.html','futuro.html','quiz.html','sobre.html',
  'assets/css/style.css','assets/js/dados.js','assets/js/common.js',
  'assets/img/favicon.svg','assets/img/capa.jpg','assets/img/mundo.svg',
  'assets/img/era-paleo-min.jpg','assets/img/era-neo-min.jpg','assets/img/era-antiga-min.jpg',
  'assets/img/era-media-min.jpg','assets/img/era-moderna-min.jpg','assets/img/era-contemp-min.jpg',
  'manifest.json'
];

self.addEventListener('install', e => {
  e.waitUntil(
    caches.open(CACHE).then(c => c.addAll(ASSETS)).then(() => self.skipWaiting())
  );
});

self.addEventListener('activate', e => {
  e.waitUntil(
    caches.keys()
      .then(keys => Promise.all(keys.filter(k => k !== CACHE).map(k => caches.delete(k))))
      .then(() => self.clients.claim())
  );
});

self.addEventListener('fetch', e => {
  if (e.request.method !== 'GET') return;
  const url = new URL(e.request.url);
  if (url.origin !== location.origin) return;

  e.respondWith(
    caches.match(e.request).then(cached => {
      const network = fetch(e.request).then(res => {
        if (res && res.ok) {
          const copy = res.clone(); // clonar já, antes de qualquer espera assíncrona
          caches.open(CACHE).then(c => c.put(e.request, copy));
        }
        return res;
      }).catch(() => cached);
      return cached || network;
    })
  );
});
