#!/usr/bin/env node

import { mkdir, readFile, readdir, stat } from "node:fs/promises";
import path from "node:path";
import { McpServer } from "@modelcontextprotocol/sdk/server/mcp.js";
import { StdioServerTransport } from "@modelcontextprotocol/sdk/server/stdio.js";
import { z } from "zod";
import {
  compactAnalysis,
  compactJob,
  compactManifest,
  isDone,
  type Detail,
} from "./agent-view.js";
import { NusBrowser } from "./browser.js";
import { loadConfig } from "./config.js";
import {
  ManifestRunner,
  readManifestRows,
  type ManifestDownload,
  type ManifestRow,
} from "./manifest.js";
import { analysisFilename, analyzePdf, analyzePdfDirectory } from "./pdf-analyzer.js";
import { ResearchJobManager } from "./research-jobs.js";
import { extractDoi, sanitizeFilename } from "./utils.js";

const config = loadConfig();
const browser = new NusBrowser(config);
const jobs = new ResearchJobManager(browser, config);
const manifests = new ManifestRunner(path.join(config.dataRoot, "manifest-runs"));
const analysisDir = path.join(config.dataRoot, "analysis");
const restoredSearch = await jobs.restoreLastSearch().catch(() => undefined);
const server = new McpServer(
  { name: "nus-library-mcp", version: "0.3.0" },
  {
    instructions: [
      "NUS Library MCP: find, download and screen papers through the user's NUS account.",
      "Workflow: (1) nus_proxy_status before DOI/URL downloads, nus_auth_status before NUSearch+ searches. If not signed in, call nus_start_login and ask the user to finish NUS login and MFA in the opened browser window; never ask for or type credentials.",
      "(2) Known DOIs or URLs: nus_download_references with the whole list (one background run, no CSV needed). Topic search: nus_search_papers, then nus_batch_download.",
      "(3) Call nus_wait_job with the returned id. It blocks up to timeout_sec and returns early when the job finishes or starts needing the user, so there is no need to poll or sleep.",
      "(4) Report the saved PDF paths and analysis JSON paths; read the JSON or call nus_analyze_pdf for abstract, methods, results and conclusion.",
      "Jobs, reference runs and the last search are persisted under the data directory, so ids and result indices from an earlier session still resolve; a run cut off by a server restart is reported as interrupted.",
      "Status tools return a compact summary by default; pass detail='full' only when the full extracted sections are needed. Every status carries needsUser and nextStep.",
      "Call nus_list_downloads before downloading again, and nus_analyze_pdf for PDFs the user already has.",
    ].join(" "),
  },
);

function response(data: unknown) {
  return { content: [{ type: "text" as const, text: JSON.stringify(data, null, 2) }] };
}

function tool<T>(operation: () => Promise<T>) {
  return operation()
    .then(response)
    .catch((error: unknown) => ({
      content: [{ type: "text" as const, text: `Error: ${error instanceof Error ? error.message : String(error)}` }],
      isError: true,
    }));
}

/**
 * Add what the agent should do next to a single-paper browser result. The
 * browser layer's instruction text is written for the GUI's buttons.
 */
function withNextStep(raw: Record<string, unknown>) {
  // Signed CDN links carry kilobyte-long tokens that only cost context.
  const result =
    typeof raw.sourceUrl === "string" && raw.sourceUrl.length > 200
      ? { ...raw, sourceUrl: raw.sourceUrl.split("?")[0] }
      : raw;
  if (result.downloaded) {
    return {
      ...result,
      nextStep: `Saved to ${String(result.path)}. Call nus_analyze_pdf with this path for abstract/methods/results/conclusion.`,
    };
  }
  if (result.botCheck) {
    return {
      ...result,
      needsUser: true,
      nextStep:
        "The publisher's bot check blocked the automated browser for this PDF; do not try to get past it. Give the user articleUrl (already through the NUS proxy) to open in their own browser and save the PDF, then call nus_analyze_pdf on the saved file (nus_list_downloads with folder set to their download folder finds it).",
    };
  }
  if (result.requiresManualAction) {
    return {
      ...result,
      needsUser: true,
      nextStep:
        "The managed browser window is now in front on the page that needs the user. Ask the user to finish NUS/publisher login or MFA there and open the PDF, then call nus_download_current_pdf to save it.",
    };
  }
  return result;
}

const detailSchema = z
  .enum(["summary", "full"])
  .default("summary")
  .describe("summary: status, paths and short previews; full: every extracted section");

