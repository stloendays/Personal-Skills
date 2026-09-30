import assert from "node:assert/strict";
import { mkdtemp, writeFile } from "node:fs/promises";
import os from "node:os";
import path from "node:path";
import test from "node:test";
import { compactJob, compactManifest, isDone, jobNeedsUser, preview, type JobLike } from "./agent-view.js";
import { ManifestRunner } from "./manifest.js";
import { hyphenateProxyHost, isAuthEndpointUrl, isBotChallengePage, pointsToOtherArticle } from "./utils.js";

function job(overrides: Partial<JobLike> = {}): JobLike {
  return {
    id: "research-1",
    query: "ceria",
    status: "running",
    createdAt: "2026-09-30T00:00:00.000Z",
    updatedAt: "2026-09-30T00:00:01.000Z",
    total: 1,
    completed: 0,
    failed: 0,
    waiting: 0,
    progress: 0,
    items: [{ index: 1, title: "A", status: "downloading" }],
    ...overrides,
  };
}

test("preview flattens whitespace and clips long text", () => {
  assert.equal(preview("a\n\n b"), "a b");
  assert.equal(preview("x".repeat(20), 5), "xxxxx…");
  assert.equal(preview(undefined), undefined);
});

test("jobNeedsUser is true only for a login wait on a running job", () => {
  const login = { index: 1, title: "A", status: "waiting_for_access", message: "Waiting for NUS/publisher login or MFA in 120s" };
  const noPdf = { index: 1, title: "A", status: "waiting_for_access", message: "No downloadable PDF yet; checking the page again in 120s" };
  assert.equal(jobNeedsUser(job({ items: [login] })), true);
  assert.equal(jobNeedsUser(job({ items: [noPdf] })), false);
  assert.equal(jobNeedsUser(job({ status: "completed_with_attention", items: [login] })), false);
});

test("compactJob drops full sections but keeps paths and a preview", () => {
  const analysis = {
    sourcePath: "D:\\x.pdf",
    jsonPath: "D:\\x.analysis.json",
    analyzedAt: "",
    pageCount: 1,
    analyzedPages: 1,
    fullTextCharacters: 10,
    abstract: "y".repeat(5_000),
    methods: "m".repeat(5_000),
    keywords: [],
    warnings: [],
  };
  const view = compactJob(
    job({ status: "completed", items: [{ index: 1, title: "A", status: "completed", path: "D:\\x.pdf", analysis }] }),
  );
  const item = view.items[0] as { analysisJson?: string; abstract?: string };
  assert.equal(item.analysisJson, "D:\\x.analysis.json");
  assert.ok(item.abstract!.length < 400);
  assert.ok(!JSON.stringify(view).includes("mmmm"));
  assert.match(String(view.nextStep), /downloaded and screened/);
});

test("compactJob flags an interrupted job", () => {
  const view = compactJob(job({ interrupted: true }));
  assert.equal(view.interrupted, true);
  assert.equal(view.status, "interrupted");
  assert.match(String(view.nextStep), /restarted/);
});

test("isDone covers both job kinds", () => {
  for (const state of ["completed", "completed_with_attention", "failed", "aborted", "interrupted"]) {
    assert.equal(isDone(state), true);
  }
  assert.equal(isDone("running"), false);
});

test("ManifestRunner persists runs and reads them back after a restart", async () => {
  const dir = await mkdtemp(path.join(os.tmpdir(), "nus-manifest-"));
  const downloadDir = await mkdtemp(path.join(os.tmpdir(), "nus-downloads-"));
  const runner = new ManifestRunner(dir);
  const started = runner.start({
    rows: [{ no: "1", reference: "r", target: "10.1000/x", filename: "x.pdf" }],
    downloadDir,
    reportPath: path.join(dir, "report.csv"),
    download: async () => ({ downloaded: true, bytes: 10, path: path.join(downloadDir, "x.pdf"), resolvedVia: "nus-ezproxy" }),
  });
  for (let i = 0; i < 50 && started.state === "running"; i += 1) await new Promise((r) => setTimeout(r, 20));
  await new Promise((r) => setTimeout(r, 100));

  const fresh = new ManifestRunner(dir);
  const run = await fresh.find(started.runId);
  assert.equal(run.state, "completed");
  assert.equal(run.summary.downloaded, 1);
  const view = compactManifest(run);
  assert.equal((view.items[0] as { path?: string }).path, path.join(downloadDir, "x.pdf"));
  assert.equal((await fresh.listAll()).length, 1);
});

