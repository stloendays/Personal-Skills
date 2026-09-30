import { mkdir, readFile, readdir, stat, writeFile } from "node:fs/promises";
import path from "node:path";

export type ManifestStatus = "downloaded" | "manual_required" | "failed" | "skipped";

export interface ManifestRow {
  no: string;
  reference: string;
  target: string;
  filename: string;
}

export interface ManifestItemResult {
  no: string;
  status: ManifestStatus;
  bytes?: number;
  file?: string;
  target: string;
  note: string;
}

export interface ManifestSummary {
  total: number;
  downloaded: number;
  manualRequired: number;
  failed: number;
  skipped: number;
  /** Set when a dead browser ended the run before the last row. */
  aborted?: string;
}

export interface ManifestRunResult {
  reportPath: string;
  summary: ManifestSummary;
  items: ManifestItemResult[];
}

export type ManifestRunState = "running" | "completed" | "aborted" | "failed";

export interface ManifestRunSnapshot extends ManifestRunResult {
  runId: string;
  state: ManifestRunState;
  startedAt: string;
  updatedAt: string;
  completedAt?: string;
  /** The row being worked on right now, so a poll shows live progress. */
  current?: { no: string; target: string };
  error?: string;
  /** Folder the row files are written to, so a reader can build full paths. */
  downloadDir?: string;
  /** Set when a run read back from disk was still running as the server stopped. */
  interrupted?: boolean;
}

/**
 * Keeps manifest runs pollable.
 *
 * A 17-row manifest takes far longer than one tool call should block for, so a
 * run is started once and then observed. Each poll returns the rows finished so
 * far and the row in flight, which is also what lets a caller decide to stop
 * rather than wait blindly.
 */
export class ManifestRunner {
  private readonly runs = new Map<string, ManifestRunSnapshot>();
  private sequence = 0;

  /**
   * @param persistDir When set, every snapshot change is written here so a run
   * can still be read after the server restarts.
   */
  constructor(private readonly persistDir?: string) {}

  private persist(snapshot: ManifestRunSnapshot): void {
    if (!this.persistDir) return;
    const dir = this.persistDir;
    void mkdir(dir, { recursive: true })
      .then(() => writeFile(path.join(dir, `${snapshot.runId}.json`), JSON.stringify(snapshot, null, 2), "utf8"))
      .catch(() => undefined);
  }

  start(options: RunManifestOptions): ManifestRunSnapshot {
    const runId = `manifest-${Date.now().toString(36)}-${(this.sequence += 1)}`;
    const now = new Date().toISOString();
    const snapshot: ManifestRunSnapshot = {
      runId,
      state: "running",
      startedAt: now,
      updatedAt: now,
      reportPath: options.reportPath,
      downloadDir: options.downloadDir,
      summary: {
        total: options.rows.length,
        downloaded: 0,
        manualRequired: 0,
        failed: 0,
        skipped: 0,
      },
      items: [],
    };
    this.runs.set(runId, snapshot);
    this.persist(snapshot);

    void runManifest({
      ...options,
      onBeforeItem: (row) => {
        snapshot.current = { no: row.no, target: row.target };
        snapshot.updatedAt = new Date().toISOString();
        this.persist(snapshot);
      },
      onItem: async (item) => {
        snapshot.items.push(item);
        snapshot.updatedAt = new Date().toISOString();
        this.persist(snapshot);
        await options.onItem?.(item);
      },
    })
      .then((result) => {
        snapshot.summary = result.summary;
        snapshot.items = result.items;
        snapshot.state = result.summary.aborted ? "aborted" : "completed";
      })
      .catch((error: unknown) => {
        snapshot.state = "failed";
        snapshot.error = error instanceof Error ? error.message : String(error);
      })
      .finally(() => {
        snapshot.current = undefined;
        snapshot.completedAt = new Date().toISOString();
        snapshot.updatedAt = snapshot.completedAt;
        this.persist(snapshot);
      });

    return snapshot;
  }

  get(runId: string): ManifestRunSnapshot {
    const run = this.runs.get(runId);
    if (!run) throw new Error(`Unknown manifest run ${runId}.`);
    return run;
  }

