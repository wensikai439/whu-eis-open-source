// Cloudflare Pages Function: /api/file
// Edge-cached proxy for WHU-EIS course files & Release assets
// - Supports HTTP Range requests (206) for instant PDF.js page-by-page streaming
// - Sets Content-Disposition: attachment with UTF-8 filename for reliable mobile downloads
// - Strictly scoped to wensikai439/whu-eis-open-source

const OWNER = "wensikai439";
const REPO = "whu-eis-open-source";
const BRANCH = "main";
const RELEASE_TAG = "v1.0-large-files";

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
  ".m": "text/plain; charset=utf-8",
  ".v": "text/plain; charset=utf-8",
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

function encodePathSegments(p) {
  return p.split("/").map(encodeURIComponent).join("/");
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
  const relPath = url.searchParams.get("path");
  const releaseAsset = url.searchParams.get("release");
  const isDownload = url.searchParams.get("dl") === "1";
  const customName = url.searchParams.get("name");
  const rawRef = url.searchParams.get("ref") || "";
  const ref = /^[0-9a-f]{7,40}$/i.test(rawRef) ? rawRef : BRANCH;

  let upstreamUrl = "";
  let fileName = "file";

  if (relPath) {
    if (relPath.includes("..") || relPath.startsWith("/") || relPath.includes("\\")) {
      return new Response("Invalid path", { status: 400, headers: corsHeaders() });
    }
    upstreamUrl = `https://raw.githubusercontent.com/${OWNER}/${REPO}/${ref}/${encodePathSegments(relPath)}`;
    fileName = customName || relPath.split("/").pop() || "file";
  } else if (releaseAsset) {
    if (!/^[A-Za-z0-9._-]+$/.test(releaseAsset)) {
      return new Response("Invalid release asset", { status: 400, headers: corsHeaders() });
    }
    upstreamUrl = `https://github.com/${OWNER}/${REPO}/releases/download/${RELEASE_TAG}/${encodeURIComponent(releaseAsset)}`;
    fileName = customName || releaseAsset;
  } else {
    return new Response("Missing path or release parameter", { status: 400, headers: corsHeaders() });
  }

  const upstreamHeaders = new Headers();
  upstreamHeaders.set("User-Agent", "WHU-EIS-OpenCourseware-Edge/1.0");
  const rangeHeader = request.headers.get("Range");
  if (rangeHeader) {
    upstreamHeaders.set("Range", rangeHeader);
  }

  const isLiveMeta = relPath === "contributors.json";
  const isPinnedSha = /^[0-9a-f]{7,40}$/i.test(rawRef);
  const okTtl = isLiveMeta ? 60 : (isPinnedSha ? 31536000 : 86400);
  const fetchOpts = {
    method: request.method,
    headers: upstreamHeaders,
    redirect: "follow",
    cf: {
      cacheEverything: true,
      cacheTtlByStatus: { "200-299": okTtl, "400-499": 0, "500-599": 0 },
    },
  };

  let upstreamRes = null;
  try {
    upstreamRes = await fetch(upstreamUrl, fetchOpts);
  } catch {
    upstreamRes = null;
  }

  // Fallback to jsDelivr if raw.githubusercontent.com failed or returned 404/5xx
  if ((!upstreamRes || (!upstreamRes.ok && upstreamRes.status !== 206)) && relPath) {
    const jsdUrl = `https://cdn.jsdelivr.net/gh/${OWNER}/${REPO}@${ref}/${encodePathSegments(relPath)}`;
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
  const ext = getExt(fileName);
  const detectedMime = MIME_BY_EXT[ext] || upstreamRes.headers.get("Content-Type") || "application/octet-stream";

  outHeaders.set("Content-Type", isDownload ? "application/octet-stream" : detectedMime);
  outHeaders.set("Accept-Ranges", upstreamRes.headers.get("Accept-Ranges") || "bytes");
  outHeaders.set(
    "Cache-Control",
    isPinnedSha && !isLiveMeta
      ? `public, max-age=${okTtl}, s-maxage=${okTtl}, immutable`
      : `public, max-age=${okTtl}, s-maxage=${okTtl}`
  );

  for (const h of ["Content-Length", "Content-Range", "ETag", "Last-Modified"]) {
    const val = upstreamRes.headers.get(h);
    if (val) outHeaders.set(h, val);
  }

  const asciiFallback = sanitizeAsciiFallback(fileName);
  const utf8Encoded = encodeURIComponent(fileName).replace(/['()]/g, escape).replace(/\*/g, "%2A");
  if (isDownload) {
    outHeaders.set("Content-Disposition", `attachment; filename="${asciiFallback}"; filename*=UTF-8''${utf8Encoded}`);
  } else {
    outHeaders.set("Content-Disposition", `inline; filename="${asciiFallback}"; filename*=UTF-8''${utf8Encoded}`);
  }

  return new Response(request.method === "HEAD" ? null : upstreamRes.body, {
    status: upstreamRes.status,
    headers: outHeaders,
  });
}
