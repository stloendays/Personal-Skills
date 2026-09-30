import { mkdir, readFile, readdir, writeFile } from "node:fs/promises";
import path from "node:path";
import type { AppConfig } from "./config.js";
import { NusBrowser, type PaperResult, type StoredPaper } from "./browser.js";
import { analyzePdf, type PdfAnalysisResult } from "./pdf-analyzer.js";
import {
  rankSearchResults,
  type RelevanceScore,
} from "./relevance.js";
import type { SearchOptions } from "./utils.js";

export type ResearchItemStatus =
  | "queued"
  | "starting"
  | "navigating"
  | "automating"
  | "searching_pdf"
  | "waiting_for_access"
  | "downloading"
  | "downloaded"
  | "analyzing"
  | "completed"
  | "manual_required"
  | "analysis_failed"
  | "failed";

export interface RankedPaper extends PaperResult {
  rank: number;
  similarity: number;
  relevance: RelevanceScore;
}

export interface ResearchJobItem {
  index: number;
  title: string;
  similarity: number;
  status: ResearchItemStatus;
  attempt: number;
  elapsedSec: number;
  message?: string;
  url?: string;
  path?: string;
  error?: string;
  analysis?: PdfAnalysisResult;
}

export interface ResearchJob {
  id: string;
  type: "download-and-screen";
  query: string;
  status: "queued" | "running" | "completed" | "completed_with_attention" | "failed";
  createdAt: string;
  updatedAt: string;
  completedAt?: string;
  /** Set when a job read back from disk was still running as the server stopped. */
  interrupted?: boolean;
  similarityThreshold: number;
  concurrency: number;
  monitorIntervalSec: number;
  maxWaitSec: number;
  items: ResearchJobItem[];
}

export interface StartResearchJobInput {
  query?: string;
  indices?: number[];
  similarityThreshold?: number;
  concurrency?: number;
  monitorIntervalSec?: number;
  maxWaitSec?: number;
}

interface SearchResultWithRanking {
  query: string;
  page: number;
  pagesFetched?: number;
  resultsUrl: string;
  results: RankedPaper[];
}

function clamp(value: number, min: number, max: number): number {
  return Math.min(max, Math.max(min, value));
}

function createJobId(): string {
  const timestamp = new Date().toISOString().replace(/[-:.TZ]/g, "");
  return `research-${timestamp}-${Math.random().toString(36).slice(2, 8)}`;
}

export class ResearchJobManager {
  private readonly jobs = new Map<string, ResearchJob>();
  private readonly persistQueues = new Map<string, Promise<void>>();
  private lastSearch?: SearchResultWithRanking;
  private readonly jobsDir: string;
  private readonly lastSearchPath: string;

  constructor(
    private readonly browser: NusBrowser,
    private readonly config: AppConfig,
  ) {
    this.jobsDir = path.join(config.dataRoot, "jobs");
    this.lastSearchPath = path.join(config.dataRoot, "last-search.json");
  }

  /**
   * Reload the most recent search, so result indices stay valid after the
   * server restarts (every new agent session starts a new server process).
   */
  async restoreLastSearch(): Promise<{ query: string; results: number; savedAt: string } | undefined> {
    if (this.lastSearch) return undefined;
    const text = await readFile(this.lastSearchPath, "utf8").catch(() => undefined);
    if (!text) return undefined;
    try {
      const saved = JSON.parse(text) as SearchResultWithRanking & { savedAt: string; cached: StoredPaper[] };
      this.browser.restoreResults(saved.cached);
      const { cached: _cached, savedAt, ...search } = saved;
      this.lastSearch = search;
      return { query: search.query, results: search.results.length, savedAt };
    } catch {
      return undefined;
    }
  }

  private async saveLastSearch(search: SearchResultWithRanking): Promise<void> {
    await mkdir(this.config.dataRoot, { recursive: true });
    const saved = { ...search, savedAt: new Date().toISOString(), cached: this.browser.cachedResults() };
    await writeFile(this.lastSearchPath, JSON.stringify(saved, null, 2), "utf8");
  }

  async search(
    options: SearchOptions & { limit: number; maxPages?: number },
  ): Promise<SearchResultWithRanking> {
    const raw =
      (options.maxPages ?? 1) > 1
        ? await this.browser.searchMany({
            ...options,
            maxPages: options.maxPages ?? 1,
            totalLimit: 50,
          })
        : await this.browser.search(options);
    const ranked = rankSearchResults(options.query, raw.results);
    const result: SearchResultWithRanking = {
      ...raw,
      results: ranked.map(({ item, rank, relevance }) => ({
        ...item,
        rank,
        similarity: relevance.score,
        relevance,
      })),
    };
    this.lastSearch = result;
    await this.saveLastSearch(result).catch(() => undefined);
    return result;
  }

