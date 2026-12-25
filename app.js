/* =========================================================
   WHU · EIS Open Courseware Frontend App (v7)
   - Full 4-year (8-semester) WHU-EIS curriculum
   - Cloudflare Edge /api/file acceleration + HTTP Range PDF streaming
   - True mobile download via Content-Disposition: attachment
   - Bundled local PDF.js + auto-fit mobile width
   - Per-course Giscus course & teacher review sections
   ========================================================= */

const GISCUS_CONFIG = {
  repo: "wensikai439/whu-eis-open-source",
  repoId: "R_kgDOWhZWhg",
  category: "General",
  categoryId: "DIC_kwDOWhZWhs4DOWWq",
};

// Always route downloads & previews through Cloudflare Pages Edge proxy (/api/file)
// When hosted on pages.dev -> same-origin /api/file; when on github.io -> cross-origin pages.dev/api/file
const EDGE_PROXY_ORIGIN =
  location.hostname.endsWith(".pages.dev")
    ? ""
    : location.hostname === "127.0.0.1" || location.hostname === "localhost"
      ? "https://whu-eis-courseware.pages.dev"
      : "https://whu-eis-courseware.pages.dev";

const CURRICULUM_YEARS = {
  "2024": { label: "2024级培养方案", ready: true, note: "" },
  "2025": { label: "2025级培养方案", ready: false, note: "当前暂以 2024 级课程目录展示；若 2025 级培养方案有增删或学期变动，欢迎点击「成为贡献者」提交更新！" },
  "2026": { label: "2026级培养方案", ready: false, note: "当前暂以 2024 级课程目录展示；欢迎 2026 级同学点击「成为贡献者」补充最新培养方案变动！" },
  "2023": { label: "2023级培养方案", ready: false, note: "当前暂以 2024 级课程目录展示；若 2023 级培养方案有差异，欢迎点击「成为贡献者」提交补充！" },
};

function encodePath(p) {
  return p.split("/").map(encodeURIComponent).join("/");
}

function escapeHtml(str) {
  return String(str)
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;");
}

function extractReleaseAssetName(releaseUrl) {
  try {
    return decodeURIComponent(releaseUrl.split("/").pop() || "");
  } catch {
    return releaseUrl.split("/").pop() || "";
  }
}

function getEdgeUrl(item, forceDownload = false) {
  const params = new URLSearchParams();
  if (item.r) {
    params.set("release", extractReleaseAssetName(item.r));
  } else {
    params.set("path", item.p);
  }
  const baseName = (item.n || "file").split("/").pop();
  params.set("name", baseName);
  if (forceDownload) params.set("dl", "1");
  return `${EDGE_PROXY_ORIGIN}/api/file?${params.toString()}`;
}

function getRawDirectUrl(item) {
  if (item.r) return item.r;
  return `https://raw.githubusercontent.com/${CATALOG.repo}/${CATALOG.branch}/${encodePath(item.p)}`;
}

function getJsDelivrUrl(item) {
  if (item.r || (item.s && item.s > 19.5)) return null;
  return `https://cdn.jsdelivr.net/gh/${CATALOG.repo}@${CATALOG.branch}/${encodePath(item.p)}`;
}

function getPreviewCandidates(item) {
  const list = [getEdgeUrl(item, false)];
  const jsd = getJsDelivrUrl(item);
  if (jsd) list.push(jsd);
  list.push(getRawDirectUrl(item));
  return [...new Set(list)];
}

function canPreview(item) {
  if (item.r) return false;
  return ["pdf", "ppt", "doc", "img", "code"].includes(item.k);
}

function kindLabel(k) {
  const map = {
    pdf: "PDF",
    ppt: "PPT",
    doc: "DOC",
    xls: "XLS",
    code: "CODE",
    img: "IMG",
    zip: "ZIP",
    other: "FILE",
  };
  return map[k] || "FILE";
}

// Toast helper
let toastTimer = null;
function showToast(msg) {
  const el = document.getElementById("toast");
  if (!el) return;
  el.textContent = msg;
  el.classList.remove("hidden");
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => el.classList.add("hidden"), 2400);
}

// Global State
let CATALOG = null;
let ALL_COURSES = [];
let ALL_FILES_FLAT = [];
let state = {
  mode: "home", // "home" | "course" | "guide" | "large" | "contribute"
  activeYear: localStorage.getItem("whu_eis_year") || "2024",
  activeSemId: "01-大一上",
  activeCourseId: null,
  activeBucket: "全部",
  localQuery: "",
  visibleLimit: 40,
};

// PDF.js Viewer State
let pdfState = {
  doc: null,
  page: 1,
  scale: 1.0,
  autoFitDone: false,
  continuous: false,
  currentItem: null,
  rendering: false,
  renderToken: 0,
};

if (window.pdfjsLib) {
  window.pdfjsLib.GlobalWorkerOptions.workerSrc = "./vendor/pdfjs/pdf.worker.min.js?v=7";
}

