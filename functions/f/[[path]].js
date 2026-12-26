// Cloudflare Pages Function: /f/<ref>/<repo-path>
// Path-based immutable Edge CDN proxy for WHU-EIS course files:
// - Explicit Cloudflare POP Edge Cache (`caches.default`) for <15ms cache hits on pinned SHAs
// - Supports `?render=1` for `.html`/`.htm` interactive study notes (sandboxed CSP fullscreen view on mobile/desktop!)
// - Full HTTP 206 Range streaming for large PDFs
// - Automatic fallback to jsDelivr if raw.githubusercontent.com hiccups

const OWNER = "wensikai439";
const REPO = "whu-eis-open-source";

const MIME_BY_EXT = {
  ".pdf": "application/pdf",
  ".ppt": "application/vnd.ms-powerpoint",
  ".pptx": "application/vnd.openxmlformats-officedocument.presentationml.presentation",
  ".doc": "application/msword",
  ".docx": "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
  ".xls": "application/vnd.ms-excel",
  ".xlsx": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
  ".png": "image/png",
  ".jpg": "image/jpeg",
  ".jpeg": "image/jpeg",
  ".gif": "image/gif",
  ".webp": "image/webp",
  ".svg": "image/svg+xml",
  ".zip": "application/zip",
  ".rar": "application/vnd.rar",
  ".7z": "application/x-7z-compressed",
  ".mp4": "video/mp4",
  ".epub": "application/epub+zip",
  ".md": "text/plain; charset=utf-8",
  ".txt": "text/plain; charset=utf-8",
  ".c": "text/plain; charset=utf-8",
  ".cpp": "text/plain; charset=utf-8",
  ".h": "text/plain; charset=utf-8",
  ".py": "text/plain; charset=utf-8",
  ".ipynb": "application/json; charset=utf-8",
  ".m": "text/plain; charset=utf-8",
  ".v": "text/plain; charset=utf-8",
  ".ino": "text/plain; charset=utf-8",
  ".html": "text/plain; charset=utf-8",
  ".htm": "text/plain; charset=utf-8",
  ".json": "application/json; charset=utf-8",
};

function corsHeaders() {
  return {
    "Access-Control-Allow-Origin": "*",
    "Access-Control-Allow-Methods": "GET, HEAD, OPTIONS",
    "Access-Control-Allow-Headers": "Range, Content-Type",
    "Access-Control-Expose-Headers": "Content-Length, Content-Range, Accept-Ranges, Content-Disposition, Content-Type",
  };
}

function getExt(name) {
  const idx = name.lastIndexOf(".");
  return idx >= 0 ? name.slice(idx).toLowerCase() : "";
}

function sanitizeAsciiFallback(name) {
  const ext = getExt(name).replace(/[^a-z0-9.]/gi, "");
  const ascii = name
    .replace(/\.[^.]+$/, "")
    .replace(/[^A-Za-z0-9._-]+/g, "_")
    .replace(/^_+|_+$/g, "")
    .slice(0, 48);
  return (ascii || "whu-eis-file") + (ext || "");
}

