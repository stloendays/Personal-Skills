import path from "node:path";
import type { ManifestRunSnapshot } from "./manifest.js";
import type { PdfAnalysisResult } from "./pdf-analyzer.js";

/**
 * Compact views of jobs and analyses for an agent caller.
 *
 * A full job snapshot carries up to four 30k-character sections per paper, which
 * floods an agent's context on every poll. The agent needs the status, the file
 * paths and a short preview; the full text stays in the analysis JSON on disk.
 */

export type Detail = "summary" | "full";

const PREVIEW_CHARACTERS = 600;

export function preview(value: string | undefined, limit = PREVIEW_CHARACTERS): string | undefined {
  if (!value) return undefined;
  const flat = value.replace(/\s+/g, " ").trim();
  return flat.length > limit ? `${flat.slice(0, limit)}…` : flat;
}

export function compactAnalysis(analysis: PdfAnalysisResult) {
  return {
    sourcePath: analysis.sourcePath,
    jsonPath: analysis.jsonPath,
    title: analysis.title,
    doi: analysis.doi,
    pageCount: analysis.pageCount,
    relevance: analysis.relevance?.score,
    keywords: analysis.keywords.slice(0, 12),
    abstract: preview(analysis.abstract),
    sectionsFound: (["abstract", "methods", "results", "conclusion"] as const).filter(
      (key) => Boolean(analysis[key]),
    ),
    warnings: analysis.warnings.length ? analysis.warnings : undefined,
  };
}

/** Terminal states of both job kinds. */
const DONE_STATES = new Set(["completed", "completed_with_attention", "failed", "aborted", "interrupted"]);

/** Item messages that mean the browser is waiting on the user, not on the network. */
const USER_WAIT = /login|MFA|access confirmation|password|验证码|登录/i;

export interface JobItemLike {
  index: number;
  title: string;
  status: string;
  similarity?: number;
  attempt?: number;
  message?: string;
  url?: string;
  path?: string;
  error?: string;
  analysis?: PdfAnalysisResult;
}

export interface JobLike {
  id: string;
  query: string;
  status: string;
  createdAt: string;
  updatedAt: string;
  completedAt?: string;
  interrupted?: boolean;
  total: number;
  completed: number;
  failed: number;
  waiting: number;
  progress: number;
  items: JobItemLike[];
}

export function jobNeedsUser(job: JobLike): boolean {
  if (job.interrupted || DONE_STATES.has(job.status)) return false;
  return job.items.some(
    (item) => item.status === "waiting_for_access" && USER_WAIT.test(item.message || ""),
  );
}

export function isDone(status: string): boolean {
  return DONE_STATES.has(status);
}

function jobNextStep(job: JobLike): string {
  if (job.interrupted) {
    return "The server restarted while this job was running, so it will not progress. Files already saved are listed per item. Retry the rest with nus_download_references (DOIs) or a new nus_search_papers + nus_batch_download.";
  }
  if (jobNeedsUser(job)) {
    return "A page is waiting for NUS/publisher login or MFA in the managed browser window. Ask the user to complete it there, then call nus_wait_job again; the job re-checks the page on its own.";
  }
  if (!isDone(job.status)) {
    return "Call nus_wait_job with this job_id; it returns when the job finishes or needs the user.";
  }
  if (job.status === "completed") {
    return "Every paper is downloaded and screened. Use each item's path and analysisJson; call nus_job_status with detail='full' only if the full sections are needed.";
  }
  const botChecked = job.items.some((item) => /bot check/i.test(item.message || ""));
  return (
    "Some items need attention. " +
    (botChecked
      ? "Items whose message mentions a bot check were stopped by the publisher's check on automated browsers (never try to get past it): give the user each item's url (already through the NUS proxy) to download in their own browser, then call nus_analyze_pdf on the saved files. "
      : "") +
    "Other manual_required pages stay open in the managed browser: the user can open the PDF there, then call nus_download_current_pdf. Failed items can be retried with nus_download_reference using their DOI."
  );
}

export function compactJob(job: JobLike, detail: Detail = "summary") {
  const status = job.interrupted ? "interrupted" : job.status;
  if (detail === "full") return { ...job, status, needsUser: jobNeedsUser(job), nextStep: jobNextStep(job) };
  return {
    id: job.id,
    kind: "research",
    status,
    interrupted: job.interrupted || undefined,
    query: job.query,
    total: job.total,
    completed: job.completed,
    failed: job.failed,
    waiting: job.waiting,
    progress: Math.round(job.progress * 100) / 100,
    createdAt: job.createdAt,
    updatedAt: job.updatedAt,
    completedAt: job.completedAt,
    needsUser: jobNeedsUser(job),
    nextStep: jobNextStep(job),
    items: job.items.map((item) => ({
      index: item.index,
      title: item.title,
      status: item.status,
      similarity: item.similarity,
      message: item.message,
      error: item.error,
      path: item.path,
      analysisJson: item.analysis?.jsonPath,
      doi: item.analysis?.doi,
      abstract: preview(item.analysis?.abstract, 300),
      url: item.status === "manual_required" ? item.url : undefined,
    })),
  };
}

function manifestNextStep(run: ManifestRunSnapshot & { interrupted?: boolean }): string {
  if (run.interrupted) {
    return "The server restarted during this run. Call nus_download_references (or nus_download_manifest) again with the same targets: rows already on disk are skipped, the rest resume.";
  }
  if (run.state === "running") {
    return "Call nus_wait_job with this run id; it returns when the run finishes.";
  }
  if (run.summary.manualRequired || run.summary.failed) {
    return "Rows marked manual_required reached a page without a PDF (often a login or paywall). Confirm nus_proxy_status, then retry those targets one by one with nus_download_reference, which leaves the page open for the user.";
  }
  return "All rows are done. Downloaded files are listed with their paths; call nus_analyze_pdf on them for abstract/methods/results/conclusion.";
}

export function compactManifest(
  run: ManifestRunSnapshot & { interrupted?: boolean; downloadDir?: string },
  detail: Detail = "summary",
) {
  const base = {
    id: run.runId,
    kind: "references",
    status: run.interrupted ? "interrupted" : run.state,
    summary: run.summary,
    reportPath: run.reportPath,
    startedAt: run.startedAt,
    updatedAt: run.updatedAt,
    completedAt: run.completedAt,
    current: run.current,
    error: run.error,
    needsUser: false,
    nextStep: manifestNextStep(run),
  };
  if (detail === "full") return { ...base, items: run.items };
  return {
    ...base,
    items: run.items.map((item) => ({
      no: item.no,
      status: item.status,
      path: item.file && run.downloadDir ? path.join(run.downloadDir, item.file) : item.file,
      target: item.target,
      note: item.note,
    })),
  };
}
