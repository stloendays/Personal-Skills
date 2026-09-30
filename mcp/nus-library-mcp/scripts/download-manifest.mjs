/**
 * Drive the running GUI server through a reference manifest.
 *
 * Usage: node scripts/download-manifest.mjs <manifest.csv> [--out report.csv]
 *        [--port 43127] [--force] [--allow-anonymous]
 *
 * This is the HTTP front end for the same engine the `nus_download_manifest`
 * MCP tool uses: identical parsing, naming, resume and reporting. The only
 * difference is that a download goes over the local GUI API instead of an
 * in-process browser.
 */
import { readFile } from "node:fs/promises";
import path from "node:path";
import { readManifestRows, runManifest } from "../dist/manifest.js";

const args = process.argv.slice(2);
const manifestPath = args.find((value) => !value.startsWith("--"));
if (!manifestPath) {
  console.error(
    "Usage: node scripts/download-manifest.mjs <manifest.csv> [--out report.csv] [--port 43127] [--force] [--allow-anonymous]",
  );
  process.exit(2);
}
const flag = (name, fallback) => {
  const at = args.indexOf(`--${name}`);
  return at >= 0 && args[at + 1] ? args[at + 1] : fallback;
};
const port = Number(flag("port", process.env.NUS_GUI_PORT || "43127"));
const base = `http://127.0.0.1:${port}`;
const reportPath = flag(
  "out",
  path.join(path.dirname(manifestPath), `${path.basename(manifestPath, ".csv")}-report.csv`),
);

const config = await fetch(`${base}/api/config`).then((response) => {
  if (!response.ok) throw new Error(`GUI server not reachable at ${base} (${response.status})`);
  return response.json();
});

// A licensed article fetched anonymously silently yields an abstract page, so
// confirm the NUS session before committing a whole manifest to a route.
const proxy = await fetch(`${base}/api/nus-proxy-status`).then((response) => response.json());
console.log(`NUS 库代理：${proxy.authenticated ? "已识别当前账号" : "未登录"} (${proxy.url})`);
if (!proxy.authenticated && !args.includes("--allow-anonymous")) {
  console.error(
    `\n中止：${proxy.note}\n` +
      "请在受管浏览器完成 NUS 登录后重跑；确实只要开放获取内容时可加 --allow-anonymous。",
  );
  process.exit(1);
}

const rows = readManifestRows(await readFile(manifestPath, "utf8"));
const { summary } = await runManifest({
  rows,
  downloadDir: config.downloadDir,
  reportPath,
  force: args.includes("--force"),
  download: async (row) => {
    const response = await fetch(`${base}/api/download-reference`, {
      method: "POST",
      headers: { "content-type": "application/json", "x-nus-gui-token": config.token },
      body: JSON.stringify({
        target: row.target,
        title: row.reference.slice(0, 300) || undefined,
        filename: row.filename,
        keepPageForManualAction: false,
      }),
      // Longer than the server's two-route budget, so the script never abandons
      // a request the browser is still working on.
      signal: AbortSignal.timeout(600_000),
    });
    const data = await response.json();
    if (!response.ok) throw new Error(data.error || `HTTP ${response.status}`);
    return data;
  },
  onItem: (item) => {
    const size = item.bytes ? ` ${Math.round(item.bytes / 1024)} KB` : "";
    console.log(`[${item.no}] ${item.status}${size} — ${item.note}`);
  },
});

console.log(
  `\n${summary.aborted ? "已中止" : "完成"}：${summary.downloaded} 篇已下载，` +
    `${summary.manualRequired} 篇需人工，${summary.failed} 条失败，${summary.skipped} 行无目标；` +
    `共 ${summary.total} 行。报告：${reportPath}`,
);
if (summary.aborted) {
  console.error(summary.aborted);
  process.exitCode = 1;
}