// ================= Initialization =================
async function init() {
  try {
    const res = await fetch("./data/catalog.json?v=7");
    CATALOG = await res.json();
  } catch {
    document.getElementById("mainStage").innerHTML = `
      <div class="bento-card empty-box">
        <h3>资料索引加载失败</h3>
        <p>请刷新页面重试。</p>
      </div>`;
    return;
  }

  CATALOG.semesters.forEach((sem) => {
    sem.courses.forEach((c) => {
      c.semId = sem.id;
      c.semLabel = sem.label;
      ALL_COURSES.push(c);
      c.files.forEach((f) => {
        ALL_FILES_FLAT.push({
          ...f,
          courseId: c.id,
          courseName: c.name,
          semId: sem.id,
          searchKey: `${c.name} ${f.b} ${f.n}`.toLowerCase(),
        });
      });
      c.large.forEach((f) => {
        ALL_FILES_FLAT.push({
          ...f,
          courseId: c.id,
          courseName: c.name,
          semId: sem.id,
          searchKey: `${c.name} 教材 大包 ${f.n}`.toLowerCase(),
        });
      });
    });
  });

  bindGlobalEvents();
  updateYearPickerUI();
  renderSidebar();
  handleHashRoute();
}

function updateYearPickerUI() {
  const lbl = document.getElementById("yearBtnLabel");
  if (lbl) lbl.textContent = `${state.activeYear}级`;
  document.querySelectorAll(".year-opt").forEach((opt) => {
    opt.classList.toggle("active", opt.dataset.year === state.activeYear);
  });
}

function closeYearMenu() {
  const menu = document.getElementById("yearMenu");
  const btn = document.getElementById("yearBtn");
  if (menu) menu.classList.add("hidden");
  if (btn) btn.setAttribute("aria-expanded", "false");
}

function updateTopNavActive() {
  const homeBtn = document.getElementById("homeNavBtn");
  const contribBtn = document.getElementById("contributeNavBtn");
  if (homeBtn) homeBtn.classList.toggle("active", state.mode === "home");
  if (contribBtn) contribBtn.classList.toggle("active", state.mode === "contribute");
}

function renderYearBannerHtml() {
  const info = CURRICULUM_YEARS[state.activeYear] || CURRICULUM_YEARS["2024"];
  if (info.ready) return "";
  return `
    <div class="year-banner">
      <span>📅 ${escapeHtml(info.label)}：${escapeHtml(info.note)}</span>
      <a href="#/contribute" class="act-btn act-download">去补充方案</a>
    </div>`;
}

// ================= Routing =================
function navigateHash(hash) {
  if (window.location.hash === hash) {
    handleHashRoute();
  } else {
    window.location.hash = hash;
  }
}

function handleHashRoute() {
  const raw = decodeURIComponent(window.location.hash || "#/");
  closeMobileSidebar();
  closeYearMenu();

  if (raw === "#/" || raw === "" || raw === "#") {
    state.mode = "home";
    state.activeCourseId = null;
    updateTopNavActive();
    renderSidebar();
    renderHome();
    window.scrollTo({ top: 0, behavior: "instant" });
    return;
  }
  if (raw === "#/contribute") {
    state.mode = "contribute";
    state.activeCourseId = null;
    updateTopNavActive();
    renderSidebar();
    renderContribute();
    window.scrollTo({ top: 0, behavior: "instant" });
    return;
  }
  if (raw === "#/guide") {
    state.mode = "guide";
    state.activeCourseId = null;
    updateTopNavActive();
    renderSidebar();
    renderGuide();
    window.scrollTo({ top: 0, behavior: "instant" });
    return;
  }
  if (raw === "#/large") {
    state.mode = "large";
    state.activeCourseId = null;
    updateTopNavActive();
    renderSidebar();
    renderLargeFiles();
    window.scrollTo({ top: 0, behavior: "instant" });
    return;
  }
  if (raw.startsWith("#/course/")) {
    const cid = raw.slice("#/course/".length);
    const course = ALL_COURSES.find((c) => c.id === cid);
    if (course) {
      state.mode = "course";
      state.activeSemId = course.semId;
      state.activeCourseId = course.id;
      state.activeBucket = "全部";
      state.localQuery = "";
      state.visibleLimit = 40;
      updateTopNavActive();
      renderSidebar();
      renderCourse(course);
      window.scrollTo({ top: 0, behavior: "instant" });
      return;
    }
  }
  state.mode = "home";
  updateTopNavActive();
  renderHome();
  window.scrollTo({ top: 0, behavior: "instant" });
}

