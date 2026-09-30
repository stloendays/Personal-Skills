const state = {
  token: "",
  results: [],
  selected: new Set(),
  activeJobId: null,
  jobPollTimer: null,
  lastQuery: "",
};

const $ = (selector) => document.querySelector(selector);
const elements = {
  authDot: $("#authDot"), authLabel: $("#authLabel"), login: $("#loginButton"),
  status: $("#statusButton"), form: $("#searchForm"), query: $("#queryInput"),
  referenceForm: $("#referenceForm"), reference: $("#referenceInput"),
  proxy: $("#proxyButton"),
  results: $("#results"), empty: $("#emptyState"), count: $("#resultCount"),
  files: $("#files"), path: $("#downloadPath"), busy: $("#busy"),
  busyText: $("#busyText"), toast: $("#toast"), log: $("#log"),
  batchControls: $("#batchControls"), selectedCount: $("#selectedCount"),
  threshold: $("#similarityThreshold"), thresholdValue: $("#thresholdValue"),
  startBatch: $("#startBatchButton"), jobsPanel: $("#jobsPanel"),
  jobSummary: $("#jobSummary"), jobItems: $("#jobItems"),
  screeningSummary: $("#screeningSummary"), screeningContent: $("#screeningContent"),
};

async function api(url, options = {}, tokenRetry = false) {
  const method = options.method || "GET";
  const headers = { "content-type": "application/json", ...(options.headers || {}) };
  if (method !== "GET") headers["x-nus-gui-token"] = state.token;
  const response = await fetch(url, { ...options, method, headers });
  const data = await response.json().catch(() => ({}));
  if (
    !tokenRetry &&
    method !== "GET" &&
    response.status === 403 &&
    data.error === "Invalid local GUI token."
  ) {
    const refreshed = await fetch("/api/config").then((item) => item.json());
    state.token = refreshed.token;
    return api(url, options, true);
  }
  if (!response.ok) throw new Error(data.error || `HTTP ${response.status}`);
  return data;
}

function setBusy(active, text = "正在处理…") {
  elements.busy.hidden = !active;
  elements.busyText.textContent = text;
}

function toast(message, error = false) {
  elements.toast.textContent = message;
  elements.toast.classList.toggle("toast--error", error);
  elements.toast.hidden = false;
  clearTimeout(toast.timer);
  toast.timer = setTimeout(() => { elements.toast.hidden = true; }, 5000);
}

function log(message, kind = "info") {
  const row = document.createElement("div");
  row.className = `log-row log-row--${kind}`;
  const time = document.createElement("time");
  time.textContent = new Date().toLocaleTimeString();
  const text = document.createElement("span");
  text.textContent = message;
  row.append(time, text);
  elements.log.prepend(row);
}

function setAuth(status) {
  const map = {
    authenticated: ["已登录", "good"],
    not_authenticated: ["未登录", "warn"],
    unknown: ["状态未知", "idle"],
  };
  const [label, tone] = map[status] || map.unknown;
  elements.authLabel.textContent = label;
  elements.authDot.dataset.tone = tone;
}

function addAutomationLog(data) {
  for (const action of data.automationActions || []) log(action, "action");
  if (data.instruction) log(data.instruction, data.requiresManualAction ? "warn" : "info");
}

function similarityOf(item) {
  const value = Number(item.similarity);
  return Number.isFinite(value) ? Math.max(0, Math.min(1, value)) : null;
}

function updateSelectionUi() {
  elements.selectedCount.textContent = `已选 ${state.selected.size} 篇`;
  elements.startBatch.disabled = state.selected.size === 0;
  document.querySelectorAll(".paper-card").forEach((card) => {
    const index = Number(card.dataset.index);
    card.classList.toggle("paper-card--selected", state.selected.has(index));
    const checkbox = card.querySelector(".paper-select input");
    if (checkbox) checkbox.checked = state.selected.has(index);
  });
}

