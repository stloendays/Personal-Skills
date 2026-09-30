export type BatchDownloadPhase =
  | "queued"
  | "starting"
  | "navigating"
  | "automating"
  | "searching_pdf"
  | "waiting_for_access"
  | "downloading"
  | "downloaded"
  | "manual_required"
  | "failed";

export interface BatchDownloadInput {
  index: number;
  filename?: string;
}

export interface BatchDownloadStatus {
  index: number;
  title: string;
  phase: BatchDownloadPhase;
  attempt: number;
  elapsedSec: number;
  message?: string;
  url?: string;
  result?: Record<string, unknown>;
}

export interface BatchDownloadOptions {
  /** Number of papers processed concurrently. Values are clamped to 1..4. */
  concurrency?: number;
  /** How often a login/manual page is re-checked. Defaults to 2 minutes. */
  monitorIntervalSec?: number;
  /** Maximum time spent waiting for each paper. Defaults to 10 minutes. */
  maxWaitSec?: number;
  /** Close pages belonging to a successfully downloaded paper. Defaults to true. */
  closePagesOnSuccess?: boolean;
  onStatus?: (status: BatchDownloadStatus) => void | Promise<void>;
}

export interface BatchDownloadItemResult {
  index: number;
  title: string;
  status: "downloaded" | "manual_required" | "failed";
  attempts: number;
  elapsedSec: number;
  result: Record<string, unknown>;
}

export interface BatchDownloadResult {
  startedAt: string;
  completedAt: string;
  summary: {
    total: number;
    downloaded: number;
    manualRequired: number;
    failed: number;
  };
  items: BatchDownloadItemResult[];
}