  async start(input: StartResearchJobInput): Promise<ReturnType<ResearchJobManager["snapshot"]>> {
    if (!this.lastSearch) {
      throw new Error("请先搜索论文，再启动批量下载任务。");
    }

    const query = input.query?.trim() || this.lastSearch.query;
    const threshold = clamp(input.similarityThreshold ?? 0.35, 0, 1);
    const concurrency = Math.round(clamp(input.concurrency ?? 1, 1, 4));
    const monitorIntervalSec = Math.round(clamp(input.monitorIntervalSec ?? 120, 10, 300));
    const maxWaitSec = Math.round(clamp(input.maxWaitSec ?? 600, monitorIntervalSec, 3_600));
    const requested = input.indices?.length
      ? new Set(input.indices.map((value) => Math.trunc(value)))
      : undefined;
    const selected = this.lastSearch.results.filter((paper) =>
      requested ? requested.has(paper.index) : paper.similarity >= threshold,
    );

    if (selected.length === 0) {
      throw new Error(
        requested
          ? "所选 index 不属于最近一次搜索结果。"
          : `没有论文达到相似度阈值 ${threshold.toFixed(2)}。`,
      );
    }
    if (selected.length > 50) {
      throw new Error("单个顺序任务最多处理 50 篇论文，以避免触发数据库批量下载限制。");
    }

    const now = new Date().toISOString();
    const job: ResearchJob = {
      id: createJobId(),
      type: "download-and-screen",
      query,
      status: "queued",
      createdAt: now,
      updatedAt: now,
      similarityThreshold: threshold,
      concurrency,
      monitorIntervalSec,
      maxWaitSec,
      items: selected.map((paper) => ({
        index: paper.index,
        title: paper.title,
        similarity: paper.similarity,
        status: "queued",
        attempt: 0,
        elapsedSec: 0,
      })),
    };
    this.jobs.set(job.id, job);
    await this.persist(job);
    void this.run(job).catch(async (error) => {
      job.status = "failed";
      job.updatedAt = new Date().toISOString();
      for (const item of job.items.filter((entry) => !this.isTerminal(entry.status))) {
        item.status = "failed";
        item.error = error instanceof Error ? error.message : String(error);
      }
      await this.persist(job);
    });
    return this.snapshot(job);
  }

  get(id: string): ReturnType<ResearchJobManager["snapshot"]> {
    const job = this.jobs.get(id);
    if (!job) throw new Error(`Unknown research job: ${id}`);
    return this.snapshot(job);
  }

  /** Look a job up in memory, then on disk (a job from before a server restart). */
  async find(id: string): Promise<ReturnType<ResearchJobManager["snapshot"]>> {
    const live = this.jobs.get(id);
    if (live) return this.snapshot(live);
    if (/^[\w-]+$/.test(id)) {
      const text = await readFile(path.join(this.jobsDir, `${id}.json`), "utf8").catch(() => undefined);
      if (text) {
        const stored = JSON.parse(text) as ReturnType<ResearchJobManager["snapshot"]>;
        const running = !["completed", "completed_with_attention", "failed"].includes(stored.status);
        return running ? { ...stored, interrupted: true } : stored;
      }
    }
    throw new Error(`Unknown research job: ${id}. Call nus_list_jobs to see the known jobs.`);
  }

  /** Jobs in memory plus jobs persisted by earlier server processes, newest first. */
  async listAll(limit = 20): Promise<Array<ReturnType<ResearchJobManager["snapshot"]>>> {
    const byId = new Map<string, ReturnType<ResearchJobManager["snapshot"]>>();
    const names = await readdir(this.jobsDir).catch(() => [] as string[]);
    const recent = names.filter((name) => name.endsWith(".json")).sort().reverse().slice(0, limit);
    for (const name of recent) {
      const job = await this.find(name.slice(0, -5)).catch(() => undefined);
      if (job) byId.set(job.id, job);
    }
    for (const job of this.jobs.values()) byId.set(job.id, this.snapshot(job));
    return [...byId.values()].sort((a, b) => b.createdAt.localeCompare(a.createdAt)).slice(0, limit);
  }

  list(): Array<ReturnType<ResearchJobManager["snapshot"]>> {
    return [...this.jobs.values()]
      .sort((a, b) => b.createdAt.localeCompare(a.createdAt))
      .map((job) => this.snapshot(job));
  }

