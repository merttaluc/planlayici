// Planlayıcı — dosyaları cihaza kaydeder, sonra internetsiz çalışır.
var CACHE = 'planlayici-v1';
var FILES = ['./', 'index.html', 'stil.css', 'uygulama.js', 'manifest.webmanifest', 'ikon-180.png', 'ikon-192.png', 'ikon-512.png', 'ikon-maskable.png',
  'fontlar/Poppins-Light.ttf', 'fontlar/Poppins-Regular.ttf', 'fontlar/Poppins-Medium.ttf', 'fontlar/Poppins-SemiBold.ttf'];
self.addEventListener('install', function (e) {
  e.waitUntil(caches.open(CACHE).then(function (c) { return c.addAll(FILES); }).then(function () { return self.skipWaiting(); }));
});
self.addEventListener('activate', function (e) {
  e.waitUntil(caches.keys().then(function (keys) {
    return Promise.all(keys.filter(function (k) { return k.indexOf('planlayici-') === 0 && k !== CACHE; }).map(function (k) { return caches.delete(k); }));
  }).then(function () { return self.clients.claim(); }));
});
self.addEventListener('fetch', function (e) {
  if (e.request.method !== 'GET') return;
  var url = new URL(e.request.url);
  if (url.origin !== location.origin || /\.pdf$/.test(url.pathname)) return; // büyük PDF'ler önbelleğe alınmaz
  e.respondWith(caches.match(e.request, { ignoreSearch: true }).then(function (hit) {
    var net = fetch(e.request).then(function (res) {
      if (res && res.ok) { var copy = res.clone(); caches.open(CACHE).then(function (c) { c.put(e.request, copy); }); }
      return res;
    }).catch(function () { return hit || caches.match('index.html'); });
    return hit || net;
  }));
});