test("a run persisted mid-flight reads back as interrupted", async () => {
  const dir = await mkdtemp(path.join(os.tmpdir(), "nus-manifest-"));
  await writeFile(
    path.join(dir, "manifest-abc-1.json"),
    JSON.stringify({
      runId: "manifest-abc-1",
      state: "running",
      startedAt: "t",
      updatedAt: "t",
      reportPath: "r",
      summary: { total: 2, downloaded: 1, manualRequired: 0, failed: 0, skipped: 0 },
      items: [],
      current: { no: "2", target: "x" },
    }),
  );
  const run = await new ManifestRunner(dir).find("manifest-abc-1");
  assert.equal(run.interrupted, true);
  assert.equal(compactManifest(run).status, "interrupted");
  await assert.rejects(new ManifestRunner(dir).find("../escape"), /Unknown manifest run/);
});

test("pointsToOtherArticle rejects PDF links of cited papers", () => {
  const page = "https://www-sciencedirect-com.libproxy1.nus.edu.sg/science/article/pii/S0039602813002732";
  assert.equal(pointsToOtherArticle("/science/article/pii/S0926860X0100535X/pdfft?md5=1", page), true);
  assert.equal(pointsToOtherArticle("/science/article/pii/S0039602813002732/pdfft?md5=1", page), false);
  assert.equal(pointsToOtherArticle("/doi/pdf/10.1021/jacs.5b01234", "https://pubs.acs.org/doi/10.1021/jacs.5b01234"), false);
  assert.equal(pointsToOtherArticle("/doi/pdf/10.1021/jacs.9b99999", "https://pubs.acs.org/doi/10.1021/jacs.5b01234"), true);
  assert.equal(pointsToOtherArticle("/pdf", "https://example.org/article/1"), false);
});

test("isAuthEndpointUrl does not treat author paths as login", () => {
  assert.equal(isAuthEndpointUrl("https://pubs.acs.org/action/doSearch?field1=AllField&author=x"), false);
  assert.equal(isAuthEndpointUrl("https://pubs.acs.org/author/Smith"), false);
  assert.equal(isAuthEndpointUrl("https://login.libproxy1.nus.edu.sg/login?url=x"), true);
  assert.equal(isAuthEndpointUrl("https://vafs.u.nus.edu/adfs/ls/"), true);
});

test("isBotChallengePage recognises publisher bot checks only", () => {
  assert.equal(isBotChallengePage("Ceria nanoclusters - ScienceDirect", "https://www-sciencedirect-com.libproxy1.nus.edu.sg/science/article/pii/S0039602816300231?ref=cra_js_challenge&fr=RR-16"), true);
  assert.equal(isBotChallengePage("请稍候…", "https://pubs.aip.org/jcp/article/151/18/184703"), true);
  assert.equal(isBotChallengePage("Just a moment...", "https://www.science.org/doi/10.1126/science.1191778"), true);
  assert.equal(isBotChallengePage("Ceria nanoclusters - ScienceDirect", "https://www.sciencedirect.com/science/article/pii/S0039602816300231"), false);
  assert.equal(isBotChallengePage("Article", "https://example.org/a", "Please sign in to continue"), false);
});

test("hyphenateProxyHost rewrites only dotted proxy hosts", () => {
  const origin = "https://libproxy1.nus.edu.sg";
  assert.equal(
    hyphenateProxyHost(origin, "https://pubs.aip.org.libproxy1.nus.edu.sg/jcp/article/151/18/184703"),
    "https://pubs-aip-org.libproxy1.nus.edu.sg/jcp/article/151/18/184703",
  );
  assert.equal(hyphenateProxyHost(origin, "https://pubs-aip-org.libproxy1.nus.edu.sg/x"), undefined);
  assert.equal(hyphenateProxyHost(origin, "https://pubs.aip.org/x"), undefined);
});