server.registerTool(
  "nus_start_login",
  {
    description:
      "Open a visible persistent Playwright browser for manual NUS login and MFA. Never accepts credentials.",
    inputSchema: {},
  },
  async () => tool(() => browser.startLogin()),
);

server.registerTool(
  "nus_auth_status",
  {
    description: "Check whether the persistent NUSearch+ browser appears to be signed in.",
    inputSchema: {},
  },
  async () => tool(() => browser.authStatus()),
);

server.registerTool(
  "nus_search_papers",
  {
    description:
      "Search NUSearch+ sequentially across one or more result pages. Returns up to 50 globally numbered results for later open/download calls. The result list is saved, so its indices stay valid after a server restart until the next search.",
    inputSchema: {
      query: z.string().trim().min(1).max(500).describe("Paper title, DOI, author, or keyword query"),
      page: z.number().int().min(1).max(100).default(1),
      limit: z.number().int().min(1).max(25).default(10),
      max_pages: z.number().int().min(1).max(5).default(3).describe("Number of consecutive NUSearch+ pages to read"),
      journal_articles_only: z.boolean().default(true),
      peer_reviewed_only: z.boolean().default(false),
      full_text_only: z.boolean().default(true),
    },
  },
  async ({ query, page, limit, max_pages, journal_articles_only, peer_reviewed_only, full_text_only }) =>
    tool(async () => {
      const result = await jobs.search({
        query,
        page,
        limit,
        maxPages: max_pages,
        journalArticlesOnly: journal_articles_only,
        peerReviewedOnly: peer_reviewed_only,
        fullTextOnly: full_text_only,
      });
      return {
        query: result.query,
        page: result.page,
        pagesFetched: result.pagesFetched,
        note: "Sorted by similarity. Use each result's index with nus_batch_download / nus_download_paper / nus_open_result.",
        results: result.results.map(({ relevance: _relevance, snippet, recordId: _recordId, ...paper }) => ({
          ...paper,
          similarity: Math.round(paper.similarity * 1000) / 1000,
          snippet: snippet && snippet.length > 300 ? `${snippet.slice(0, 300)}…` : snippet,
        })),
      };
    }),
);

server.registerTool(
  "nus_batch_download",
  {
    description:
      "Start a background multi-paper workflow on the most recent search: download with 1-4 independent browser pages, re-check unresolved full-text links every 2 minutes by default, then extract screening information from each PDF. Returns immediately with a job id; then call nus_wait_job.",
    inputSchema: {
      query: z.string().trim().min(1).max(500).optional().describe("Screening question/query; defaults to the most recent search query"),
      indices: z.array(z.number().int().min(1).max(50)).min(1).max(50).optional().describe("Explicit recent result indices. Omit to select all results at or above similarity_threshold"),
      similarity_threshold: z.number().min(0).max(1).default(0.35).describe("Minimum lexical/cosine relevance score when indices are omitted"),
      concurrency: z.number().int().min(1).max(4).default(1).describe("Parallel paper pages; sequential by default for reliable publisher login"),
      monitor_interval_sec: z.number().int().min(10).max(300).default(120).describe("How often unresolved publisher/login pages are checked again; default 120 seconds"),
      max_wait_sec: z.number().int().min(10).max(3600).default(600).describe("Maximum time to monitor each paper before marking manual_required"),
    },
  },
  async ({ query, indices, similarity_threshold, concurrency, monitor_interval_sec, max_wait_sec }) =>
    tool(async () => {
      const job = await jobs.start({
        query,
        indices,
        similarityThreshold: similarity_threshold,
        concurrency,
        monitorIntervalSec: monitor_interval_sec,
        maxWaitSec: max_wait_sec,
      });
      return compactJob(job);
    }),
);

server.registerTool(
  "nus_job_status",
  {
    description:
      "Read the status of a background job: a research job (research-…) from nus_batch_download or a reference run (manifest-…) from nus_download_references / nus_download_manifest. Returns immediately; to wait for progress call nus_wait_job instead of polling this.",
    inputSchema: {
      job_id: z.string().trim().min(1).max(160),
      detail: detailSchema,
    },
    annotations: { readOnlyHint: true },
  },
  async ({ job_id, detail }) => tool(() => lookup(job_id, detail)),
);