  list(): ManifestRunSnapshot[] {
    return [...this.runs.values()];
  }

  /** Look a run up in memory, then on disk (a run from before a server restart). */
  async find(runId: string): Promise<ManifestRunSnapshot> {
    const live = this.runs.get(runId);
    if (live) return live;
    if (this.persistDir && /^[\w-]+$/.test(runId)) {
      const text = await readFile(path.join(this.persistDir, `${runId}.json`), "utf8").catch(() => undefined);
      if (text) {
        const stored = JSON.parse(text) as ManifestRunSnapshot;
        return stored.state === "running" ? { ...stored, interrupted: true, current: undefined } : stored;
      }
    }
    throw new Error(`Unknown manifest run ${runId}.`);
  }

  /** Runs in memory plus runs persisted by earlier server processes, newest first. */
  async listAll(limit = 20): Promise<ManifestRunSnapshot[]> {
    const byId = new Map<string, ManifestRunSnapshot>();
    if (this.persistDir) {
      const names = await readdir(this.persistDir).catch(() => [] as string[]);
      for (const name of names.filter((entry) => entry.endsWith(".json"))) {
        const run = await this.find(name.slice(0, -5)).catch(() => undefined);
        if (run) byId.set(run.runId, run);
      }
    }
    for (const run of this.runs.values()) byId.set(run.runId, run);
    return [...byId.values()].sort((a, b) => b.startedAt.localeCompare(a.startedAt)).slice(0, limit);
  }
}

/** What one acquisition attempt reports back, from either the MCP or the GUI API. */
export interface ManifestDownload {
  downloaded?: boolean;
  bytes?: number;
  path?: string;
  sourceUrl?: string;
  resolvedVia?: string;
  instruction?: string;
  url?: string;
  title?: string;
}

export interface RunManifestOptions {
  rows: ManifestRow[];
  downloadDir: string;
  reportPath: string;
  /** Re-fetch rows whose output file already exists. */
  force?: boolean;
  download: (row: ManifestRow) => Promise<ManifestDownload>;
  /** Fired as a row starts, so a poller can show the row in flight. */
  onBeforeItem?: (row: ManifestRow) => void | Promise<void>;
  onItem?: (item: ManifestItemResult) => void | Promise<void>;
}

/** Minimal RFC 4180 reader: quoted fields, embedded commas and doubled quotes. */
export function parseCsv(text: string): string[][] {
  const rows: string[][] = [];
  let row: string[] = [];
  let field = "";
  let quoted = false;
  for (let at = 0; at < text.length; at += 1) {
    const char = text[at];
    if (quoted) {
      if (char === '"') {
        if (text[at + 1] === '"') {
          field += '"';
          at += 1;
        } else quoted = false;
      } else field += char;
      continue;
    }
    if (char === '"') quoted = true;
    else if (char === ",") {
      row.push(field);
      field = "";
    } else if (char === "\n") {
      row.push(field);
      rows.push(row);
      row = [];
      field = "";
    } else if (char !== "\r") field += char;
  }
  if (field || row.length > 0) {
    row.push(field);
    rows.push(row);
  }
  return rows.filter((entry) => entry.some((cell) => cell.trim() !== ""));
}

export function toCsv(rows: Array<Array<string | number | undefined>>): string {
  return rows
    .map((row) => row.map((cell) => `"${String(cell ?? "").replace(/"/g, '""')}"`).join(","))
    .join("\n");
}