// ================= Sidebar =================
function renderSidebar() {
  const tabsEl = document.getElementById("semesterTabs");
  tabsEl.innerHTML = CATALOG.semesters
    .map(
      (s) => `
      <button type="button" class="sem-tab ${s.id === state.activeSemId ? "active" : ""}" data-sem="${escapeHtml(s.id)}">
        ${escapeHtml(s.short)}
      </button>`
    )
    .join("");

  tabsEl.querySelectorAll(".sem-tab").forEach((btn) => {
    btn.addEventListener("click", () => {
      state.activeSemId = btn.dataset.sem;
      renderSidebar();
    });
  });

  const sem = CATALOG.semesters.find((s) => s.id === state.activeSemId) || CATALOG.semesters[0];
  const order = ["专必", "专选", "公必", "公选"];
  const navEl = document.getElementById("courseNav");

  navEl.innerHTML = order
    .map((cat) => {
      const list = sem.courses.filter((c) => c.cat === cat);
      if (!list.length) return "";
      const buttons = list
        .map((c) => {
          const hasData = c.files.length > 0 || c.large.length > 0;
          const active = state.mode === "course" && state.activeCourseId === c.id;
          return `
            <button type="button" class="course-btn ${active ? "active" : ""}" data-cid="${escapeHtml(c.id)}">
              <span>${escapeHtml(c.name)}</span>
              <span class="course-dot ${hasData ? "" : "empty"}" title="${hasData ? "已收录资料" : "待补充"}"></span>
            </button>`;
        })
        .join("");
      return `
        <div class="cat-group">
          <span class="cat-label cat-${cat}">${cat}</span>
          ${buttons}
        </div>`;
    })
    .join("");

  navEl.querySelectorAll(".course-btn").forEach((btn) => {
    btn.addEventListener("click", () => {
      navigateHash(`#/course/${encodeURIComponent(btn.dataset.cid)}`);
    });
  });
}

// ================= Home View =================
function renderHome() {
  const stage = document.getElementById("mainStage");
  const semCards = CATALOG.semesters
    .map((sem) => {
      const chips = sem.courses
        .map(
          (c) => `
          <button type="button" class="mini-course-chip cat-${c.cat}" data-cid="${escapeHtml(c.id)}">
            ${escapeHtml(c.name)}
          </button>`
        )
        .join("");
      return `
        <div class="sem-bento">
          <div class="sem-bento-title">
            <span>${escapeHtml(sem.label)}</span>
          </div>
          <div class="chip-wrap">${chips}</div>
        </div>`;
    })
    .join("");

  stage.innerHTML = `
    ${renderYearBannerHtml()}
    <section class="bento-card home-hero">
      <div class="hero-copy">
        <h1>WHU · EIS 开源共创</h1>
        <p>武汉大学电子信息学院本科课程共享资料站，依据培养方案覆盖大一至大四完整课程，支持全站秒搜、PDF 在线逐页阅览、高速下载以及按课程评价与讨论。</p>
        <div class="notice-pill">
          如有部分资料的作者可以联系到，我们将及时补充署名；若原作者不希望公开收录，请随时通过 GitHub Issue 联系移除。
        </div>
      </div>
      <div class="hero-visual">
        <img src="./assets/hero-banner.jpg" alt="WHU-EIS 开源共创封面" />
      </div>
    </section>

    <section class="bento-card">
      <div class="section-heading">
        <h2>✨ 课程直达</h2>
        <div class="chip-wrap">
          <span class="cat-label cat-专必">专必</span>
          <span class="cat-label cat-专选">专选</span>
          <span class="cat-label cat-公必">公必</span>
          <span class="cat-label cat-公选">公选</span>
        </div>
      </div>
      <div class="sem-grid">${semCards}</div>
    </section>
  `;

  stage.querySelectorAll(".mini-course-chip").forEach((btn) => {
    btn.addEventListener("click", () => {
      navigateHash(`#/course/${encodeURIComponent(btn.dataset.cid)}`);
    });
  });
}