server.registerTool(
  "nus_wait_job",
  {
    description:
      "Wait for a research job or reference run. Blocks up to timeout_sec and returns early when it finishes, fails, or starts needing the user (NUS/publisher login or MFA in the managed browser). Use this instead of repeated nus_job_status calls. Returns the compact status plus returnedBecause (finished | needs_user | timeout).",
    inputSchema: {
      job_id: z.string().trim().min(1).max(160),
      timeout_sec: z
        .number()
        .int()
        .min(5)
        .max(900)
        .default(150)
        .describe("Keep below the client's tool-call timeout (Codex config: 180 s); call again to keep waiting"),
      detail: detailSchema,
    },
    annotations: { readOnlyHint: true },
  },
  async ({ job_id, timeout_sec, detail }) =>
    tool(async () => {
      const started = Date.now();
      const deadline = started + timeout_sec * 1_000;
      let view = await lookup(job_id, detail);
      const neededUserAtStart = view.needsUser;
      let because = "timeout";
      while (true) {
        if (isDone(String(view.status))) {
          because = "finished";
          break;
        }
        if (view.needsUser && !neededUserAtStart) {
          because = "needs_user";
          break;
        }
        if (Date.now() >= deadline) break;
        await new Promise((resolve) => setTimeout(resolve, Math.min(3_000, deadline - Date.now())));
        view = await lookup(job_id, detail);
      }
      return { returnedBecause: because, waitedSec: Math.round((Date.now() - started) / 1_000), ...view };
    }),
);

server.registerTool(
  "nus_list_jobs",
  {
    description:
      "List recent research jobs and reference runs, including those started by earlier server processes (read from disk). Compact: id, status, counts and nextStep.",
    inputSchema: {
      limit: z.number().int().min(1).max(50).default(10),
    },
    annotations: { readOnlyHint: true },
  },
  async ({ limit }) =>
    tool(async () => {
      const research = (await jobs.listAll(limit)).map((job) => {
        const { items: _items, ...head } = compactJob(job);
        return head;
      });
      const references = (await manifests.listAll(limit)).map((run) => {
        const { items: _items, ...head } = compactManifest(run);
        return head;
      });
      return {
        jobs: [...research, ...references]
          .sort((a, b) => String(b.updatedAt).localeCompare(String(a.updatedAt)))
          .slice(0, limit),
      };
    }),
);

server.registerTool(
  "nus_open_result",
  {
    description:
      "Open one result from the most recent nus_search_papers call in the persistent browser.",
    inputSchema: {
      index: z.number().int().min(1).max(50).describe("1-based result index returned by nus_search_papers"),
    },
  },
  async ({ index }) => tool(async () => withNextStep(await browser.openResult(index))),
);

server.registerTool(
  "nus_download_paper",
  {
    description:
      "Download one paper from the most recent search to the configured D-drive folder. May leave the browser open for manual publisher login/confirmation.",
    inputSchema: {
      index: z.number().int().min(1).max(50).describe("1-based result index returned by nus_search_papers"),
      filename: z.string().trim().min(1).max(180).optional().describe("Optional local PDF filename"),
    },
  },
  async ({ index, filename }) => tool(async () => withNextStep(await browser.downloadResult(index, filename))),
);

server.registerTool(
  "nus_proxy_status",
  {
    description:
      "Check whether the NUS library proxy recognises the signed-in account. Call before DOI/URL downloads to confirm they will use NUS entitlement rather than anonymous publisher access. When it is not recognised, the managed browser is left on the sign-in page for the user.",
    inputSchema: {},
  },
  async () => tool(() => browser.nusProxyStatus()),
);

server.registerTool(
  "nus_download_reference",
  {
    description:
      "Download one paper directly from a DOI or publisher URL, without searching NUSearch+ first. Enters through the NUS library proxy first so the request carries the account's entitlement. Blocks until done and leaves the page open when the user must act; for several references use nus_download_references.",
    inputSchema: {
      target: z
        .string()
        .trim()
        .min(1)
        .max(2_000)
        .describe("A DOI (bare or as a doi.org link) or a public http(s) article URL"),
      title: z.string().trim().min(1).max(300).optional().describe("Optional title used to name the file"),
      filename: z.string().trim().min(1).max(180).optional().describe("Optional local PDF filename"),
    },
  },
  async ({ target, title, filename }) =>
    tool(async () => withNextStep(await browser.downloadByReference(target, title, filename))),
);