function resultCard(item) {
  const card = document.createElement("article");
  card.className = "paper-card";
  card.dataset.index = String(item.index);

  const top = document.createElement("div");
  top.className = "paper-card__top";
  const select = document.createElement("label");
  select.className = "paper-select";
  const checkbox = document.createElement("input");
  checkbox.type = "checkbox";
  checkbox.checked = state.selected.has(item.index);
  checkbox.disabled = !item.hasOnlineAccess;
  checkbox.setAttribute("aria-label", `选择 ${item.title}`);
  checkbox.onchange = () => {
    checkbox.checked ? state.selected.add(item.index) : state.selected.delete(item.index);
    updateSelectionUi();
  };
  const index = document.createElement("span");
  index.className = "paper-index";
  index.textContent = String(item.index).padStart(2, "0");
  select.append(checkbox, index);

  const badges = document.createElement("div");
  badges.className = "paper-badges";
  const similarity = similarityOf(item);
  if (similarity !== null) {
    const similarityBadge = document.createElement("span");
    similarityBadge.className = "similarity-badge";
    similarityBadge.dataset.tone = similarity >= Number(elements.threshold.value) ? "high" : "low";
    similarityBadge.textContent = `相关 ${(similarity * 100).toFixed(0)}%`;
    badges.append(similarityBadge);
  }
  const accessBadge = document.createElement("span");
  accessBadge.className = `access-badge ${item.hasOnlineAccess ? "access-badge--online" : ""}`;
  accessBadge.textContent = item.hasOnlineAccess ? (item.accessLabel || "在线全文") : "无在线入口";
  badges.append(accessBadge);
  top.append(select, badges);

  const title = document.createElement("h3");
  title.textContent = item.title;
  const meta = document.createElement("p");
  meta.className = "paper-meta";
  meta.textContent = [item.authors, item.publication, item.contentType].filter(Boolean).join(" · ");
  const snippet = document.createElement("p");
  snippet.className = "paper-snippet";
  snippet.textContent = item.snippet || "暂无摘要片段。";
  const actions = document.createElement("div");
  actions.className = "paper-actions";
  const open = document.createElement("button");
  open.className = "button button--ghost button--small";
  open.textContent = "打开全文页";
  open.disabled = !item.hasOnlineAccess;
  open.onclick = () => openResult(item);
  const download = document.createElement("button");
  download.className = "button button--accent button--small";
  download.textContent = "自动下载 PDF";
  download.disabled = !item.hasOnlineAccess;
  download.onclick = () => downloadResult(item);
  actions.append(open, download);
  card.append(top, title, meta, snippet, actions);
  return card;
}

function renderResults(results) {
  elements.results.replaceChildren(...results.map(resultCard));
  elements.empty.hidden = results.length > 0;
  elements.batchControls.hidden = results.length === 0;
  elements.count.textContent = `${results.length} 条结果`;
  updateSelectionUi();
}

async function openResult(item) {
  setBusy(true, `正在打开第 ${item.index} 条…`);
  try {
    const data = await api("/api/open", { method: "POST", body: JSON.stringify({ index: item.index }) });
    addAutomationLog(data);
    log(`已打开：${item.title}`, "action");
    toast("全文页面已在受管浏览器中打开");
  } catch (error) { toast(error.message, true); log(error.message, "error"); }
  finally { setBusy(false); }
}

async function downloadResult(item) {
  setBusy(true, `正在获取第 ${item.index} 条 PDF…`);
  log(`开始下载：${item.title}`, "action");
  try {
    const data = await api("/api/download", { method: "POST", body: JSON.stringify({ index: item.index }) });
    addAutomationLog(data);
    if (data.downloaded) {
      toast("PDF 已保存到 D 盘");
      log(`下载完成：${data.path}`, "success");
      await refreshFiles();
    } else {
      toast("页面仍在等待登录或 PDF，可改用批量任务持续检查", true);
    }
  } catch (error) { toast(error.message, true); log(error.message, "error"); }
  finally { setBusy(false); }
}

function statusLabel(status) {
  return ({
    queued: "排队", starting: "启动中", running: "处理中", navigating: "跳转中",
    automating: "自动操作", searching_pdf: "查找 PDF", waiting: "等待页面",
    waiting_for_access: "等待访问", downloading: "下载中", downloaded: "已下载",
    analyzing: "筛查中", completed: "已完成", completed_with_attention: "完成·需处理",
    manual_required: "需手动处理", analysis_failed: "筛查失败", failed: "失败", cancelled: "已取消",
  })[status] || status || "未知";
}