// ================= Course View =================
function renderCourse(course) {
  const stage = document.getElementById("mainStage");
  const allItems = [...course.large, ...course.files];

  const buckets = ["全部", "课件", "真题", "笔记", "实验"];
  if (course.large.length > 0) buckets.push("大包");

  const availableBuckets = buckets.filter(
    (b) => b === "全部" || allItems.some((it) => it.b === b)
  );

  stage.innerHTML = `
    ${renderYearBannerHtml()}
    <section class="bento-card course-hero">
      <div class="course-hero-left">
        <h1>${escapeHtml(course.name)}</h1>
        <span class="big-tag cat-${course.cat}">${course.cat}</span>
        <span class="big-tag credit-tag">${escapeHtml(course.cr)} 学分</span>
      </div>
      <a href="#course-reviews" class="primary-btn" id="jumpReviewBtn">💬 课程与老师评价</a>
    </section>

    <section class="bento-card">
      <div class="filter-bar">
        <div id="bucketPills" class="bucket-pills">
          ${availableBuckets
            .map(
              (b) => `
              <button type="button" class="bucket-pill ${b === state.activeBucket ? "active" : ""}" data-b="${b}">
                ${b === "大包" ? "📦 教材大包" : b}
              </button>`
            )
            .join("")}
        </div>
        <input id="localFilter" class="local-filter" type="search" placeholder="筛选本课文件…" value="${escapeHtml(state.localQuery)}" />
      </div>
      <div id="courseFileList" class="file-list"></div>
      <div id="loadMoreWrap" class="load-more-wrap"></div>
    </section>

    <section id="course-reviews" class="bento-card giscus-card">
      <div class="section-heading">
        <h2>💬 课程与任课老师评价</h2>
        <a class="secondary-btn" href="https://github.com/${GISCUS_CONFIG.repo}/discussions" target="_blank" rel="noopener">前往 Discussions</a>
      </div>
      <div class="giscus-tip">
        欢迎用 GitHub 账号在这里客观分享 <b>${escapeHtml(course.name)}</b> 的学习重点、考核方式、给分特点与任课老师评价，帮学弟学妹少走弯路。
      </div>
      <div id="giscusMount"></div>
    </section>
  `;

  document.getElementById("jumpReviewBtn").addEventListener("click", (e) => {
    e.preventDefault();
    document.getElementById("course-reviews").scrollIntoView({ behavior: "smooth" });
  });

  document.getElementById("bucketPills").querySelectorAll(".bucket-pill").forEach((btn) => {
    btn.addEventListener("click", () => {
      state.activeBucket = btn.dataset.b;
      state.visibleLimit = 40;
      document.querySelectorAll(".bucket-pill").forEach((x) => x.classList.remove("active"));
      btn.classList.add("active");
      renderCourseFiles(course);
    });
  });

  document.getElementById("localFilter").addEventListener("input", (e) => {
    state.localQuery = e.target.value.trim().toLowerCase();
    state.visibleLimit = 40;
    renderCourseFiles(course);
  });

  renderCourseFiles(course);
  mountGiscus(course.id);
}

function renderCourseFiles(course) {
  const listEl = document.getElementById("courseFileList");
  const moreEl = document.getElementById("loadMoreWrap");
  let items = [...course.files, ...course.large];

  if (state.activeBucket !== "全部") {
    items = items.filter((it) => it.b === state.activeBucket);
  }
  if (state.localQuery) {
    items = items.filter((it) => it.n.toLowerCase().includes(state.localQuery));
  }

  if (!items.length) {
    listEl.innerHTML = `
      <div class="empty-box">
        <h3>这里暂时还是空的 🪴</h3>
        <p>欢迎修读过这门课的同学通过 GitHub PR 补充课件、真题、笔记或实验资料！</p>
        <a class="primary-btn" href="#/contribute">✨ 成为贡献者</a>
      </div>`;
    moreEl.innerHTML = "";
    return;
  }

  const slice = items.slice(0, state.visibleLimit);
  listEl.innerHTML = slice.map((it, i) => buildFileRowHtml(it, i)).join("");

  listEl.querySelectorAll(".act-preview").forEach((btn) => {
    btn.addEventListener("click", () => {
      openViewer(slice[Number(btn.dataset.idx)]);
    });
  });

  listEl.querySelectorAll(".act-download").forEach((a) => {
    a.addEventListener("click", () => {
      showToast("正在通过加速通道开始下载…");
    });
  });

  if (items.length > state.visibleLimit) {
    moreEl.innerHTML = `<button type="button" id="loadMoreBtn" class="secondary-btn">展开更多资料（还有 ${items.length - state.visibleLimit} 项）</button>`;
    document.getElementById("loadMoreBtn").addEventListener("click", () => {
      state.visibleLimit += 60;
      renderCourseFiles(course);
    });
  } else {
    moreEl.innerHTML = "";
  }
}

function buildFileRowHtml(it, idx) {
  const dlUrl = getEdgeUrl(it, true);
  const previewBtn = canPreview(it)
    ? `<button type="button" class="act-btn act-preview" data-idx="${idx}">👁️ 预览</button>`
    : "";
  const bucketTag = `<span class="bucket-mini ${it.r ? "is-large" : ""}">${it.r ? "教材大包" : escapeHtml(it.b)}</span>`;

  return `
    <div class="file-row">
      <div class="file-left">
        <span class="kind-badge k-${it.k}">${kindLabel(it.k)}</span>
        ${bucketTag}
        <span class="file-title">${escapeHtml(it.n)}</span>
      </div>
      <div class="file-actions">
        ${previewBtn}
        <a class="act-btn act-download" href="${escapeHtml(dlUrl)}">⬇ 下载</a>
      </div>
    </div>`;
}