server.registerTool(
  "nus_download_references",
  {
    description:
      "Download a list of DOIs or article URLs in one background run through the NUS library proxy (no CSV file needed). Checks the proxy session first, names files after the title (or the DOI), skips files already on disk, and returns a run id at once; then call nus_wait_job with it.",
    inputSchema: {
      references: z
        .array(
          z.union([
            z.string().trim().min(1).max(2_000),
            z.object({
              target: z.string().trim().min(1).max(2_000).describe("DOI or article URL"),
              title: z.string().trim().min(1).max(300).optional().describe("Used for the filename"),
              filename: z.string().trim().min(1).max(180).optional(),
            }),
          ]),
        )
        .min(1)
        .max(100)
        .describe("DOIs (bare or doi.org links) or article URLs; an object may add a title for the filename"),
      force: z.boolean().default(false).describe("Re-fetch references whose file already exists"),
      allowAnonymous: z
        .boolean()
        .default(false)
        .describe("Run even when the library proxy does not recognise the NUS session (open-access only)"),
    },
  },
  async ({ references, force, allowAnonymous }) =>
    tool(async () => {
      const rows: ManifestRow[] = references.map((entry, offset) => {
        const item = typeof entry === "string" ? { target: entry } : entry;
        const doi = extractDoi(item.target);
        const stem = item.title || (doi ? doi.replace(/[/:]/g, "_") : `reference-${offset + 1}`);
        return {
          no: String(offset + 1),
          reference: item.title || doi || item.target,
          target: item.target,
          filename: sanitizeFilename(item.filename || stem),
        };
      });
      const stamp = new Date().toISOString().replace(/[-:.TZ]/g, "").slice(0, 14);
      return startReferenceRun(
        rows,
        path.join(config.dataRoot, "manifests", `references-${stamp}-report.csv`),
        force,
        allowAnonymous,
      );
    }),
);

server.registerTool(
  "nus_download_manifest",
  {
    description:
      "Walk a reference-manifest CSV (needs a DOI_or_URL column) and download every row through the NUS account. Refuses to start unless the library proxy recognises the session. Writes a per-row report, resumes rows whose file already exists, and survives a browser crash. Returns a run id; then call nus_wait_job.",
    inputSchema: {
      manifestPath: z.string().trim().min(1).max(500).describe("Absolute path to the manifest CSV"),
      reportPath: z
        .string()
        .trim()
        .min(1)
        .max(500)
        .optional()
        .describe("Where to write the report CSV; defaults to <manifest>-report.csv"),
      force: z.boolean().default(false).describe("Re-fetch rows whose output file already exists"),
      allowAnonymous: z
        .boolean()
        .default(false)
        .describe("Run even when the library proxy does not recognise the NUS session"),
    },
  },
  async ({ manifestPath, reportPath, force, allowAnonymous }) =>
    tool(async () =>
      startReferenceRun(
        readManifestRows(await readFile(manifestPath, "utf8")),
        reportPath ??
          path.join(
            path.dirname(manifestPath),
            `${path.basename(manifestPath, path.extname(manifestPath))}-report.csv`,
          ),
        force,
        allowAnonymous,
      ),
    ),
);

server.registerTool(
  "nus_manifest_status",
  {
    description:
      "Read a reference run (same as nus_job_status with its id). Omit run_id to list recent runs. Prefer nus_wait_job to wait for progress.",
    inputSchema: {
      run_id: z.string().trim().min(1).max(160).optional().describe("Omit to list recent runs"),
      detail: detailSchema,
    },
    annotations: { readOnlyHint: true },
  },
  async ({ run_id, detail }) =>
    tool(async () =>
      run_id
        ? compactManifest(await manifests.find(run_id), detail)
        : {
            runs: (await manifests.listAll(20)).map((run) => {
              const { items: _items, ...head } = compactManifest(run);
              return head;
            }),
          },
    ),
);

server.registerTool(
  "nus_download_current_pdf",
  {
    description:
      "After the user manually opens a PDF in the managed browser, save that current PDF to the D-drive download folder.",
    inputSchema: {
      filename: z.string().trim().min(1).max(180).optional().describe("Optional local PDF filename"),
    },
  },
  async ({ filename }) => tool(async () => withNextStep(await browser.downloadCurrentPdf(filename))),
);