export async function onRequest(context) {
  const { request } = context;

  if (request.method === "OPTIONS") {
    return new Response(null, { status: 204, headers: corsHeaders() });
  }
  if (request.method !== "GET" && request.method !== "HEAD") {
    return new Response("Method Not Allowed", { status: 405, headers: corsHeaders() });
  }

  const url = new URL(request.url);
  const rawTail = url.pathname.startsWith("/f/") ? url.pathname.slice(3) : "";
  const firstSlash = rawTail.indexOf("/");
  if (firstSlash <= 0) {
    return new Response("Invalid path", { status: 400, headers: corsHeaders() });
  }

  const rawRef = rawTail.slice(0, firstSlash);
  const encodedRest = rawTail.slice(firstSlash + 1);
  if (!encodedRest) {
    return new Response("Invalid path", { status: 400, headers: corsHeaders() });
  }

  const isPinnedSha = /^[0-9a-f]{7,40}$/i.test(rawRef);
  const ref = isPinnedSha ? rawRef : "main";

  let decodedRest = "";
  try {
    decodedRest = decodeURIComponent(encodedRest);
  } catch {
    return new Response("Malformed path encoding", { status: 400, headers: corsHeaders() });
  }
  if (decodedRest.includes("..") || decodedRest.startsWith("/") || decodedRest.includes("\\")) {
    return new Response("Invalid path", { status: 400, headers: corsHeaders() });
  }

  const cleanEncodedPath = decodedRest.split("/").map(encodeURIComponent).join("/");
  const fileName = decodedRest.split("/").pop() || "file";
  const ext = getExt(fileName);
  const renderHtml = url.searchParams.get("render") === "1" && (ext === ".html" || ext === ".htm");
  const rangeHeader = request.headers.get("Range");

  // 1. Explicit Cloudflare POP Edge Cache (`caches.default`) for instant <15ms cache hits on full GETs!
  const canUseEdgeCache = isPinnedSha && request.method === "GET" && !rangeHeader && !url.searchParams.has("probe");
  const edgeCache = typeof caches !== "undefined" ? caches.default : null;
  const cacheKeyUrl = new URL(url.origin + "/f/" + ref + "/" + cleanEncodedPath + (renderHtml ? "?render=1" : ""));
  const cacheKey = new Request(cacheKeyUrl.toString(), { method: "GET" });

  if (canUseEdgeCache && edgeCache) {
    try {
      const hit = await edgeCache.match(cacheKey);
      if (hit) return hit;
    } catch {}
  }

  const upstreamUrl = `https://raw.githubusercontent.com/${OWNER}/${REPO}/${ref}/${cleanEncodedPath}`;
  const upstreamHeaders = new Headers();
  upstreamHeaders.set("User-Agent", "WHU-EIS-OpenCourseware-Edge/3.0");
  if (rangeHeader) {
    upstreamHeaders.set("Range", rangeHeader);
  }

  const ttl = isPinnedSha ? 31536000 : 3600;
  const fetchOpts = {
    method: request.method,
    headers: upstreamHeaders,
    redirect: "follow",
    cf: {
      cacheEverything: true,
      cacheTtlByStatus: { "200-299": ttl, "400-499": 0, "500-599": 0 },
    },
  };

  let upstreamRes = null;
  try {
    upstreamRes = await fetch(upstreamUrl, fetchOpts);
  } catch {
    upstreamRes = null;
  }

  if (!upstreamRes || (!upstreamRes.ok && upstreamRes.status !== 206)) {
    const jsdUrl = `https://cdn.jsdelivr.net/gh/${OWNER}/${REPO}@${ref}/${cleanEncodedPath}`;
    try {
      const alt = await fetch(jsdUrl, fetchOpts);
      if (alt.ok || alt.status === 206) upstreamRes = alt;
    } catch {}
  }

  if (!upstreamRes) {
    return new Response("Upstream fetch error", {
      status: 502,
      headers: { ...corsHeaders(), "Cache-Control": "no-store" },
    });
  }
  if (!upstreamRes.ok && upstreamRes.status !== 206) {
    return new Response(`Upstream returned ${upstreamRes.status}`, {
      status: upstreamRes.status,
      headers: { ...corsHeaders(), "Cache-Control": "no-store" },
    });
  }

  const outHeaders = new Headers(corsHeaders());
  const detectedMime = renderHtml
    ? "text/html; charset=utf-8"
    : (MIME_BY_EXT[ext] || upstreamRes.headers.get("Content-Type") || "application/octet-stream");

  outHeaders.set("Content-Type", detectedMime);
  outHeaders.set("Accept-Ranges", upstreamRes.headers.get("Accept-Ranges") || "bytes");
  outHeaders.set(
    "Cache-Control",
    isPinnedSha ? "public, max-age=31536000, s-maxage=31536000, immutable" : "public, max-age=3600, s-maxage=3600"
  );

  if (renderHtml) {
    // Isolate standalone rendered HTML notes from parent origin cookies/storage while allowing interactive scripts & forms
    outHeaders.set(
      "Content-Security-Policy",
      "sandbox allow-scripts allow-forms allow-modals allow-popups allow-popups-to-escape-sandbox"
    );
  }

  for (const h of ["Content-Length", "Content-Range", "ETag", "Last-Modified"]) {
    const val = upstreamRes.headers.get(h);
    if (val) outHeaders.set(h, val);
  }

  if (!renderHtml) {
    const asciiFallback = sanitizeAsciiFallback(fileName);
    const utf8Encoded = encodeURIComponent(fileName).replace(/['()]/g, escape).replace(/\*/g, "%2A");
    outHeaders.set("Content-Disposition", `inline; filename="${asciiFallback}"; filename*=UTF-8''${utf8Encoded}`);
  }

  const response = new Response(request.method === "HEAD" ? null : upstreamRes.body, {
    status: upstreamRes.status,
    headers: outHeaders,
  });

  if (canUseEdgeCache && edgeCache && response.status === 200) {
    try {
      context.waitUntil(edgeCache.put(cacheKey, response.clone()));
    } catch {}
  }

  return response;
}