// ================= Contribute, Guide & Large Files Views =================
function renderContribute() {
  const stage = document.getElementById("mainStage");
  stage.innerHTML = `
    <section class="bento-card course-hero">
      <div class="course-hero-left">
        <h1>✨ 成为贡献者</h1>
        <span class="big-tag cat-公选">欢迎共建</span>
      </div>
      <a class="primary-btn" href="https://github.com/${CATALOG.repo}/pulls" target="_blank" rel="noopener">直接提交 PR</a>
    </section>

    <section class="bento-card">
      <div class="section-heading">
        <h2>三种参与方式</h2>
      </div>
      <div class="contrib-grid">
        <div class="contrib-step">
          <span class="cat-label cat-专必">01 · 补充资料</span>
          <h3>上传课件、真题或笔记</h3>
        </div>
        <div class="contrib-step">
          <span class="cat-label cat-专选">02 · 适配新年份</span>
          <h3>同步最新培养方案变动</h3>
        </div>
        <div class="contrib-step">
          <span class="cat-label cat-公必">03 · 认领署名</span>
          <h3>联系原作者补充署名</h3>
        </div>
      </div>
      <div class="contrib-contact">
        📬 如有兴趣参与共建、补充资料或认领署名，欢迎直接提交 Issue 联系作者邮箱。
      </div>
      <div class="contrib-actions">
        <a class="primary-btn" href="https://github.com/${CATALOG.repo}/issues/new" target="_blank" rel="noopener">📝 提交 Issue 联系作者</a>
        <a class="secondary-btn" href="https://github.com/${CATALOG.repo}/blob/main/CONTRIBUTING.md" target="_blank" rel="noopener">📖 查看贡献规范</a>
        <a class="act-btn act-preview" href="#/">返回首页</a>
      </div>
    </section>

    <section class="bento-card">
      <div class="section-heading">
        <h2>💖 贡献者致谢墙</h2>
      </div>
      <div class="empty-box">
        <h3>虚位以待，欢迎成为首批贡献者</h3>
        <p>提交资料或认领署名后，你的头像与主页链接将展示在这里和 GitHub 首页致谢区。</p>
      </div>
    </section>
  `;
}

function renderGuide() {
  const stage = document.getElementById("mainStage");
  const items = CATALOG.guide || [];
  stage.innerHTML = `
    <section class="bento-card course-hero">
      <div class="course-hero-left">
        <h1>📘 培养方案与通用模板</h1>
        <span class="big-tag cat-公必">全院通用</span>
      </div>
    </section>
    <section class="bento-card">
      <div id="guideList" class="file-list">
        ${items.map((it, i) => buildFileRowHtml(it, i)).join("")}
      </div>
    </section>
  `;
  document.getElementById("guideList").querySelectorAll(".act-preview").forEach((btn) => {
    btn.addEventListener("click", () => openViewer(items[Number(btn.dataset.idx)]));
  });
  document.getElementById("guideList").querySelectorAll(".act-download").forEach((a) => {
    a.addEventListener("click", () => showToast("正在通过加速通道开始下载…"));
  });
}

function renderLargeFiles() {
  const stage = document.getElementById("mainStage");
  const allLarge = [];
  ALL_COURSES.forEach((c) => {
    c.large.forEach((f) => allLarge.push({ ...f, courseName: c.name }));
  });
  stage.innerHTML = `
    <section class="bento-card course-hero">
      <div class="course-hero-left">
        <h1>📦 超大教材与合集直链</h1>
        <span class="big-tag cat-专选">边缘加速下载</span>
      </div>
      <a class="secondary-btn" href="https://github.com/${CATALOG.repo}/releases/tag/${CATALOG.releaseTag}" target="_blank" rel="noopener">打开 Release 页</a>
    </section>
    <section class="bento-card">
      <div id="largeList" class="file-list">
        ${allLarge
          .map(
            (it) => `
          <div class="file-row">
            <div class="file-left">
              <span class="kind-badge k-${it.k}">${kindLabel(it.k)}</span>
              <span class="bucket-mini is-large">${escapeHtml(it.courseName)}</span>
              <span class="file-title">${escapeHtml(it.n)}</span>
            </div>
            <div class="file-actions">
              <a class="act-btn act-download" href="${escapeHtml(getEdgeUrl(it, true))}">⬇ 极速下载</a>
            </div>
          </div>`
          )
          .join("")}
      </div>
    </section>
  `;
  document.getElementById("largeList").querySelectorAll(".act-download").forEach((a) => {
    a.addEventListener("click", () => showToast("正在通过加速通道开始下载…"));
  });
}

// ================= Giscus Dynamic Mount =================
function mountGiscus(term) {
  const mount = document.getElementById("giscusMount");
  if (!mount) return;
  mount.innerHTML = "";
  const s = document.createElement("script");
  s.src = "https://giscus.app/client.js";
  s.async = true;
  s.crossOrigin = "anonymous";
  s.setAttribute("data-repo", GISCUS_CONFIG.repo);
  s.setAttribute("data-repo-id", GISCUS_CONFIG.repoId);
  s.setAttribute("data-category", GISCUS_CONFIG.category);
  s.setAttribute("data-category-id", GISCUS_CONFIG.categoryId);
  s.setAttribute("data-mapping", "specific");
  s.setAttribute("data-term", term);
  s.setAttribute("data-strict", "0");
  s.setAttribute("data-reactions-enabled", "1");
  s.setAttribute("data-emit-metadata", "0");
  s.setAttribute("data-input-position", "top");
  s.setAttribute("data-theme", "light");
  s.setAttribute("data-lang", "zh-CN");
  mount.appendChild(s);
}