/** First author surname + year, so a filename sorts next to the citation it came from. */
export function shortLabel(reference: string): string {
  const author = /^([A-Z][A-Za-z'’-]+)/.exec(reference.trim())?.[1];
  const year = /\b(19|20)\d{2}\b/.exec(reference)?.[0];
  return [author, year].filter(Boolean).join("");
}

/** Read a reference manifest. Rows without a DOI/URL are kept so the report covers every input line. */
export function readManifestRows(text: string): ManifestRow[] {
  const rows = parseCsv(text);
  if (rows.length === 0) throw new Error("The manifest is empty.");
  const header = rows[0]!.map((cell) => cell.trim().toLowerCase());
  const column = (...names: string[]): number => header.findIndex((cell) => names.includes(cell));
  const noAt = column("no", "#", "index");
  const refAt = column("reference", "citation");
  const targetAt = column("doi_or_url", "doi", "url");
  if (targetAt < 0) {
    throw new Error(`No DOI/URL column in the manifest. Header: ${rows[0]!.join(", ")}`);
  }

  return rows.slice(1).map((row, offset) => {
    const no = (noAt >= 0 ? row[noAt] : "")?.trim() || String(offset + 1);
    const reference = (refAt >= 0 ? row[refAt] : "")?.trim() || "";
    const label = shortLabel(reference);
    return {
      no,
      reference,
      target: (row[targetAt] || "").trim(),
      filename: `${no.padStart(2, "0")}${label ? `_${label}` : ""}.pdf`,
    };
  });
}

/** A dead browser fails every remaining row the same way; stop instead of repeating it. */
function isBrowserFailure(message: string): boolean {
  return /Cannot start the NUS browser profile|browser has been closed|Target page, context/i.test(
    message,
  );
}

/**
 * Walk a manifest one row at a time.
 *
 * The report is rewritten after every row and an existing output file counts as
 * done, so a run that is stopped part-way keeps what it finished and the next
 * pass resumes instead of starting over.
 */
export async function runManifest(options: RunManifestOptions): Promise<ManifestRunResult> {
  const { rows, downloadDir, reportPath, force = false, download, onBeforeItem, onItem } = options;
  const items: ManifestItemResult[] = [];
  const summary: ManifestSummary = {
    total: rows.length,
    downloaded: 0,
    manualRequired: 0,
    failed: 0,
    skipped: 0,
  };

  const flush = async (): Promise<void> => {
    const table: Array<Array<string | number | undefined>> = [
      ["No", "Status", "Bytes", "File", "Target", "Note"],
      ...items.map((item) => [item.no, item.status, item.bytes, item.file, item.target, item.note]),
    ];
    await writeFile(reportPath, `${toCsv(table)}\n`, "utf8");
  };

  const record = async (item: ManifestItemResult): Promise<void> => {
    items.push(item);
    await flush();
    await onItem?.(item);
  };

  let consecutiveBrowserFailures = 0;
  for (const row of rows) {
    await onBeforeItem?.(row);
    if (!row.target) {
      summary.skipped += 1;
      await record({
        no: row.no,
        status: "skipped",
        target: "",
        note: "manifest row has no DOI or URL",
      });
      continue;
    }

    if (!force) {
      const existing = await stat(path.join(downloadDir, row.filename)).catch(() => undefined);
      if (existing?.isFile() && existing.size > 0) {
        summary.downloaded += 1;
        await record({
          no: row.no,
          status: "downloaded",
          bytes: existing.size,
          file: row.filename,
          target: row.target,
          note: "already on disk, skipped",
        });
        continue;
      }
    }

    try {
      const result = await download(row);
      consecutiveBrowserFailures = 0;
      if (result.downloaded) {
        summary.downloaded += 1;
        await record({
          no: row.no,
          status: "downloaded",
          bytes: result.bytes,
          file: result.path ? path.basename(result.path) : row.filename,
          target: result.sourceUrl ?? row.target,
          note: `via ${result.resolvedVia ?? "unknown"}`,
        });
      } else {
        summary.manualRequired += 1;
        await record({
          no: row.no,
          status: "manual_required",
          target: result.url ?? row.target,
          note: result.instruction ?? result.title ?? "no PDF reached",
        });
      }
    } catch (error) {
      const message = (error instanceof Error ? error.message : String(error)).split("\n")[0]!;
      summary.failed += 1;
      await record({ no: row.no, status: "failed", target: row.target, note: message });
      if (!isBrowserFailure(message)) {
        consecutiveBrowserFailures = 0;
        continue;
      }
      consecutiveBrowserFailures += 1;
      if (consecutiveBrowserFailures >= 2) {
        summary.aborted =
          "The browser session is unusable; remaining rows were not attempted. Restart the server and run again to resume.";
        await flush();
        break;
      }
    }
  }

  await flush();
  return { reportPath, summary, items };
}
