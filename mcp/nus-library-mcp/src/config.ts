import os from "node:os";
import path from "node:path";

const WINDOWS_DATA_ROOT = "D:\\NUS-Library-MCP";

function defaultDataRoot(): string {
  if (process.platform === "win32") {
    return WINDOWS_DATA_ROOT;
  }
  return path.join(os.homedir(), ".local", "share", "nus-library-mcp");
}

export interface AppConfig {
  dataRoot: string;
  profileDir: string;
  downloadDir: string;
  /** Where Chromium parks its raw, extension-less download artifacts. */
  downloadStagingDir: string;
  browsersDir: string;
  headless: boolean;
  /** NUS EZproxy origin that carries the library's subscription entitlement. */
  proxyOrigin: string;
  /** Wall-clock budget for one acquisition route before it reports back. */
  routeBudgetSec: number;
}

export function loadConfig(env: NodeJS.ProcessEnv = process.env): AppConfig {
  const dataRoot = env.NUS_MCP_DATA_DIR || defaultDataRoot();
  return {
    dataRoot,
    profileDir: env.NUS_MCP_PROFILE_DIR || path.join(dataRoot, "profile"),
    downloadDir: env.NUS_MCP_DOWNLOAD_DIR || path.join(dataRoot, "downloads"),
    downloadStagingDir: path.join(dataRoot, "download-staging"),
    browsersDir:
      env.PLAYWRIGHT_BROWSERS_PATH || path.join(dataRoot, "playwright-browsers"),
    headless: /^(1|true|yes)$/i.test(env.NUS_MCP_HEADLESS || "false"),
    proxyOrigin: env.NUS_MCP_PROXY_ORIGIN || "https://libproxy1.nus.edu.sg",
    routeBudgetSec: Number.parseInt(env.NUS_MCP_ROUTE_BUDGET_SEC || "", 10) || 90,
  };
}