// ================= Global Search =================
function handleGlobalSearch(q) {
  const dd = document.getElementById("searchDropdown");
  const kw = q.trim().toLowerCase();
  if (!kw) {
    dd.classList.add("hidden");
    return;
  }

  const tokens = kw.split(/\s+/).filter(Boolean);
  const matchAll = (text) => tokens.every((t) => text.includes(t));

  const matchedCourses = ALL_COURSES.filter((c) =>
    matchAll(`${c.name} ${c.cat} ${c.semLabel}`.toLowerCase())
  ).slice(0, 8);

  const matchedFiles = ALL_FILES_FLAT.filter((f) => matchAll(f.searchKey)).slice(0, 20);

  if (!matchedCourses.length && !matchedFiles.length) {
    dd.innerHTML = `<div class="empty-box" style="padding:18px;"><h3>没找到匹配内容</h3><p>换个关键词试试，比如“信号”“2024”“模电”。</p></div>`;
    dd.classList.remove("hidden");
    return;
  }

  let html = "";
  if (matchedCourses.length) {
    html += `<span class="sr-group-title">课程</span>`;
    html += matchedCourses
      .map(
        (c) => `
        <button type="button" class="sr-item" data-type="course" data-cid="${escapeHtml(c.id)}">
          <span class="sr-name">📚 ${escapeHtml(c.name)}</span>
          <span class="sr-course-pill cat-${c.cat}">${c.cat} · ${escapeHtml(c.semLabel)}</span>
        </button>`
      )
      .join("");
  }

  if (matchedFiles.length) {
    html += `<span class="sr-group-title">资料文件</span>`;
    html += matchedFiles
      .map(
        (f, i) => `
        <button type="button" class="sr-item" data-type="file" data-fidx="${i}">
          <span class="sr-name">${kindLabel(f.k)} · ${escapeHtml(f.n)}</span>
          <span class="sr-course-pill">${escapeHtml(f.courseName)}</span>
        </button>`
      )
      .join("");
  }

  dd.innerHTML = html;
  dd.classList.remove("hidden");

  dd.querySelectorAll(".sr-item").forEach((btn) => {
    btn.addEventListener("click", () => {
      dd.classList.add("hidden");
      document.getElementById("globalSearch").value = "";
      if (btn.dataset.type === "course") {
        navigateHash(`#/course/${encodeURIComponent(btn.dataset.cid)}`);
      } else {
        const fileItem = matchedFiles[Number(btn.dataset.fidx)];
        navigateHash(`#/course/${encodeURIComponent(fileItem.courseId)}`);
        if (canPreview(fileItem)) {
          openViewer(fileItem);
        } else {
          showToast("正在通过加速通道开始下载…");
          window.location.href = getEdgeUrl(fileItem, true);
        }
      }
    });
  });
}

// ================= Inline Document & PDF.js Viewer =================
async function openViewer(item) {
  pdfState.currentItem = item;
  pdfState.doc = null;
  pdfState.page = 1;
  pdfState.scale = 1.0;
  pdfState.autoFitDone = false;
  pdfState.continuous = false;

  const modal = document.getElementById("viewerModal");
  const titleEl = document.getElementById("viewerTitle");
  const badgeEl = document.getElementById("viewerKindBadge");
  const dlBtn = document.getElementById("viewerDownloadBtn");
  const pdfCtrl = document.getElementById("pdfControls");
  const body = document.getElementById("viewerBody");

  const dlUrl = getEdgeUrl(item, true);
  const inlineUrl = getEdgeUrl(item, false);

  titleEl.textContent = item.n;
  badgeEl.textContent = kindLabel(item.k);
  badgeEl.className = `kind-badge k-${item.k}`;
  dlBtn.href = dlUrl;
  modal.classList.remove("hidden");
  document.body.style.overflow = "hidden";

  if (item.k === "pdf") {
    pdfCtrl.classList.remove("hidden");
    document.getElementById("pdfModeBtn").classList.remove("active");
    await loadPdfDocument(item);
  } else if (item.k === "ppt" || item.k === "doc") {
    pdfCtrl.classList.add("hidden");
    const officeSrc = `https://view.officeapps.live.com/op/embed.aspx?src=${encodeURIComponent(getRawDirectUrl(item))}`;
    body.innerHTML = `<iframe class="viewer-iframe" src="${officeSrc}" title="${escapeHtml(item.n)}"></iframe>`;
  } else if (item.k === "img") {
    pdfCtrl.classList.add("hidden");
    body.innerHTML = `<img class="viewer-img" src="${escapeHtml(inlineUrl)}" alt="${escapeHtml(item.n)}" />`;
  } else if (item.k === "code") {
    pdfCtrl.classList.add("hidden");
    body.innerHTML = `<div class="viewer-status"><h3>正在加载内容…</h3></div>`;
    let loadedText = null;
    for (const cand of getPreviewCandidates(item)) {
      try {
        const resp = await fetch(cand);
        if (resp.ok) {
          loadedText = await resp.text();
          break;
        }
      } catch {}
    }
    if (loadedText !== null) {
      body.innerHTML = `<pre class="code-viewer"><code>${escapeHtml(loadedText)}</code></pre>`;
    } else {
      body.innerHTML = `
        <div class="viewer-status">
          <h3>在线预览加载受阻</h3>
          <p>请直接下载原文件查看。</p>
          <a class="primary-btn" href="${escapeHtml(dlUrl)}">直接下载原件</a>
        </div>`;
    }
  }
}