function isJobFinished(status) {
  return ["completed", "completed_with_attention", "failed", "cancelled"].includes(status);
}

function analysisLines(value, prefix = "") {
  if (value === null || value === undefined || value === "") return [];
  if (typeof value === "string" || typeof value === "number" || typeof value === "boolean") return [`${prefix}${value}`];
  if (Array.isArray(value)) return value.flatMap((entry) => analysisLines(entry, prefix));
  return Object.entries(value).flatMap(([key, entry]) => analysisLines(entry, `${key}：`));
}

function renderScreening(items) {
  const analyzed = items.filter((item) => item.analysis !== undefined && item.analysis !== null);
  elements.screeningSummary.hidden = analyzed.length === 0;
  if (!analyzed.length) {
    elements.screeningContent.replaceChildren();
    return;
  }
  const intro = document.createElement("p");
  intro.className = "screening-intro";
  intro.textContent = `已有 ${analyzed.length} 篇生成有效信息摘要。`;
  const rows = analyzed.map((item) => {
    const details = document.createElement("details");
    const summary = document.createElement("summary");
    summary.textContent = item.title || `第 ${item.index} 篇`;
    const list = document.createElement("ul");
    const lines = analysisLines(item.analysis);
    list.replaceChildren(...lines.map((line) => {
      const li = document.createElement("li"); li.textContent = line; return li;
    }));
    details.append(summary, list);
    return details;
  });
  elements.screeningContent.replaceChildren(intro, ...rows);
}

function renderJob(job) {
  if (!job) return;
  elements.jobsPanel.hidden = false;
  const total = Number(job.total) || (job.items || []).length || 0;
  const completed = Number(job.completed) || 0;
  const failed = Number(job.failed) || 0;
  const waiting = Number(job.waiting) || 0;
  const reportedProgress = Number(job.progress);
  const percent = Number.isFinite(reportedProgress)
    ? Math.round(Math.max(0, Math.min(1, reportedProgress)) * 100)
    : (total ? Math.round((Math.min(total, completed + failed + waiting) / total) * 100) : 0);

  const header = document.createElement("div");
  header.className = "job-stat-grid";
  [["状态", statusLabel(job.status)], ["完成", `${completed}/${total}`], ["等待", String(waiting)], ["失败", String(failed)]].forEach(([label, value]) => {
    const box = document.createElement("div");
    const small = document.createElement("small"); small.textContent = label;
    const strong = document.createElement("strong"); strong.textContent = value;
    box.append(small, strong); header.append(box);
  });
  const progress = document.createElement("div");
  progress.className = "progress";
  progress.setAttribute("role", "progressbar");
  progress.setAttribute("aria-valuenow", String(percent));
  progress.setAttribute("aria-valuemin", "0");
  progress.setAttribute("aria-valuemax", "100");
  const bar = document.createElement("span"); bar.style.width = `${percent}%`;
  const caption = document.createElement("em"); caption.textContent = `${percent}%`;
  progress.append(bar, caption);
  elements.jobSummary.replaceChildren(header, progress);

  const items = job.items || [];
  elements.jobItems.replaceChildren(...items.map((item) => {
    const row = document.createElement("article");
    row.className = "job-item";
    const main = document.createElement("div");
    const title = document.createElement("strong"); title.textContent = item.title || `第 ${item.index} 篇`;
    const meta = document.createElement("span");
    const similarity = Number(item.similarity);
    meta.textContent = Number.isFinite(similarity) ? `相关 ${(similarity * 100).toFixed(0)}%` : `结果 #${item.index}`;
    main.append(title, meta);
    const pill = document.createElement("span");
    pill.className = "job-status";
    pill.dataset.status = item.status || "queued";
    pill.textContent = statusLabel(item.status);
    row.append(main, pill);
    if (item.error) {
      const error = document.createElement("p"); error.className = "job-error"; error.textContent = item.error; row.append(error);
    } else if (item.path) {
      const path = document.createElement("p"); path.className = "job-path"; path.textContent = item.path; row.append(path);
    }
    return row;
  }));
  renderScreening(items);
}

function scheduleJobPoll() {
  clearTimeout(state.jobPollTimer);
  if (!state.activeJobId) return;
  state.jobPollTimer = setTimeout(pollActiveJob, 3000);
}

