#!/usr/bin/env node

import { randomBytes } from "node:crypto";
import { readdir, stat } from "node:fs/promises";
import { spawn } from "node:child_process";
import path from "node:path";
import { fileURLToPath } from "node:url";
import express, { type NextFunction, type Request, type Response } from "express";
import { z } from "zod";
import { NusBrowser } from "./browser.js";
import { loadConfig } from "./config.js";
import { ResearchJobManager } from "./research-jobs.js";
import { pathInside } from "./utils.js";

const port = Number.parseInt(process.env.NUS_GUI_PORT || "43127", 10);
if (!Number.isInteger(port) || port < 1024 || port > 65_535) {
  throw new Error("NUS_GUI_PORT must be an integer between 1024 and 65535.");
}

const config = loadConfig();
const browser = new NusBrowser(config);
const jobs = new ResearchJobManager(browser, config);
const app = express();
const csrfToken = randomBytes(24).toString("base64url");
const projectRoot = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const webRoot = path.join(projectRoot, "web");
const allowedHosts = new Set([`127.0.0.1:${port}`, `localhost:${port}`, `[::1]:${port}`]);
const allowedOrigins = new Set([`http://127.0.0.1:${port}`, `http://localhost:${port}`]);

app.disable("x-powered-by");
app.use((request, response, next) => {
  const host = request.headers.host || "";
  if (!allowedHosts.has(host)) {
    response.status(403).json({ error: "Untrusted Host header." });
    return;
  }
  next();
});
app.use(express.json({ limit: "32kb" }));

function asyncRoute(
  handler: (request: Request, response: Response) => Promise<void>,
): (request: Request, response: Response, next: NextFunction) => void {
  return (request, response, next) => {
    handler(request, response).catch(next);
  };
}

function requireLocalMutation(request: Request, response: Response, next: NextFunction): void {
  const origin = request.headers.origin;
  if (origin && !allowedOrigins.has(origin)) {
    response.status(403).json({ error: "Cross-origin mutation denied." });
    return;
  }
  if (request.headers["x-nus-gui-token"] !== csrfToken) {
    response.status(403).json({ error: "Invalid local GUI token." });
    return;
  }
  next();
}

const searchSchema = z.object({
  query: z.string().trim().min(1).max(500),
  page: z.number().int().min(1).max(100).default(1),
  limit: z.number().int().min(1).max(25).default(10),
  maxPages: z.number().int().min(1).max(5).default(3),
  journalArticlesOnly: z.boolean().default(true),
  peerReviewedOnly: z.boolean().default(false),
  fullTextOnly: z.boolean().default(true),
});
const resultSchema = z.object({
  index: z.number().int().min(1).max(50),
  filename: z.string().trim().min(1).max(180).optional(),
});
const referenceSchema = z.object({
  target: z.string().trim().min(1).max(2_000),
  title: z.string().trim().min(1).max(300).optional(),
  filename: z.string().trim().min(1).max(180).optional(),
  /** Batch callers set this false so a long manifest does not leave a tab per row. */
  keepPageForManualAction: z.boolean().default(true),
});
const researchJobSchema = z.object({
  query: z.string().trim().min(1).max(500).optional(),
  indices: z.array(z.number().int().min(1).max(50)).min(1).max(50).optional(),
  similarityThreshold: z.number().min(0).max(1).default(0.35),
  concurrency: z.number().int().min(1).max(4).default(1),
  monitorIntervalSec: z.number().int().min(10).max(300).default(120),
  maxWaitSec: z.number().int().min(10).max(3_600).default(600),
});

app.get("/api/config", (_request, response) => {
  response.json({
    token: csrfToken,
    downloadDir: config.downloadDir,
    profileDir: config.profileDir,
    headless: config.headless,
  });
});

app.post(
  "/api/login/start",
  requireLocalMutation,
  asyncRoute(async (_request, response) => {
    response.json(await browser.startLogin());
  }),
);

app.get(
  "/api/auth/status",
  asyncRoute(async (_request, response) => {
    response.json(await browser.authStatus());
  }),
);

app.post(
  "/api/search",
  requireLocalMutation,
  asyncRoute(async (request, response) => {
    const input = searchSchema.parse(request.body);
    response.json(await jobs.search(input));
  }),
);