async function loadPdfDocument(item) {
  const body = document.getElementById("viewerBody");
  body.innerHTML = `<div class="viewer-status"><h3>正在加速加载 PDF…</h3><p>支持按页流式加载与自动适配屏宽</p></div>`;

  if (!window.pdfjsLib) {
    body.innerHTML = `
      <div class="viewer-status">
        <h3>PDF 引擎加载中</h3>
        <p>请直接下载原件阅读。</p>
        <a class="primary-btn" href="${escapeHtml(getEdgeUrl(item, true))}">下载原件</a>
      </div>`;
    return;
  }

  const candidates = getPreviewCandidates(item);
  let loaded = false;
  for (const candUrl of candidates) {
    try {
      const loadingTask = window.pdfjsLib.getDocument({
        url: candUrl,
        cMapUrl: "./vendor/pdfjs/cmaps/",
        cMapPacked: true,
        rangeChunkSize: 262144, // 256KB chunks for fast first-page Range streaming
        disableAutoFetch: true,
        disableStream: false,
      });
      pdfState.doc = await loadingTask.promise;
      loaded = true;
      break;
    } catch {
      // Automatically try next fast candidate
    }
  }

  if (loaded && pdfState.doc) {
    // Auto-calculate crisp fit-to-width scale for phone or desktop
    const firstPage = await pdfState.doc.getPage(1);
    const baseVp = firstPage.getViewport({ scale: 1.0 });
    const availW = Math.max(280, (body.clientWidth || window.innerWidth) - 24);
    const fitScale = Math.min(1.45, Math.max(0.45, availW / baseVp.width));
    pdfState.scale = +fitScale.toFixed(2);
    pdfState.autoFitDone = true;

    document.getElementById("pdfTotalPages").textContent = String(pdfState.doc.numPages);
    document.getElementById("pdfPageInput").max = String(pdfState.doc.numPages);
    document.getElementById("pdfPageInput").value = "1";
    await renderPdfView();
  } else {
    body.innerHTML = `
      <div class="viewer-status">
        <h3>当前网络加载 PDF 较慢</h3>
        <p>可以直接点击下方按钮高速下载到本地阅读。</p>
        <a class="primary-btn" href="${escapeHtml(getEdgeUrl(item, true))}">直接下载 PDF</a>
      </div>`;
  }
}

async function renderPdfView() {
  if (!pdfState.doc) return;
  const token = ++pdfState.renderToken;
  const doc = pdfState.doc;
  pdfState.rendering = true;
  const body = document.getElementById("viewerBody");
  body.innerHTML = "";
  document.getElementById("pdfZoomLabel").textContent = `${Math.round(pdfState.scale * 100)}%`;

  try {
    if (pdfState.continuous) {
      const maxPages = Math.min(doc.numPages, 30);
      for (let p = 1; p <= maxPages; p++) {
        if (token !== pdfState.renderToken || pdfState.doc !== doc) return;
        await appendPdfCanvas(doc, p, body, token);
      }
      if (token === pdfState.renderToken && doc.numPages > maxPages) {
        const note = document.createElement("div");
        note.className = "viewer-status";
        note.innerHTML = `<p>连续模式默认展示前 ${maxPages} 页，切回单页模式可跳至任意页（共 ${doc.numPages} 页）。</p>`;
        body.appendChild(note);
      }
    } else {
      document.getElementById("pdfPageInput").value = String(pdfState.page);
      await appendPdfCanvas(doc, pdfState.page, body, token);
      body.scrollTop = 0;
    }
  } finally {
    if (token === pdfState.renderToken) pdfState.rendering = false;
  }
}

async function appendPdfCanvas(doc, pageNum, container, token) {
  if (!doc || token !== pdfState.renderToken || pdfState.doc !== doc) return;
  const page = await doc.getPage(pageNum);
  if (token !== pdfState.renderToken || pdfState.doc !== doc) return;
  const dpr = Math.min(window.devicePixelRatio || 1, 2);
  const viewport = page.getViewport({ scale: pdfState.scale });
  const canvas = document.createElement("canvas");
  canvas.className = "pdf-page-canvas";
  canvas.width = Math.floor(viewport.width * dpr);
  canvas.height = Math.floor(viewport.height * dpr);
  canvas.style.width = `${Math.floor(viewport.width)}px`;
  canvas.style.height = `${Math.floor(viewport.height)}px`;
  container.appendChild(canvas);

  const ctx = canvas.getContext("2d");
  ctx.scale(dpr, dpr);
  await page.render({ canvasContext: ctx, viewport }).promise;
}