async function pollActiveJob() {
  if (!state.activeJobId) return;
  try {
    const data = await api(`/api/jobs/${encodeURIComponent(state.activeJobId)}`);
    const job = data.job || data;
    renderJob(job);
    if (isJobFinished(job.status)) {
      log(`批量任务 ${job.id || state.activeJobId} 已${statusLabel(job.status)}`, job.failed ? "warn" : "success");
      state.activeJobId = null;
      clearTimeout(state.jobPollTimer);
      await refreshFiles();
      return;
    }
  } catch (error) {
    log(`刷新批量任务失败：${error.message}`, "error");
  }
  scheduleJobPoll();
}

async function loadJobs() {
  try {
    const data = await api("/api/jobs");
    const jobs = Array.isArray(data) ? data : (data.jobs || []);
    if (!jobs.length) return;
    const active = jobs.find((job) => !isJobFinished(job.status)) || jobs[0];
    renderJob(active);
    if (!isJobFinished(active.status)) {
      state.activeJobId = active.id;
      scheduleJobPoll();
    }
  } catch (error) {
    log(`暂时无法读取批量任务：${error.message}`, "warn");
  }
}

async function startBatch() {
  const indices = [...state.selected].sort((a, b) => a - b);
  if (!indices.length) return;
  const payload = {
    query: state.lastQuery || elements.query.value.trim(),
    indices,
    similarityThreshold: Number(elements.threshold.value),
    concurrency: Number($("#concurrencySelect").value),
    monitorIntervalSec: 120,
    maxWaitSec: Number($("#maxWaitSelect").value),
  };
  elements.startBatch.disabled = true;
  try {
    const data = await api("/api/jobs/start", { method: "POST", body: JSON.stringify(payload) });
    const job = data.job || data;
    if (!job.id) throw new Error("服务器未返回任务 ID");
    state.activeJobId = job.id;
    renderJob({ ...job, items: job.items || [] });
    scheduleJobPoll();
    log(`已启动批量任务 ${job.id}：${indices.length} 篇，并发 ${payload.concurrency}`, "action");
    toast("批量下载与筛查任务已启动");
    elements.jobsPanel.scrollIntoView({ behavior: "smooth", block: "start" });
  } catch (error) {
    toast(error.message, true); log(error.message, "error");
  } finally {
    updateSelectionUi();
  }
}

async function refreshFiles() {
  const data = await api("/api/files");
  elements.path.textContent = data.downloadDir;
  if (!data.files.length) {
    const empty = document.createElement("p"); empty.className = "files-empty"; empty.textContent = "尚未下载 PDF";
    elements.files.replaceChildren(empty); return;
  }
  elements.files.replaceChildren(...data.files.map((file) => {
    const link = document.createElement("a");
    link.className = "file-row"; link.href = `/downloads/${encodeURIComponent(file.name)}`; link.target = "_blank";
    const name = document.createElement("strong"); name.textContent = file.name;
    const meta = document.createElement("span");
    meta.textContent = `${(file.bytes / 1024 / 1024).toFixed(2)} MB · ${new Date(file.modifiedAt).toLocaleString()}`;
    link.append(name, meta); return link;
  }));
}

elements.login.onclick = async () => {
  setBusy(true, "正在打开 NUS 登录浏览器…");
  try {
    const data = await api("/api/login/start", { method: "POST", body: "{}" });
    log(data.instruction || "登录浏览器已打开", "action"); setAuth("not_authenticated");
    toast("请在新窗口完成登录和 MFA");
  } catch (error) { toast(error.message, true); log(error.message, "error"); }
  finally { setBusy(false); }
};

elements.status.onclick = async () => {
  setBusy(true, "正在检查登录状态…");
  try {
    const data = await api("/api/auth/status"); setAuth(data.status);
    log(`登录状态：${data.status}`, data.status === "authenticated" ? "success" : "info");
  } catch (error) { toast(error.message, true); log(error.message, "error"); }
  finally { setBusy(false); }
};