app.post(
  "/api/jobs/start",
  requireLocalMutation,
  asyncRoute(async (request, response) => {
    const input = researchJobSchema.parse(request.body);
    response.status(202).json({ job: await jobs.start(input) });
  }),
);

app.get("/api/jobs", (_request, response) => {
  response.json({ jobs: jobs.list() });
});

app.get("/api/jobs/:id", (request, response, next) => {
  try {
    response.json({ job: jobs.get(request.params.id) });
  } catch (error) {
    next(error);
  }
});

app.post(
  "/api/open",
  requireLocalMutation,
  asyncRoute(async (request, response) => {
    const input = resultSchema.pick({ index: true }).parse(request.body);
    response.json(await browser.openResult(input.index));
  }),
);

app.post(
  "/api/download",
  requireLocalMutation,
  asyncRoute(async (request, response) => {
    const input = resultSchema.parse(request.body);
    response.json(await browser.downloadResult(input.index, input.filename));
  }),
);

app.post(
  "/api/download-reference",
  requireLocalMutation,
  asyncRoute(async (request, response) => {
    const input = referenceSchema.parse(request.body);
    response.json(
      await browser.downloadByReference(input.target, input.title, input.filename, {
        keepPageForManualAction: input.keepPageForManualAction,
      }),
    );
  }),
);

app.get(
  "/api/nus-proxy-status",
  asyncRoute(async (_request, response) => {
    response.json(await browser.nusProxyStatus());
  }),
);

app.post(
  "/api/download-current",
  requireLocalMutation,
  asyncRoute(async (request, response) => {
    const input = resultSchema.pick({ filename: true }).parse(request.body || {});
    response.json(await browser.downloadCurrentPdf(input.filename));
  }),
);

app.get(
  "/api/files",
  asyncRoute(async (_request, response) => {
    const names = await readdir(config.downloadDir).catch(() => []);
    const files = await Promise.all(
      names
        .filter((name) => name.toLowerCase().endsWith(".pdf"))
        .map(async (name) => {
          const info = await stat(pathInside(config.downloadDir, name));
          return { name, bytes: info.size, modifiedAt: info.mtime.toISOString() };
        }),
    );
    files.sort((a, b) => b.modifiedAt.localeCompare(a.modifiedAt));
    response.json({ files: files.slice(0, 100), downloadDir: config.downloadDir });
  }),
);

app.get("/downloads/:name", (request, response, next) => {
  try {
    const name = path.basename(request.params.name);
    if (name !== request.params.name || !name.toLowerCase().endsWith(".pdf")) {
      response.status(400).json({ error: "Invalid PDF filename." });
      return;
    }
    response.sendFile(pathInside(config.downloadDir, name));
  } catch (error) {
    next(error);
  }
});

app.post("/api/open-download-folder", requireLocalMutation, (_request, response) => {
  const child =
    process.platform === "win32"
      ? spawn("explorer.exe", [config.downloadDir], { detached: true, stdio: "ignore" })
      : process.platform === "darwin"
        ? spawn("open", [config.downloadDir], { detached: true, stdio: "ignore" })
        : spawn("xdg-open", [config.downloadDir], { detached: true, stdio: "ignore" });
  child.unref();
  response.json({ opened: true, path: config.downloadDir });
});

app.use(express.static(webRoot, { extensions: ["html"], index: "index.html" }));
app.use((error: unknown, _request: Request, response: Response, _next: NextFunction) => {
  const message = error instanceof Error ? error.message : String(error);
  console.error(error);
  response.status(error instanceof z.ZodError ? 400 : 500).json({ error: message });
});

const server = app.listen(port, "127.0.0.1", () => {
  const url = `http://127.0.0.1:${port}`;
  console.error(`NUS Library GUI running at ${url}`);
  if (!/^(1|true|yes)$/i.test(process.env.NUS_GUI_NO_OPEN || "false")) {
    const child =
      process.platform === "win32"
        ? spawn("explorer.exe", [url], { detached: true, stdio: "ignore" })
        : process.platform === "darwin"
          ? spawn("open", [url], { detached: true, stdio: "ignore" })
          : spawn("xdg-open", [url], { detached: true, stdio: "ignore" });
    child.unref();
  }
});

const shutdown = async () => {
  await browser.close();
  server.close(() => process.exit(0));
};
process.once("SIGINT", shutdown);
process.once("SIGTERM", shutdown);