function closeViewer() {
  pdfState.renderToken++;
  pdfState.doc = null;
  pdfState.rendering = false;
  document.getElementById("viewerModal").classList.add("hidden");
  document.getElementById("viewerBody").innerHTML = "";
  document.body.style.overflow = "";
}

// ================= Controls & Events =================
function closeMobileSidebar() {
  document.getElementById("sidebar").classList.remove("open");
  document.getElementById("sidebarBackdrop").classList.add("hidden");
  if (document.getElementById("viewerModal").classList.contains("hidden")) {
    document.body.style.overflow = "";
  }
}

function bindGlobalEvents() {
  window.addEventListener("hashchange", handleHashRoute);

  document.getElementById("brandHome").addEventListener("click", (e) => {
    e.preventDefault();
    navigateHash("#/");
  });
  document.getElementById("homeNavBtn").addEventListener("click", (e) => {
    e.preventDefault();
    navigateHash("#/");
  });
  document.getElementById("contributeNavBtn").addEventListener("click", (e) => {
    e.preventDefault();
    navigateHash("#/contribute");
  });

  const yearBtn = document.getElementById("yearBtn");
  const yearMenu = document.getElementById("yearMenu");
  yearBtn.addEventListener("click", (e) => {
    e.stopPropagation();
    const isHidden = yearMenu.classList.contains("hidden");
    yearMenu.classList.toggle("hidden", !isHidden);
    yearBtn.setAttribute("aria-expanded", String(isHidden));
  });
  yearMenu.querySelectorAll(".year-opt").forEach((opt) => {
    opt.addEventListener("click", () => {
      state.activeYear = opt.dataset.year;
      localStorage.setItem("whu_eis_year", state.activeYear);
      updateYearPickerUI();
      closeYearMenu();
      handleHashRoute();
    });
  });
  document.addEventListener("click", (e) => {
    if (!e.target.closest(".year-picker-wrap")) closeYearMenu();
  });

  document.getElementById("openGuideBtn").addEventListener("click", () => navigateHash("#/guide"));
  document.getElementById("openLargeBtn").addEventListener("click", () => navigateHash("#/large"));

  document.getElementById("menuToggle").addEventListener("click", () => {
    document.getElementById("sidebar").classList.add("open");
    document.getElementById("sidebarBackdrop").classList.remove("hidden");
    document.body.style.overflow = "hidden";
  });
  document.getElementById("closeSidebar").addEventListener("click", closeMobileSidebar);
  document.getElementById("sidebarBackdrop").addEventListener("click", closeMobileSidebar);

  const searchInput = document.getElementById("globalSearch");
  searchInput.addEventListener("input", (e) => handleGlobalSearch(e.target.value));
  document.addEventListener("click", (e) => {
    if (!e.target.closest(".search-wrap")) {
      document.getElementById("searchDropdown").classList.add("hidden");
    }
  });
  document.addEventListener("keydown", (e) => {
    if (e.key === "/" && document.activeElement.tagName !== "INPUT") {
      e.preventDefault();
      searchInput.focus();
    } else if (e.key === "Escape") {
      document.getElementById("searchDropdown").classList.add("hidden");
      closeYearMenu();
      if (!document.getElementById("viewerModal").classList.contains("hidden")) {
        closeViewer();
      }
    }
  });

  document.getElementById("viewerCloseBtn").addEventListener("click", closeViewer);
  document.getElementById("viewerModal").addEventListener("click", (e) => {
    if (e.target.id === "viewerModal") closeViewer();
  });
  document.getElementById("viewerDownloadBtn").addEventListener("click", () => {
    showToast("正在通过加速通道开始下载…");
  });
  document.getElementById("pdfPrev").addEventListener("click", () => {
    if (!pdfState.doc || pdfState.page <= 1) return;
    pdfState.page--;
    renderPdfView();
  });
  document.getElementById("pdfNext").addEventListener("click", () => {
    if (!pdfState.doc || pdfState.page >= pdfState.doc.numPages) return;
    pdfState.page++;
    renderPdfView();
  });
  document.getElementById("pdfPageInput").addEventListener("change", (e) => {
    if (!pdfState.doc) return;
    let p = parseInt(e.target.value, 10);
    if (isNaN(p)) p = 1;
    pdfState.page = Math.max(1, Math.min(pdfState.doc.numPages, p));
    renderPdfView();
  });
  document.getElementById("pdfZoomIn").addEventListener("click", () => {
    pdfState.scale = Math.min(2.5, +(pdfState.scale + 0.2).toFixed(2));
    renderPdfView();
  });
  document.getElementById("pdfZoomOut").addEventListener("click", () => {
    pdfState.scale = Math.max(0.4, +(pdfState.scale - 0.2).toFixed(2));
    renderPdfView();
  });
  document.getElementById("pdfModeBtn").addEventListener("click", (e) => {
    pdfState.continuous = !pdfState.continuous;
    e.target.classList.toggle("active", pdfState.continuous);
    renderPdfView();
  });
}

init();