elements.proxy.onclick = async () => {
  setBusy(true, "正在检查 NUS 图书馆代理权限…");
  try {
    const data = await api("/api/nus-proxy-status");
    if (data.authenticated) {
      log(`NUS 权限已生效：${data.proxiedHost}`, "success");
      toast("受限全文将以你的 NUS 账号权限获取");
    } else {
      log(`NUS 权限未生效：${data.url}`, "error");
      toast("库代理要求登录，浏览器已停在登录页", true);
    }
  } catch (error) { toast(error.message, true); log(error.message, "error"); }
  finally { setBusy(false); }
};

elements.referenceForm.onsubmit = async (event) => {
  event.preventDefault();
  const target = elements.reference.value.trim();
  if (!target) return;
  setBusy(true, "正在按 DOI/链接获取全文…");
  log(`开始直接下载：${target}`, "action");
  try {
    const data = await api("/api/download-reference", {
      method: "POST",
      body: JSON.stringify({ target }),
    });
    addAutomationLog(data);
    if (data.downloaded) {
      toast("PDF 已保存到 D 盘");
      log(`下载完成：${data.path}`, "success");
      elements.reference.value = "";
      await refreshFiles();
    } else {
      toast("页面仍在等待登录或确认，请在浏览器窗口完成后点“保存当前 PDF”", true);
    }
  } catch (error) { toast(error.message, true); log(error.message, "error"); }
  finally { setBusy(false); }
};

elements.form.onsubmit = async (event) => {
  event.preventDefault(); setBusy(true, "正在搜索 NUSearch+…");
  const payload = {
    query: elements.query.value, page: 1, limit: Number($("#limitSelect").value),
    maxPages: Number($("#maxPagesSelect").value),
    journalArticlesOnly: $("#journalOnly").checked,
    peerReviewedOnly: $("#peerReviewedOnly").checked,
    fullTextOnly: $("#fullTextOnly").checked,
  };
  try {
    const data = await api("/api/search", { method: "POST", body: JSON.stringify(payload) });
    state.results = data.results; state.selected.clear(); state.lastQuery = payload.query;
    renderResults(data.results);
    log(
      `搜索“${payload.query}”：读取 ${data.pagesFetched || 1} 页，返回 ${data.results.length} 条`,
      "success",
    );
  } catch (error) { toast(error.message, true); log(error.message, "error"); }
  finally { setBusy(false); }
};

elements.threshold.oninput = () => {
  elements.thresholdValue.textContent = Number(elements.threshold.value).toFixed(2);
  renderResults(state.results);
};

$("#selectRelevantButton").onclick = () => {
  const threshold = Number(elements.threshold.value);
  state.selected = new Set(state.results.filter((item) => {
    const similarity = similarityOf(item);
    return item.hasOnlineAccess && (similarity === null || similarity >= threshold);
  }).map((item) => item.index));
  updateSelectionUi();
};
$("#selectAllButton").onclick = () => {
  state.selected = new Set(
    state.results.filter((item) => item.hasOnlineAccess).map((item) => item.index),
  );
  updateSelectionUi();
};
$("#clearSelectionButton").onclick = () => { state.selected.clear(); updateSelectionUi(); };
elements.startBatch.onclick = startBatch;
$("#refreshJobs").onclick = () => state.activeJobId ? pollActiveJob() : loadJobs();

$("#saveCurrentButton").onclick = async () => {
  setBusy(true, "正在保存当前 PDF…");
  try {
    const data = await api("/api/download-current", { method: "POST", body: "{}" }); addAutomationLog(data);
    if (data.downloaded) { toast("当前 PDF 已保存"); log(`下载完成：${data.path}`, "success"); await refreshFiles(); }
    else toast("当前页面还不是 PDF", true);
  } catch (error) { toast(error.message, true); log(error.message, "error"); }
  finally { setBusy(false); }
};

$("#openFolderButton").onclick = async () => {
  try { await api("/api/open-download-folder", { method: "POST", body: "{}" }); }
  catch (error) { toast(error.message, true); }
};
$("#refreshFiles").onclick = () => refreshFiles().catch((error) => toast(error.message, true));
$("#clearLog").onclick = () => elements.log.replaceChildren();

const config = await api("/api/config");
state.token = config.token;
elements.path.textContent = config.downloadDir;
await refreshFiles();
await loadJobs();
log("Paper Desk 已就绪", "success");