server.registerTool(
  "nus_analyze_pdf",
  {
    description:
      "Extract title, DOI, keywords, abstract, methods, results and conclusion from a local PDF, or from every PDF at the top level of a folder. Writes an analysis JSON per file and returns compact previews with the JSON paths. Works on any PDF, not only ones this server downloaded; no browser is needed.",
    inputSchema: {
      path: z.string().trim().min(1).max(1_000).describe("Absolute path to a .pdf file or a folder of PDFs"),
      query: z.string().trim().max(500).optional().describe("Optional screening question for a relevance score"),
      detail: detailSchema,
    },
  },
  async ({ path: target, query, detail }) =>
    tool(async () => {
      const info = await stat(target);
      if (info.isDirectory()) {
        const result = await analyzePdfDirectory(target, query ?? "", analysisDir);
        return {
          directory: result.directory,
          outputDir: result.outputDir,
          analyzed: detail === "full" ? result.analyzed : result.analyzed.map(compactAnalysis),
          errors: result.errors,
        };
      }
      const analysis = await analyzePdf(target, query ?? "", analysisDir);
      return detail === "full" ? analysis : compactAnalysis(analysis);
    }),
);

server.registerTool(
  "nus_list_downloads",
  {
    description:
      "List PDFs already in the download folder, newest first, with full paths, sizes and the analysis JSON when one exists. Check this before downloading a paper again.",
    inputSchema: {
      contains: z.string().trim().max(200).optional().describe("Case-insensitive filename filter"),
      limit: z.number().int().min(1).max(200).default(30),
      folder: z
        .string()
        .trim()
        .min(1)
        .max(1_000)
        .optional()
        .describe("Another folder to list instead, e.g. the browser's own download folder for PDFs the user saved by hand"),
    },
    annotations: { readOnlyHint: true },
  },
  async ({ contains, limit, folder }) =>
    tool(async () => {
      const needle = contains?.toLowerCase();
      const directory = folder ?? config.downloadDir;
      const names = (await readdir(directory).catch(() => [] as string[])).filter(
        (name) => name.toLowerCase().endsWith(".pdf") && (!needle || name.toLowerCase().includes(needle)),
      );
      const files = await Promise.all(
        names.map(async (name) => {
          const file = path.join(directory, name);
          const info = await stat(file);
          const json = path.join(analysisDir, analysisFilename(file));
          const analyzed = await stat(json).then(
            () => true,
            () => false,
          );
          return {
            path: file,
            bytes: info.size,
            modifiedAt: info.mtime.toISOString(),
            analysisJson: analyzed ? json : undefined,
          };
        }),
      );
      files.sort((a, b) => b.modifiedAt.localeCompare(a.modifiedAt));
      return { folder: directory, total: files.length, files: files.slice(0, limit) };
    }),
);

/** Compact status of a research job or reference run, whichever the id names. */
async function lookup(id: string, detail: Detail) {
  if (id.startsWith("manifest-")) return compactManifest(await manifests.find(id), detail);
  return compactJob(await jobs.find(id), detail);
}

/** Start a background reference run after confirming the proxy carries the NUS session. */
async function startReferenceRun(
  rows: ManifestRow[],
  reportPath: string,
  force: boolean,
  allowAnonymous: boolean,
) {
  const proxy = await browser.nusProxyStatus();
  if (!proxy.authenticated && !allowAnonymous) {
    return {
      started: false,
      needsUser: true,
      reason:
        "The library proxy does not recognise a NUS session, so licensed articles would silently return abstract pages.",
      nextStep:
        "The managed browser is showing the NUS sign-in page. Ask the user to finish NUS login and MFA there, then call this tool again with the same arguments.",
      proxy,
    };
  }
  await mkdir(path.dirname(reportPath), { recursive: true });
  const run = manifests.start({
    rows,
    downloadDir: config.downloadDir,
    reportPath,
    force,
    download: (row) =>
      browser.downloadByReference(row.target, row.reference || undefined, row.filename, {
        keepPageForManualAction: false,
      }) as Promise<ManifestDownload>,
  });
  return {
    started: true,
    runId: run.runId,
    total: run.summary.total,
    downloadDir: config.downloadDir,
    reportPath,
    nextStep: `Call nus_wait_job with job_id "${run.runId}".`,
  };
}

const shutdown = async () => {
  await browser.close();
  process.exit(0);
};
process.once("SIGINT", shutdown);
process.once("SIGTERM", shutdown);

const transport = new StdioServerTransport();
await server.connect(transport);
console.error(
  `NUS Library MCP running; data directory: ${config.dataRoot}` +
    (restoredSearch ? `; restored last search "${restoredSearch.query}" (${restoredSearch.results} results)` : ""),
);
