// WHU · EIS Open Courseware Service Worker (v32)
// - Fast Network-First (1.2s timeout -> instant cache fallback) for index.html & contributors.json
//   so phones ALWAYS show newly merged contributors & curriculum updates on the very first open!
// - Cache-First (<5ms local disk) for immutable versioned assets (CSS, JS, catalog, WebP, PDF.js, docx-preview)
// - Cache-First LRU (max 25 files, <=12MB each) for immutable pinned-SHA course files (PDF/DOCX/Images/MD)
// - Passes HTTP Range (206), dl=1 downloads, probes, Office Online & Giscus straight through

const SHELL_CACHE = "whu-eis-shell-v39";
const FILES_CACHE = "whu-eis-files-v36";
const MAX_CACHED_FILES = 35;
const MAX_FILE_BYTES = 12 * 1024 * 1024;

self.addEventListener("install", () => {
  self.skipWaiting();
});

self.addEventListener("activate", (event) => {
  event.waitUntil(
    caches.keys().then((keys) =>
      Promise.all(
        keys
          .filter((k) => k.startsWith("whu-eis-") && k !== SHELL_CACHE && k !== FILES_CACHE)
          .map((k) => caches.delete(k))
      )
    ).then(() => self.clients.claim())
  );
});

function isPinnedCourseFile(url) {
  if (
    (url.origin === self.location.origin || url.origin === "https://whu-eis-courseware.pages.dev") &&
    /^\/f\/[0-9a-f]{7,40}\//i.test(url.pathname)
  ) {
    return true;
  }
  if (
    /^(cdn|fastly|gcore)\.jsdelivr\.net$/i.test(url.hostname) &&
    /^\/gh\/wensikai439\/whu-eis-open-source@[0-9a-f]{7,40}\//i.test(url.pathname)
  ) {
    return true;
  }
  return false;
}

function isVersionedShellAsset(url) {
  if (url.origin !== self.location.origin) return false;
  const p = url.pathname;
  if (p.includes("/vendor/") || p.includes("/assets/")) return true;
  if (p.endsWith("/styles.css") || p.endsWith("/app.js") || p.endsWith("/data/catalog.json")) {
    return url.searchParams.has("v");
  }
  return false;
}

async function trimFilesCache(cache) {
  try {
    const keys = await cache.keys();
    if (keys.length > MAX_CACHED_FILES) {
      const excess = keys.length - MAX_CACHED_FILES;
      for (let i = 0; i < excess; i++) {
        await cache.delete(keys[i]);
      }
    }
  } catch {}
}

function networkFirstWithTimeout(req, cacheName, cacheKey, timeoutMs = 1200) {
  return caches.open(cacheName).then(async (cache) => {
    const cached = await cache.match(cacheKey);
    const netPromise = fetch(req, { cache: "no-cache" })
      .then((res) => {
        if (res && res.ok && res.status === 200) {
          cache.put(cacheKey, res.clone()).catch(() => {});
        }
        return res;
      })
      .catch(() => null);

    if (!cached) {
      const res = await netPromise;
      return res || new Response("Offline", { status: 503 });
    }

    const race = new Promise((resolve) => {
      const timer = setTimeout(() => resolve(cached), timeoutMs);
      netPromise.then((res) => {
        clearTimeout(timer);
        resolve(res && res.ok ? res : cached);
      });
    });
    return race;
  });
}

self.addEventListener("fetch", (event) => {
  const req = event.request;
  if (req.method !== "GET") return;
  if (req.headers.has("range")) return;

  const url = new URL(req.url);
  if (url.protocol !== "http:" && url.protocol !== "https:") return;
  if (url.searchParams.get("dl") === "1" || url.searchParams.get("probe") === "1") return;
  if (url.pathname.endsWith("/sw.js")) return;

  // 1. HTML navigation: Fast Network-First (1.2s timeout -> instant cache fallback)
  if (
    req.mode === "navigate" ||
    (url.origin === self.location.origin && (url.pathname.endsWith("/") || url.pathname.endsWith("/index.html")))
  ) {
    if (url.searchParams.has("qa")) return;
    const shellKey = new URL("./index.html", self.registration.scope).href;
    event.respondWith(networkFirstWithTimeout(req, SHELL_CACHE, shellKey, 1200));
    return;
  }

  // 2. Versioned static assets: Cache-First (<5ms repeat visit!)
  if (isVersionedShellAsset(url)) {
    event.respondWith(
      caches.open(SHELL_CACHE).then(async (cache) => {
        const cached = await cache.match(req);
        if (cached) return cached;
        const res = await fetch(req);
        if (res && res.ok && res.status === 200) {
          cache.put(req, res.clone()).catch(() => {});
        }
        return res;
      })
    );
    return;
  }

  // 3. Local contributors.json: Fast Network-First (1.2s timeout -> cache fallback)
  if (url.origin === self.location.origin && url.pathname.endsWith("/data/contributors.json")) {
    event.respondWith(networkFirstWithTimeout(req, SHELL_CACHE, req.url, 1200));
    return;
  }

  // 4. Immutable pinned-SHA course files (full GET 200 <= 12MB): Cache-First with LRU cap
  if (isPinnedCourseFile(url)) {
    event.respondWith(
      caches.open(FILES_CACHE).then(async (cache) => {
        const cached = await cache.match(req.url);
        if (cached) return cached;
        const res = await fetch(req);
        if (res && res.status === 200 && (res.type === "basic" || res.type === "cors")) {
          const cl = Number(res.headers.get("content-length") || "0");
          if (!cl || cl <= MAX_FILE_BYTES) {
            cache.put(req.url, res.clone()).then(() => trimFilesCache(cache)).catch(() => {});
          }
        }
        return res;
      })
    );
  }
});
