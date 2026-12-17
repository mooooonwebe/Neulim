/* 늘림. 서비스 워커
   앱 껍데기(HTML·아이콘·매니페스트·정책)만 캐시합니다.
   사용자가 입력한 재무 데이터는 localStorage와 Supabase 클라우드 백업에 있고, 여기로는 오지 않습니다.
   V0.20: 앱 껍데기 목록에 없는 같은 출처 요청(시세 조회 등)은 캐시하지 않고 네트워크로 보냅니다. */

const CACHE = 'neullim-v11';
const CORE = [
  './',
  './index.html',
  './manifest.json',
  './privacy.html',
  './icon-192.png',
  './icon-512.png',
  './apple-touch-icon.png'
];

self.addEventListener('install', (event) => {
  event.waitUntil(
    caches.open(CACHE)
      .then((cache) => cache.addAll(CORE))
      .then(() => self.skipWaiting())
  );
});

self.addEventListener('activate', (event) => {
  event.waitUntil(
    caches.keys()
      .then((keys) => Promise.all(keys.filter((k) => k !== CACHE).map((k) => caches.delete(k))))
      .then(() => self.clients.claim())
  );
});

self.addEventListener('fetch', (event) => {
  const req = event.request;
  if (req.method !== 'GET') return;

  const url = new URL(req.url);
  if (url.origin !== self.location.origin) return;
  const path = url.pathname.replace(/^\/Neulim\//, '/');
  const isShell = CORE.some((p) => path === new URL(p, self.registration.scope).pathname.replace(/^\/Neulim\//, ''));

  // 화면 이동은 네트워크 우선, 실패하면 캐시된 index.html
  if (req.mode === 'navigate') {
    event.respondWith(
      fetch(req)
        .then((res) => {
          const copy = res.clone();
          caches.open(CACHE).then((cache) => cache.put(req, copy)).catch(() => {});
          return res;
        })
        .catch(() =>
          caches.match(req).then((hit) => hit || caches.match('./index.html'))
        )
    );
    return;
  }

  // 앱 껍데기만 캐시 우선, 그 밖의 요청은 네트워크 그대로
  if (!isShell) return;
  event.respondWith(
    caches.match(req).then((hit) => {
      if (hit) return hit;
      return fetch(req).then((res) => {
        if (res && res.status === 200 && res.type === 'basic') {
          const copy = res.clone();
          caches.open(CACHE).then((cache) => cache.put(req, copy)).catch(() => {});
        }
        return res;
      });
    })
  );
});