  private async run(job: ResearchJob): Promise<void> {
    job.status = "running";
    job.updatedAt = new Date().toISOString();
    await this.persist(job);

    const batch = await this.browser.downloadMany(
      job.items.map((item) => item.index),
      {
        concurrency: job.concurrency,
        monitorIntervalSec: job.monitorIntervalSec,
        maxWaitSec: job.maxWaitSec,
        closePagesOnSuccess: true,
        onStatus: async (event) => {
          const item = job.items.find((entry) => entry.index === event.index);
          if (!item) return;
          item.status = event.phase;
          item.attempt = event.attempt;
          item.elapsedSec = event.elapsedSec;
          item.message = event.message;
          item.url = event.url;
          const result = event.result as Record<string, unknown> | undefined;
          if (typeof result?.path === "string") item.path = result.path;
          if (typeof result?.articleUrl === "string") item.url = result.articleUrl;
          job.updatedAt = new Date().toISOString();
          await this.persist(job);
        },
      },
    );

    for (const batchItem of batch.items) {
      const item = job.items.find((entry) => entry.index === batchItem.index);
      if (!item) continue;
      item.attempt = batchItem.attempts;
      item.elapsedSec = batchItem.elapsedSec;
      const result = batchItem.result as Record<string, unknown>;
      if (typeof result?.path === "string") item.path = result.path;
      if (batchItem.status === "manual_required") item.status = "manual_required";
      else if (batchItem.status === "failed") {
        item.status = "failed";
        item.error = typeof result?.error === "string" ? result.error : "Download failed.";
      } else item.status = "downloaded";
    }
    await this.persist(job);

    const analyzable = job.items.filter((item) => item.status === "downloaded" && item.path);
    await this.mapWithConcurrency(analyzable, Math.min(2, job.concurrency), async (item) => {
      item.status = "analyzing";
      item.message = "正在提取 PDF 的摘要、方法、结果与结论";
      job.updatedAt = new Date().toISOString();
      await this.persist(job);
      try {
        item.analysis = await analyzePdf(item.path!, job.query, path.join(this.config.dataRoot, "analysis"));
        item.status = "completed";
        item.message = "下载与筛查完成";
      } catch (error) {
        item.status = "analysis_failed";
        item.error = error instanceof Error ? error.message : String(error);
      }
      job.updatedAt = new Date().toISOString();
      await this.persist(job);
    });

    job.completedAt = new Date().toISOString();
    job.updatedAt = job.completedAt;
    job.status = job.items.some((item) =>
      ["manual_required", "analysis_failed", "failed"].includes(item.status),
    )
      ? "completed_with_attention"
      : "completed";
    await this.persist(job);
  }

  private isTerminal(status: ResearchItemStatus): boolean {
    return ["completed", "manual_required", "analysis_failed", "failed"].includes(status);
  }

  private snapshot(job: ResearchJob) {
    const completed = job.items.filter((item) => item.status === "completed").length;
    const failed = job.items.filter((item) => ["failed", "analysis_failed"].includes(item.status)).length;
    const waiting = job.items.filter((item) =>
      ["waiting_for_access", "manual_required"].includes(item.status),
    ).length;
    const terminal = completed + failed + job.items.filter((item) => item.status === "manual_required").length;
    return {
      ...job,
      total: job.items.length,
      completed,
      failed,
      waiting,
      progress: job.items.length ? terminal / job.items.length : 0,
      items: job.items.map((item) => ({ ...item })),
    };
  }

  private async persist(job: ResearchJob): Promise<void> {
    const previous = this.persistQueues.get(job.id) ?? Promise.resolve();
    const pending = previous.catch(() => undefined).then(async () => {
      await mkdir(this.jobsDir, { recursive: true });
      const target = path.join(this.jobsDir, `${job.id}.json`);
      await writeFile(target, JSON.stringify(this.snapshot(job), null, 2), "utf8");
    });
    this.persistQueues.set(job.id, pending);
    try {
      await pending;
    } finally {
      if (this.persistQueues.get(job.id) === pending) this.persistQueues.delete(job.id);
    }
  }

  private async mapWithConcurrency<T>(
    items: T[],
    concurrency: number,
    operation: (item: T) => Promise<void>,
  ): Promise<void> {
    let cursor = 0;
    const workers = Array.from({ length: Math.min(concurrency, items.length) }, async () => {
      while (cursor < items.length) {
        const item = items[cursor++];
        await operation(item);
      }
    });
    await Promise.all(workers);
  }
}
