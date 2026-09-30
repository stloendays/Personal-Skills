import { mkdir, readFile, stat, writeFile } from "node:fs/promises";
import path from "node:path";
import type {
  APIResponse,
  BrowserContext,
  Download,
  Locator,
  Page,
  Response,
} from "playwright";
import type { AppConfig } from "./config.js";
import type {
  BatchDownloadInput,
  BatchDownloadItemResult,
  BatchDownloadOptions,
  BatchDownloadPhase,
  BatchDownloadResult,
} from "./batch-types.js";
import { loadPublisherTemplates, type PublisherTemplates } from "./publisher-templates.js";
import {
  buildSearchUrl,
  extractDoi,
  filenameFromDisposition,
  hasPdfSignature,
  hyphenateProxyHost,
  isTrustedSummonLink,
  isNusEresourcesIdentityGate,
  isNusAdfsSignInPage,
  isNusProxiedUrl,
  isAuthEndpointUrl,
  isBotChallengePage,
  isBrowserSessionLost,
  isLikelySignInPage,
  isSafeExternalHttpUrl,
  nusProxyUrl,
  pathInside,
  pointsToOtherArticle,
  referenceTargetUrl,
  sanitizeFilename,
  scoreFullTextCandidate,
  scoreNusCurrentStudentControl,
  scoreStudentAccessControl,
  type SearchOptions,
} from "./utils.js";

const NUSEARCH_HOME = "https://nus.summon.serialssolutions.com";

export interface PaperResult {
  index: number;
  resultNumber?: number;
  title: string;
  authors?: string;
  publication?: string;
  snippet?: string;
  contentType?: string;
  recordId?: string;
  accessLabel?: string;
  hasOnlineAccess: boolean;
}

export interface StoredPaper extends PaperResult {
  accessUrl?: string;
}

interface PageState {
  url: string;
  title: string;
  likelyLoginPage: boolean;
  likelyAccessDenied: boolean;
  likelyBotChallenge: boolean;
  likelyNusAccessChoicePage: boolean;
  likelyNusAdfsSignInPage: boolean;
  pdfCandidates: Array<{ text: string; url: string }>;
}

interface AccessAutomationResult {
  page: Page;
  actions: string[];
}

export class NusBrowser {
  private context?: BrowserContext;
  private page?: Page;
  private lastResults: StoredPaper[] = [];
  private queue: Promise<unknown> = Promise.resolve();
  private templatesPromise?: Promise<PublisherTemplates>;
  private readonly submittedCredentialPages = new WeakSet<Page>();
  private readonly preparedDownloadPages = new WeakMap<Page, string>();
  private readonly reloadedPdfPages = new WeakMap<Page, string>();
  private proxyProbePage?: Page;

  constructor(private readonly config: AppConfig) {}

  private publisherTemplates(): Promise<PublisherTemplates> {
    this.templatesPromise ||= loadPublisherTemplates(this.config.dataRoot);
    return this.templatesPromise;
  }

  private async exclusive<T>(operation: () => Promise<T>): Promise<T> {
    const previous = this.queue;
    let release!: () => void;
    this.queue = new Promise<void>((resolve) => {
      release = resolve;
    });
    await previous.catch(() => undefined);
    try {
      return await operation();
    } finally {
      release();
    }
  }

  private async ensureStarted(): Promise<{ context: BrowserContext; page: Page }> {
    if (this.context) {
      if (this.page && !this.page.isClosed()) {
        return { context: this.context, page: this.page };
      }
      // Only the page died. The profile is single-use, so relaunching here would
      // hit Chromium's singleton lock and poison every later call; reuse the
      // live context instead and open a fresh page on it.
      const reusable = this.context.pages().find((page) => !page.isClosed());
      const page = reusable ?? (await this.context.newPage().catch(() => undefined));
      if (page) {
        this.page = page;
        return { context: this.context, page };
      }
      // The context itself is gone. Close it before relaunching, otherwise the
      // orphaned Chromium keeps the profile and the new launch hits the
      // singleton lock.
      await this.context.close().catch(() => undefined);
      this.context = undefined;
      this.page = undefined;
    }

    await Promise.all([
      mkdir(this.config.dataRoot, { recursive: true }),
      mkdir(this.config.profileDir, { recursive: true }),
      mkdir(this.config.downloadDir, { recursive: true }),
      mkdir(this.config.downloadStagingDir, { recursive: true }),
      mkdir(this.config.browsersDir, { recursive: true }),
    ]);
    process.env.PLAYWRIGHT_BROWSERS_PATH ||= this.config.browsersDir;
    const { chromium } = await import("playwright");

    // Do not even try to launch on a profile another live server holds: a second
    // Chromium on the same user-data-dir hands its request to the running one
    // and exits, which opens stray tabs in, and disturbs, that other session.
    const holder = await this.profileOwner();
    if (holder && (await stat(path.join(this.config.profileDir, "lockfile")).then(() => true, () => false))) {
      throw new Error(
        `Cannot start the NUS browser profile at ${this.config.profileDir}. ` +
          `It is held by another NUS Library process (pid ${holder.pid}, ${holder.program}, since ${holder.startedAt}): ` +
          "another Claude/Codex session's MCP server or the GUI. Only one process can use the profile; " +
          "ask the user to close that session or the GUI window, then retry.",
      );
    }

    let context: BrowserContext;
    try {
      context = await chromium.launchPersistentContext(this.config.profileDir, {
        headless: this.config.headless,
        acceptDownloads: true,
        // Chromium's raw artifacts are GUID-named and extension-less. Keep them
        // out of the results folder so it only ever holds named PDFs.
        downloadsPath: this.config.downloadStagingDir,
        viewport: this.config.headless ? { width: 1440, height: 1000 } : null,
        args: this.config.headless ? [] : ["--start-maximized"],
      });
    } catch (error) {
      const owner = await this.profileOwner();
      throw new Error(
        `Cannot start the NUS browser profile at ${this.config.profileDir}. ` +
          (owner
            ? `It is held by another NUS Library process (pid ${owner.pid}, ${owner.program}, since ${owner.startedAt}): ` +
              "another Claude/Codex session's MCP server or the GUI. Only one process can use the profile; " +
              "ask the user to close that session or the GUI window, then retry. "
            : "Close any other NUS Library MCP browser and try again. ") +
          String(error),
      );
    }

    this.context = context;
    // A window closed by the user ends the context; forget it so the next call relaunches.
    context.on("close", () => {
      if (this.context === context) {
        this.context = undefined;
        this.page = undefined;
      }
    });
    await writeFile(
      this.ownerFile(),
      JSON.stringify({
        pid: process.pid,
        program: path.basename(process.argv[1] || "node"),
        startedAt: new Date().toISOString(),
      }),
      "utf8",
    ).catch(() => undefined);
    this.page = context.pages()[0] || (await context.newPage());
    return { context, page: this.page };
  }

  private ownerFile(): string {
    return path.join(this.config.dataRoot, "browser-owner.json");
  }

  /** The other live process that last opened the profile, if any. */
  private async profileOwner(): Promise<{ pid: number; program: string; startedAt: string } | undefined> {
    const text = await readFile(this.ownerFile(), "utf8").catch(() => undefined);
    if (!text) return undefined;
    try {
      const owner = JSON.parse(text) as { pid: number; program: string; startedAt: string };
      if (owner.pid === process.pid) return undefined;
      process.kill(owner.pid, 0);
      return owner;
    } catch {
      return undefined;
    }
  }

  /**
   * Run a browser operation, and if the Chromium session died under it (the
   * user closed the window, or Chromium crashed), relaunch once and retry.
   * Callers must already hold the browser queue.
   */
  private async recovering<T>(operation: () => Promise<T>): Promise<T> {
    try {
      return await operation();
    } catch (error) {
      const message = error instanceof Error ? error.message : String(error);
      if (!isBrowserSessionLost(error) || /Cannot start the NUS browser profile/.test(message)) throw error;
      await this.context?.close().catch(() => undefined);
      this.context = undefined;
      this.page = undefined;
      return operation();
    }
  }

  async startLogin(): Promise<Record<string, unknown>> {
    return this.exclusive(() => this.recovering(async () => {
      const { page } = await this.ensureStarted();
      await page.goto(NUSEARCH_HOME, { waitUntil: "domcontentloaded", timeout: 90_000 });
      await page.waitForTimeout(2_000);

      const login = page.getByText(/^Log in$/i).filter({ visible: true }).first();
      if ((await login.count()) > 0) {
        await login.click({ timeout: 10_000 }).catch(() => undefined);
        await page.waitForTimeout(1_000);
      }
      await page.bringToFront();
      return {
        browserOpened: true,
        headless: this.config.headless,
        url: page.url(),
        profileDir: this.config.profileDir,
        instruction:
          "请在打开的浏览器里自行完成 NUS 登录和 MFA。完成后调用 nus_auth_status；不要把密码发给 MCP。",
      };
    }));
  }

  async authStatus(): Promise<Record<string, unknown>> {
    return this.exclusive(() => this.recovering(async () => {
      const { page } = await this.ensureStarted();
      if (page.url() === "about:blank") {
        await page.goto(NUSEARCH_HOME, { waitUntil: "domcontentloaded", timeout: 90_000 });
      }
      const body = (await page.locator("body").innerText().catch(() => "")).slice(0, 20_000);
      const hasLogin = /\bLog in\b/i.test(body);
      const hasLogout = /\bLog out\b|\bSign out\b/i.test(body);
      const onIdentityProvider = isAuthEndpointUrl(page.url()) || /vafs\.u\.nus\.edu/i.test(page.url());
      return {
        status: hasLogout ? "authenticated" : hasLogin || onIdentityProvider ? "not_authenticated" : "unknown",
        url: page.url(),
        title: await page.title(),
        browserOpen: true,
        note:
          "状态通过页面上的登录/退出标识判断；若为 unknown，可直接搜索，受限全文会在访问时再次验证。",
      };
    }));
  }

  async search(
    options: SearchOptions & { limit: number },
  ): Promise<{ query: string; page: number; results: PaperResult[]; resultsUrl: string }> {
    return this.exclusive(() => this.recovering(async () => {
      const { page } = await this.ensureStarted();
      const url = buildSearchUrl(options);
      await page.goto(url, { waitUntil: "domcontentloaded", timeout: 45_000 });
      await page
        .getByText("Done Loading Results", { exact: true })
        .first()
        .waitFor({ state: "attached", timeout: 45_000 });
      await page.waitForTimeout(500);

      const cards = page.locator(".documentSummary");
      const count = Math.min(await cards.count(), options.limit);
      const results: StoredPaper[] = [];
      for (let i = 0; i < count; i += 1) {
        results.push(await this.readCard(cards.nth(i), i + 1));
      }
      this.lastResults = results;
      this.page = page;
      return {
        query: options.query,
        page: options.page,
        results: results.map(({ accessUrl: _accessUrl, ...result }) => result),
        resultsUrl: page.url(),
      };
    }));
  }

  async searchMany(
    options: SearchOptions & { limit: number; maxPages: number; totalLimit?: number },
  ): Promise<{
    query: string;
    page: number;
    pagesFetched: number;
    results: PaperResult[];
    resultsUrl: string;
  }> {
    return this.exclusive(() => this.recovering(async () => {
      const { page } = await this.ensureStarted();
      const maxPages = Math.max(1, Math.min(5, Math.trunc(options.maxPages)));
      const totalLimit = Math.max(
        1,
        Math.min(50, Math.trunc(options.totalLimit ?? 50)),
      );
      const results: StoredPaper[] = [];
      const seen = new Set<string>();
      let pagesFetched = 0;

      for (let offset = 0; offset < maxPages && results.length < totalLimit; offset += 1) {
        const currentPage = options.page + offset;
        const url = buildSearchUrl({ ...options, page: currentPage });
        await page.goto(url, { waitUntil: "domcontentloaded", timeout: 45_000 });
        await page
          .getByText("Done Loading Results", { exact: true })
          .first()
          .waitFor({ state: "attached", timeout: 45_000 });
        await page.waitForTimeout(500);

        const cards = page.locator(".documentSummary");
        const count = Math.min(await cards.count(), options.limit);
        let added = 0;
        for (let index = 0; index < count && results.length < totalLimit; index += 1) {
          const paper = await this.readCard(cards.nth(index), results.length + 1);
          const signature = paper.recordId || `${paper.title}\u0000${paper.authors || ""}`;
          if (seen.has(signature)) continue;
          seen.add(signature);
          results.push(paper);
          added += 1;
        }
        pagesFetched += 1;
        if (count === 0 || added === 0) break;
      }

      this.lastResults = results;
      this.page = page;
      return {
        query: options.query,
        page: options.page,
        pagesFetched,
        results: results.map(({ accessUrl: _accessUrl, ...result }) => result),
        resultsUrl: page.url(),
      };
    }));
  }

  private async readCard(card: Locator, index: number): Promise<StoredPaper> {
    const text = async (selector: string): Promise<string | undefined> => {
      const locator = card.locator(selector).first();
      if ((await locator.count()) === 0) return undefined;
      const value = (await locator.innerText().catch(() => "")).replace(/\s+/g, " ").trim();
      return value || undefined;
    };

    const titleLocator = card.locator(".title h3 a, .title h4 a").first();
    const title = (await titleLocator.innerText()).replace(/\s+/g, " ").trim();
    const access = card.locator(".availability a.summonBtn[href]").first();
    const accessUrl = (await access.count()) > 0 ? await access.getAttribute("href") : undefined;
    const resultNumberRaw = await text(".resultNumber");
    const authorsRaw = await text(".authors[data-aid^='authors-']");
    const accessLabel =
      (await access.getAttribute("aria-label").catch(() => null)) ||
      (await access.getAttribute("title").catch(() => null)) ||
      (await access.innerText().catch(() => ""));

    return {
      index,
      resultNumber: resultNumberRaw ? Number.parseInt(resultNumberRaw, 10) : undefined,
      title,
      authors: authorsRaw?.replace(/^by\s+/i, ""),
      publication: await text(".shortSummary"),
      snippet: await text(".snippet"),
      contentType: await text(".contentType"),
      recordId: (await card.getAttribute("id")) || undefined,
      accessLabel: accessLabel?.replace(/\s+/g, " ").trim() || undefined,
      accessUrl: accessUrl || undefined,
      hasOnlineAccess: Boolean(accessUrl),
    };
  }

  /** The cached result list with access links, for persisting across a server restart. */
  cachedResults(): StoredPaper[] {
    return this.lastResults.map((result) => ({ ...result }));
  }

  /** Restore a persisted result list; untrusted access links are dropped. */
  restoreResults(results: StoredPaper[]): void {
    this.lastResults = results.map((result) =>
      result.accessUrl && !isTrustedSummonLink(result.accessUrl)
        ? { ...result, accessUrl: undefined, hasOnlineAccess: false }
        : { ...result },
    );
  }

  private resultAt(index: number): StoredPaper {
    const result = this.lastResults[index - 1];
    if (!result) {
      throw new Error(
        `No cached result at index ${index}. Call nus_search_papers first, then use an index from that response.`,
      );
    }
    if (!result.accessUrl || !isTrustedSummonLink(result.accessUrl)) {
      throw new Error(`Result ${index} does not expose a trusted online-access link.`);
    }
    return result;
  }

  async openResult(index: number): Promise<Record<string, unknown>> {
    return this.exclusive(() => this.recovering(async () => {
      const result = this.resultAt(index);
      const { context } = await this.ensureStarted();
      let page = await context.newPage();
      await page.goto(result.accessUrl!, { waitUntil: "domcontentloaded", timeout: 90_000 });
      await page.waitForTimeout(2_000);
      const automated = await this.advanceAccessTemplates(page);
      page = automated.page;
      this.page = page;
      return {
        paper: this.publicResult(result),
        automationActions: automated.actions,
        ...(await this.pageState(page)),
      };
    }));
  }

  async downloadResult(
    index: number,
    requestedFilename?: string,
  ): Promise<Record<string, unknown>> {
    return this.exclusive(() => this.recovering(async () => {
      const result = this.resultAt(index);
      return this.downloadFromAccessUrl(
        result.accessUrl!,
        result.title,
        this.publicResult(result),
        requestedFilename,
      );
    }));
  }

  /**
   * Download a paper straight from a DOI or publisher URL, without it having
   * come from a NUSearch+ result list. The request enters through the NUS
   * library proxy first so it is made on the signed-in account's entitlement,
   * and only falls back to a direct hop for hosts the proxy does not serve.
   */
  async downloadByReference(
    target: string,
    title?: string,
    requestedFilename?: string,
    options: { keepPageForManualAction?: boolean } = {},
  ): Promise<Record<string, unknown>> {
    const accessUrl = referenceTargetUrl(target);
    if (!accessUrl) {
      throw new Error(
        `"${target}" is neither a DOI nor a public http(s) URL this server may open.`,
      );
    }
    const label = title?.trim() || extractDoi(accessUrl) || new URL(accessUrl).hostname;
    const paper = { title: label, requestedFrom: target };
    const keepPage = options.keepPageForManualAction !== false;

    return this.exclusive(async () => {
      let { context } = await this.ensureStarted();
      let keep = new Set(context.pages());
      const reclaim = async (): Promise<void> => {
        const pages = context.pages();
        for (const page of pages) {
          // Closing the final page of a persistent context shuts Chromium down,
          // so always leave one alive to anchor the session.
          if (keep.has(page) || context.pages().filter((p) => !p.isClosed()).length <= 1) continue;
          await page.close().catch(() => undefined);
        }
        const survivor = context.pages().find((page) => !page.isClosed());
        if (survivor) this.page = survivor;
      };

      /** Rebuild a lost Chromium session so one crash does not fail the rest of a manifest. */
      const restart = async (): Promise<void> => {
        await this.context?.close().catch(() => undefined);
        this.context = undefined;
        this.page = undefined;
        ({ context } = await this.ensureStarted());
        keep = new Set(context.pages());
      };

      // NUS first. A direct publisher hop arrives as an anonymous visitor, and a
      // licensed article then answers with an abstract page that looks like a
      // clean miss. Entering through the library proxy is what carries the
      // subscription, so the direct route is only a fallback for hosts EZproxy
      // does not serve (government, university and other open pages).
      //
      // The proxy rewrites hostnames, so a doi.org hop has to be resolved to its
      // publisher URL first; otherwise only doi.org itself would be proxied.
      const publisherUrl = await this.resolvePublisherUrl(context, accessUrl);
      const routes = [
        { via: "nus-ezproxy", url: nusProxyUrl(this.config.proxyOrigin, publisherUrl) },
        { via: "direct", url: accessUrl },
      ];

      const automationActions: string[] = [];
      let last: Record<string, unknown> = {};
      for (const route of routes) {
        const runRoute = (): Promise<Record<string, unknown>> =>
          this.downloadFromAccessUrl(
            route.url,
            label,
            { ...paper, resolvedUrl: route.url },
            requestedFilename,
          );
        let attempt: Record<string, unknown>;
        try {
          attempt = await runRoute();
        } catch (error) {
          if (!isBrowserSessionLost(error)) throw error;
          await restart();
          automationActions.push("Browser session was lost; restarted and retried this route");
          attempt = await runRoute();
        }
        automationActions.push(
          ...(Array.isArray(attempt.automationActions) ? (attempt.automationActions as string[]) : []),
        );
        if (attempt.downloaded) {
          return { ...attempt, automationActions, resolvedVia: route.via };
        }
        automationActions.push(`${route.via} route returned no PDF`);
        last = attempt;
        // An anonymous direct hop meets the same bot check without the entitlement.
        if (attempt.botCheck) {
          return { ...attempt, automationActions, resolvedVia: "none" };
        }
        const isFinalRoute = route === routes[routes.length - 1];
        if (!isFinalRoute || !keepPage || !last.requiresManualAction) await reclaim();
      }
      return { ...last, automationActions, resolvedVia: "none" };
    });
  }

  /** Resolve a doi.org hop to its publisher URL so the proxy can rewrite that host. */
  private async resolvePublisherUrl(context: BrowserContext, url: string): Promise<string> {
    if (!/^https?:\/\/(?:dx\.)?doi\.org\//i.test(url)) return url;
    const response = await context.request
      .get(url, { maxRedirects: 10, timeout: 60_000, failOnStatusCode: false })
      .catch(() => undefined);
    const resolved = response?.url();
    return resolved && isSafeExternalHttpUrl(resolved) ? resolved : url;
  }

  /**
   * Confirm the library proxy recognises the signed-in NUS account. A direct
   * publisher fetch can succeed anonymously and still look healthy, so a batch
   * checks this explicitly before committing to a route.
   */
  async nusProxyStatus(): Promise<Record<string, unknown>> {
    return this.exclusive(() => this.recovering(async () => {
      const { context } = await this.ensureStarted();
      // Reuse the sign-in tab an earlier probe left open, so repeated checks
      // while the user logs in do not pile up tabs.
      const previous = this.proxyProbePage;
      const page = previous && !previous.isClosed() ? previous : await context.newPage();
      this.proxyProbePage = page;
      const probe = nusProxyUrl(this.config.proxyOrigin, "https://pubs.acs.org/");
      await page.goto(probe, { waitUntil: "domcontentloaded", timeout: 90_000 });
      // An live SSO session still bounces through ADFS for a few seconds. Judging
      // the first URL would report a healthy session as signed out, so wait for
      // the redirect chain to settle off the auth hosts before reading it.
      const settleBy = Date.now() + 30_000;
      let url = page.url();
      do {
        await page.waitForTimeout(2_000);
        url = page.url();
      } while (Date.now() < settleBy && /vafs\.u\.nus\.edu|\/adfs\/|\/login\b/i.test(url));
      const body = (await page.locator("body").innerText().catch(() => "")).slice(0, 20_000);
      // Staying on a rewritten proxy host means the session was accepted; a
      // bounce to ADFS or back to the proxy's own login host means it was not.
      const proxied = isNusProxiedUrl(this.config.proxyOrigin, url);
      const atSignIn =
        isNusAdfsSignInPage(body, url) || /\/adfs\/|\/login\b/i.test(new URL(url).pathname);
      const authenticated = proxied && !atSignIn;
      const title = await page.title();

      // Leave the sign-in page in front so the user can finish it right here;
      // a successful probe has nothing to show and its tab is discarded.
      if (authenticated) {
        this.proxyProbePage = undefined;
        // Closing the last page of a persistent context would shut Chromium down.
        if (context.pages().filter((item) => !item.isClosed()).length > 1) {
          await page.close().catch(() => undefined);
        }
      } else {
        this.page = page;
        await page.bringToFront().catch(() => undefined);
      }

      return {
        proxyOrigin: this.config.proxyOrigin,
        authenticated,
        proxiedHost: proxied ? new URL(url).hostname : undefined,
        url,
        title,
        note: authenticated
          ? "库代理已识别当前 NUS 会话，受限全文将以该账号权限获取。"
          : "库代理要求登录。受管浏览器已停在该登录页，请自行完成 NUS 登录和 MFA 后重新检查。",
        nextStep: authenticated
          ? "Proceed with the download."
          : "Ask the user to finish NUS login and MFA in the managed browser window (now in front), then call nus_proxy_status again.",
      };
    }));
  }

  /** Shared acquisition pipeline. Callers must already hold the browser queue. */
  private async downloadFromAccessUrl(
    accessUrl: string,
    title: string,
    paper: PaperResult | Record<string, unknown>,
    requestedFilename?: string,
  ): Promise<Record<string, unknown>> {
    const { context } = await this.ensureStarted();
    let page = await context.newPage();
    const ownedPages = new Set<Page>([page]);
    this.page = page;
    const automationActions: string[] = [];

    const initial = await this.navigateAndCapture(page, accessUrl, title, requestedFilename);
    if (initial) return { paper: paper, automationActions, ...initial };

    await page.waitForTimeout(2_000);
    const clicked = new Set<string>();
    // Six hops of click-and-wait can burn minutes on a hostile page. Bound the
    // route so one stubborn reference cannot stall a whole manifest; the caller
    // still gets the page state and can retry that item on its own.
    const deadline = Date.now() + this.config.routeBudgetSec * 1_000;
    for (let hop = 0; hop < 6; hop += 1) {
      if (Date.now() > deadline) {
        automationActions.push(`Route budget of ${this.config.routeBudgetSec}s exhausted`);
        break;
      }
      const automated = await this.advanceAccessTemplatesAcrossPages(ownedPages, page);
      page = automated.page;
      ownedPages.add(page);
      this.page = page;
      automationActions.push(...automated.actions);

      const currentPdf = await this.fetchPdfAcrossPages(
        ownedPages,
        page,
        title,
        requestedFilename,
      );
      if (currentPdf) {
        return { paper: paper, automationActions, ...currentPdf };
      }

      const state = await this.pageState(page);
      const challenged = await this.challengedPage(ownedPages, page, state);
      if (challenged) return this.botCheckHandOff(paper, automationActions, challenged, state);
      // A licensed page reached through the proxy still renders the publisher's
      // "Sign in" header, so a sign-in signal alone must not end the attempt —
      // hand back to the user only once there is no PDF control left to click.
      if ((state.likelyLoginPage || state.likelyAccessDenied) && state.pdfCandidates.length === 0) {
        await page.bringToFront();
        return {
          paper: paper,
          downloaded: false,
          requiresManualAction: true,
          automationActions,
          instruction:
            "浏览器正在等待 NUS/出版商密码、MFA 或访问确认。请手动完成并打开 PDF，然后点击 GUI 中的“保存当前 PDF”。",
          ...state,
        };
      }

      const candidates = await this.candidateLocators(page);
      let next: Locator | undefined;
      for (const candidate of candidates.slice(0, 12)) {
        const signature = await this.candidateSignature(candidate, page.url());
        if (clicked.has(signature)) continue;
        clicked.add(signature);
        next = candidate;
        break;
      }

      if (!next) break;
      const prepared = await this.preparePageForDownload(page, next);
      automationActions.push(...prepared.actions);
      if (!prepared.actionable) {
        automationActions.push("PDF control is still loading or disabled; will retry later");
        break;
      }
      const beforePages = new Set(context.pages());
      const downloadPromise = page
        .waitForEvent("download", { timeout: 15_000 })
        .catch(() => undefined);
      const pdfResponsePromise = context
        .waitForEvent("response", {
          predicate: (response) => this.responseMayContainPdf(response),
          timeout: 20_000,
        })
        .catch(() => undefined);
      const popupPromise = page
        .waitForEvent("popup", { timeout: 10_000 })
        .catch(() => undefined);
      const label = (await next.innerText().catch(() => "PDF/full-text link"))
        .replace(/\s+/g, " ")
        .trim();
      const clickSucceeded = await next
        .click({ timeout: 10_000 })
        .then(() => true)
        .catch(() => false);
      if (!clickSucceeded) {
        automationActions.push(`Could not click ${label || "PDF/full-text link"}`);
        break;
      }
      automationActions.push(`Clicked ${label || "PDF/full-text link"}; waiting for download confirmation`);
      const download = await Promise.race([
        downloadPromise,
        new Promise<undefined>((resolve) => setTimeout(resolve, 15_000)),
      ]);
      if (download) {
        automationActions.push("Download start confirmed by browser download event");
        const saved = await this.saveDownload(download, title, requestedFilename);
        if (saved) {
          return {
            paper: paper,
            automationActions: [...automationActions, `Clicked ${label}`],
            ...saved,
          };
        }
        automationActions.push(`Ignored non-PDF download after clicking ${label}`);
      }

      const popup = await Promise.race([
        popupPromise,
        new Promise<undefined>((resolve) => setTimeout(resolve, 2_000)),
      ]);
      for (const opened of context.pages().filter((item) => !beforePages.has(item))) {
        ownedPages.add(opened);
      }
      const opened = popup || context.pages().find((item) => !beforePages.has(item));
      page = opened || page;
      ownedPages.add(page);
      automationActions.push(`Clicked ${label || "PDF/full-text link"}`);
      await page.waitForLoadState("domcontentloaded", { timeout: 30_000 }).catch(() => undefined);

      const capturedResponse = await pdfResponsePromise;
      if (capturedResponse) {
        automationActions.push("PDF transfer confirmed by browser network response");
      }
      const capturedPdf = await this.saveBrowserResponsePdf(
        capturedResponse,
        title,
        requestedFilename,
      );
      if (capturedPdf) {
        return { paper: paper, automationActions, ...capturedPdf };
      }
    }

    const doi = extractDoi(
      [accessUrl, ...[...ownedPages].map((item) => item.url())]
        .filter(Boolean)
        .join(" "),
    );
    if (doi) {
      const official = await this.tryOfficialDoiPdf(
        context,
        doi,
        page.url(),
        title,
        requestedFilename,
        [accessUrl, ...[...ownedPages].map((item) => item.url())],
      );
      if (official) {
        automationActions.push(`Resolved ${doi} through official DOI metadata`);
        return { paper: paper, automationActions, ...official };
      }
    }

    await page.bringToFront();
    return {
      paper: paper,
      downloaded: false,
      requiresManualAction: true,
      automationActions,
      instruction:
        "没有检测到下一步安全的 PDF/全文操作。浏览器会停在当前页面；请手动打开 PDF 后点击“保存当前 PDF”。",
      ...(await this.pageState(page)),
    };
  }

  /** The owned page a publisher bounced through its bot check, if any. */
  private async challengedPage(ownedPages: Iterable<Page>, current: Page, state?: PageState): Promise<Page | undefined> {
    if (state?.likelyBotChallenge) return current;
    for (const item of ownedPages) {
      if (item.isClosed()) continue;
      const title = await item.title().catch(() => "");
      if (isBotChallengePage(title, item.url())) return item;
    }
    return undefined;
  }

  /**
   * Stop at a publisher bot check. It targets automated browsers, so retrying
   * only burns the route budget; the article goes back to the user instead.
   */
  private async botCheckHandOff(
    paper: PaperResult | Record<string, unknown>,
    automationActions: string[],
    challenged: Page,
    state: PageState,
  ): Promise<Record<string, unknown>> {
    const articleUrl = challenged.url().replace(/([?&])ref=cra_js_challenge[^&]*&?(fr=[^&]*&?)?/i, "$1").replace(/[?&]$/, "");
    await challenged.bringToFront().catch(() => undefined);
    return {
      paper,
      downloaded: false,
      requiresManualAction: true,
      botCheck: true,
      articleUrl,
      automationActions: [...automationActions, "Publisher bot check blocked the automated browser; stopped instead of retrying"],
      instruction:
        "出版商的人机验证拦下了自动浏览器（不会也不应绕过）。请在自己的浏览器里打开 articleUrl（已经过 NUS 代理），下载 PDF。",
      ...state,
    };
  }

  /**
   * Download cached search results concurrently. Each item gets its own page.
   * Pages that are waiting for NUS/MFA/publisher interaction are re-checked at
   * monitorIntervalSec until maxWaitSec is reached.
   */
  async downloadMany(
    items: Array<number | BatchDownloadInput>,
    options: BatchDownloadOptions = {},
  ): Promise<BatchDownloadResult> {
    const startedAt = new Date();
    const concurrency = Math.max(1, Math.min(4, Math.trunc(options.concurrency ?? 1)));
    const monitorIntervalMs = Math.max(1, options.monitorIntervalSec ?? 120) * 1_000;
    const maxWaitMs = Math.max(0, options.maxWaitSec ?? 600) * 1_000;
    const normalized = items.map((item) =>
      typeof item === "number" ? { index: item } : { ...item },
    );

    // Snapshot cached search results before yielding. A later search can then
    // run while this batch monitors its independent pages without changing the
    // papers already assigned to these workers.
    const jobs = normalized.map((item) => ({ ...item, paper: this.resultAt(item.index) }));
    // Serialize only persistent-context startup. Holding the global browser
    // queue for the full (possibly ten-minute) monitor window would prevent an
    // agent from searching or checking authentication during a batch.
    await this.exclusive(async () => {
      await this.ensureStarted();
    });
    const results = new Array<BatchDownloadItemResult>(jobs.length);
    let cursor = 0;

    for (const job of jobs) {
      await this.emitBatchStatus(options, {
        index: job.index,
        title: job.paper.title,
        phase: "queued",
        attempt: 0,
        elapsedSec: 0,
      });
    }

    const worker = async (): Promise<void> => {
      while (true) {
        const position = cursor;
        cursor += 1;
        if (position >= jobs.length) return;
        const job = jobs[position]!;
        try {
          results[position] = await this.downloadBatchItem(
            job.index,
            job.paper,
            job.filename,
            monitorIntervalMs,
            maxWaitMs,
            options,
          );
        } catch (error) {
          const message = error instanceof Error ? error.message : String(error);
          results[position] = {
            index: job.index,
            title: job.paper.title,
            status: "failed",
            attempts: 0,
            elapsedSec: 0,
            result: { downloaded: false, error: message },
          };
          await this.emitBatchStatus(options, {
            index: job.index,
            title: job.paper.title,
            phase: "failed",
            attempt: 0,
            elapsedSec: 0,
            message,
            result: results[position]!.result,
          });
        }
      }
    };

    await Promise.all(
      Array.from({ length: Math.min(concurrency, Math.max(1, jobs.length)) }, () => worker()),
    );
    const completedAt = new Date();
    return {
      startedAt: startedAt.toISOString(),
      completedAt: completedAt.toISOString(),
      summary: {
        total: results.length,
        downloaded: results.filter((item) => item.status === "downloaded").length,
        manualRequired: results.filter((item) => item.status === "manual_required").length,
        failed: results.filter((item) => item.status === "failed").length,
      },
      items: results,
    };
  }

  private async downloadBatchItem(
    index: number,
    paper: StoredPaper,
    requestedFilename: string | undefined,
    monitorIntervalMs: number,
    maxWaitMs: number,
    options: BatchDownloadOptions,
  ): Promise<BatchDownloadItemResult> {
    const started = Date.now();
    const { context } = await this.ensureStarted();
    let page = await context.newPage();
    const ownedPages = new Set<Page>([page]);
    const automationActions: string[] = [];
    const clicked = new Set<string>();
    let officialFallbackTried = false;
    let attempt = 1;

    const elapsedSec = (): number => Math.round((Date.now() - started) / 100) / 10;
    const emit = async (
      phase: BatchDownloadPhase,
      message?: string,
      result?: Record<string, unknown>,
    ): Promise<void> =>
      this.emitBatchStatus(options, {
        index,
        title: paper.title,
        phase,
        attempt,
        elapsedSec: elapsedSec(),
        message,
        url: page.isClosed() ? undefined : page.url(),
        result,
      });
    const complete = async (
      result: Record<string, unknown>,
    ): Promise<BatchDownloadItemResult> => {
      const combined = { paper: this.publicResult(paper), automationActions, ...result };
      await emit("downloaded", "PDF downloaded", combined);
      if (options.closePagesOnSuccess !== false) {
        await Promise.all([...ownedPages].map((item) => item.close().catch(() => undefined)));
      }
      return {
        index,
        title: paper.title,
        status: "downloaded",
        attempts: attempt,
        elapsedSec: elapsedSec(),
        result: combined,
      };
    };

    await emit("starting", "Created an independent browser page");
    await emit("navigating", "Opening the NUSearch+ online-access link");
    const initial = await this.navigateAndCapture(
      page,
      paper.accessUrl!,
      paper.title,
      requestedFilename,
    );
    if (initial) return complete(initial);

    // Several full-text hops can be followed immediately. Once no safe
    // progress is possible, wait and retry so a user can finish MFA/login.
    while (true) {
      // Re-allow the same resolver/publisher control on every timed attempt.
      // A click made before the user completes login/MFA can legitimately do
      // nothing; the timed monitor must be able to try it again afterward.
      clicked.clear();
      await emit("automating", "Applying publisher access templates");
      const automated = await this.advanceAccessTemplatesAcrossPages(ownedPages, page);
      page = automated.page;
      ownedPages.add(page);
      automationActions.push(...automated.actions);

      const currentPdf = await this.fetchPdfAcrossPages(
        ownedPages,
        page,
        paper.title,
        requestedFilename,
      );
      if (currentPdf) return complete(currentPdf);

      await emit("searching_pdf", "Looking for a PDF or full-text action");
      const beforeSearchState = await this.pageState(page);
      let progressed = false;
      // Do not click unrelated controls on an identity-provider or denial
      // page. The next monitor tick will retry after the user completes it.
      // A page that still offers a PDF control is not such a page: licensed
      // full text reached through the proxy keeps the publisher's sign-in header.
      const canSearchLinks =
        beforeSearchState.pdfCandidates.length > 0 ||
        (!beforeSearchState.likelyLoginPage && !beforeSearchState.likelyAccessDenied);
      for (let hop = 0; canSearchLinks && hop < 8; hop += 1) {
        const candidates = await this.candidateLocators(page);
        let next: Locator | undefined;
        for (const candidate of candidates.slice(0, 16)) {
          const signature = await this.candidateSignature(candidate, page.url());
          if (clicked.has(signature)) continue;
          clicked.add(signature);
          next = candidate;
          break;
        }
        if (!next) break;

        progressed = true;
        await emit("automating", "Scrolling the publisher page before the PDF action");
        const prepared = await this.preparePageForDownload(page, next);
        automationActions.push(...prepared.actions);
        if (!prepared.actionable) {
          await emit("waiting_for_access", "PDF control is still loading or disabled; it will be checked again");
          break;
        }
        const beforePages = new Set(context.pages());
        const label = (await next.innerText().catch(() => "PDF/full-text link"))
          .replace(/\s+/g, " ")
          .trim();
        await emit("downloading", `Clicking ${label || "PDF/full-text link"}; waiting for confirmation`);
        const downloadPromise = page
          .waitForEvent("download", { timeout: 15_000 })
          .catch(() => undefined);
        const pdfResponsePromise = context
          .waitForEvent("response", {
            predicate: (response) => this.responseMayContainPdf(response),
            timeout: 20_000,
          })
          .catch(() => undefined);
        const popupPromise = page
          .waitForEvent("popup", { timeout: 10_000 })
          .catch(() => undefined);
        const clickSucceeded = await next
          .click({ timeout: 10_000 })
          .then(() => true)
          .catch(() => false);
        if (!clickSucceeded) {
          automationActions.push(`Could not click ${label || "PDF/full-text link"}`);
          await emit("waiting_for_access", "The PDF control could not be clicked; it will be checked again");
          break;
        }
        automationActions.push(`Clicked ${label || "PDF/full-text link"}; waiting for download confirmation`);
        const download = await Promise.race([
          downloadPromise,
          new Promise<undefined>((resolve) => setTimeout(resolve, 15_000)),
        ]);
        if (download) {
          await emit("downloading", "Download start confirmed by browser download event");
          automationActions.push(`Clicked ${label}`);
          const saved = await this.saveDownload(download, paper.title, requestedFilename);
          if (saved) return complete(saved);
          automationActions.push("Ignored a download whose file header was not PDF");
        }

        const popup = await Promise.race([
          popupPromise,
          new Promise<undefined>((resolve) => setTimeout(resolve, 2_000)),
        ]);
        for (const opened of context.pages().filter((item) => !beforePages.has(item))) {
          ownedPages.add(opened);
        }
        if (popup) {
          page = popup;
          ownedPages.add(popup);
        } else {
          const opened = context.pages().find((item) => !beforePages.has(item));
          if (opened) page = opened;
        }
        automationActions.push(`Clicked ${label || "PDF/full-text link"}`);
        await page.waitForLoadState("domcontentloaded", { timeout: 30_000 }).catch(() => undefined);

        const capturedResponse = await pdfResponsePromise;
        if (capturedResponse) {
          await emit("downloading", "PDF transfer confirmed by browser network response");
          automationActions.push("PDF transfer confirmed by browser network response");
        }
        const capturedPdf = await this.saveBrowserResponsePdf(
          capturedResponse,
          paper.title,
          requestedFilename,
        );
        if (capturedPdf) return complete(capturedPdf);

        const afterClickPdf = await this.fetchPdfAcrossPages(
          ownedPages,
          page,
          paper.title,
          requestedFilename,
        );
        if (afterClickPdf) return complete(afterClickPdf);
        const afterClickAutomation = await this.advanceAccessTemplatesAcrossPages(
          ownedPages,
          page,
        );
        page = afterClickAutomation.page;
        ownedPages.add(page);
        automationActions.push(...afterClickAutomation.actions);
        // A bot check answers every further click the same way; stop clicking
        // now and let the hand-off below report it.
        if (await this.challengedPage(ownedPages, page)) break;
      }

      if (!officialFallbackTried) {
        const doi = extractDoi(
          [paper.accessUrl, ...[...ownedPages].map((item) => item.url())]
            .filter(Boolean)
            .join(" "),
        );
        if (doi) {
          officialFallbackTried = true;
          await emit("downloading", `Checking official DOI metadata for ${doi}`);
          const official = await this.tryOfficialDoiPdf(
            context,
            doi,
            page.url(),
            paper.title,
            requestedFilename,
            [paper.accessUrl || "", ...[...ownedPages].map((item) => item.url())],
          );
          if (official) {
            automationActions.push(`Resolved ${doi} through official DOI metadata`);
            return complete(official);
          }
        }
      }

      const state = canSearchLinks ? await this.pageState(page) : beforeSearchState;
      const challenged = await this.challengedPage(ownedPages, page, state);
      if (challenged) {
        this.page = challenged;
        const result = await this.botCheckHandOff(this.publicResult(paper), automationActions, challenged, state);
        await emit("manual_required", "Publisher bot check blocked the automated browser", result);
        return {
          index,
          title: paper.title,
          status: "manual_required",
          attempts: attempt,
          elapsedSec: elapsedSec(),
          result,
        };
      }
      const remainingMs = maxWaitMs - (Date.now() - started);
      if (remainingMs <= 0) {
        this.page = page;
        await page.bringToFront().catch(() => undefined);
        const result = {
          paper: this.publicResult(paper),
          downloaded: false,
          requiresManualAction: true,
          automationActions,
          instruction:
            "Timed out while waiting for NUS/MFA/publisher access. The browser page remains open for manual completion.",
          ...state,
        };
        await emit("manual_required", "Maximum wait time reached", result);
        return {
          index,
          title: paper.title,
          status: "manual_required",
          attempts: attempt,
          elapsedSec: elapsedSec(),
          result,
        };
      }

      const reason = state.likelyLoginPage
        ? "Waiting for NUS/publisher login or MFA"
        : state.likelyAccessDenied
          ? "Waiting for institutional access confirmation"
          : progressed
            ? "Full-text navigation paused; checking the page again"
            : "No downloadable PDF yet; checking the page again";
      await page.bringToFront().catch(() => undefined);
      await emit("waiting_for_access", `${reason} in ${Math.ceil(Math.min(monitorIntervalMs, remainingMs) / 1_000)}s`);
      await new Promise<void>((resolve) =>
        setTimeout(resolve, Math.min(monitorIntervalMs, remainingMs)),
      );
      attempt += 1;
    }
  }

  private async emitBatchStatus(
    options: BatchDownloadOptions,
    status: Parameters<NonNullable<BatchDownloadOptions["onStatus"]>>[0],
  ): Promise<void> {
    if (!options.onStatus) return;
    try {
      await options.onStatus(status);
    } catch {
      // Observers must not be able to abort a download worker.
    }
  }

  async downloadCurrentPdf(requestedFilename?: string): Promise<Record<string, unknown>> {
    return this.exclusive(async () => {
      let { page } = await this.ensureStarted();
      const automated = await this.advanceAccessTemplates(page);
      page = automated.page;
      this.page = page;
      const title = (await page.title()) || "paper";
      const result = await this.fetchPdfAcrossPages(
        page.context().pages(),
        page,
        title,
        requestedFilename,
      );
      if (result) return { automationActions: automated.actions, ...result };

      const candidates = await this.candidateLocators(page);
      return {
        downloaded: false,
        requiresManualAction: true,
        automationActions: automated.actions,
        instruction: "当前页面不是可直接读取的 PDF。请先在浏览器中打开 PDF 文件，再重试。",
        candidatesFound: candidates.length,
        ...(await this.pageState(page)),
      };
    });
  }

  private async navigateAndCapture(
    page: Page,
    url: string,
    title: string,
    requestedFilename?: string,
  ): Promise<Record<string, unknown> | undefined> {
    const downloadPromise = page
      .waitForEvent("download", { timeout: 90_000 })
      .catch(() => undefined);
    let response: Response | null = null;
    // Remember the navigation that failed, so a TLS error on a dotted proxy
    // host part-way through a redirect chain can be retried on the hyphenated host.
    let failedNavigation: string | undefined;
    const onFailed = (request: { isNavigationRequest(): boolean; url(): string }) => {
      if (request.isNavigationRequest()) failedNavigation = request.url();
    };
    page.on("requestfailed", onFailed);
    try {
      response = await page.goto(url, { waitUntil: "domcontentloaded", timeout: 90_000 });
    } catch (error) {
      const message = String(error);
      // The error text varies (ERR_CERT_COMMON_NAME_INVALID, or "interrupted by
      // another navigation to chrome-error://"), so key on the failed host itself.
      const retry = failedNavigation ? hyphenateProxyHost(this.config.proxyOrigin, failedNavigation) : undefined;
      if (retry) {
        // Chromium commits its own error page right after the failure; navigating
        // before that lands gets interrupted by it, so let it settle first.
        await page.waitForURL(/^chrome-error:/, { timeout: 5_000 }).catch(() => undefined);
        await page.waitForLoadState("domcontentloaded").catch(() => undefined);
        response = await page.goto(retry, { waitUntil: "domcontentloaded", timeout: 90_000 }).catch((second) => {
          if (!/Download is starting/i.test(String(second))) throw second;
          return null;
        });
      } else if (!/Download is starting/i.test(message)) throw error;
    } finally {
      page.off("requestfailed", onFailed);
    }
    const immediateDownload = await Promise.race([
      downloadPromise,
      new Promise<undefined>((resolve) => setTimeout(resolve, 1_500)),
    ]);
    if (immediateDownload) return this.saveDownload(immediateDownload, title, requestedFilename);

    if (response && /application\/pdf/i.test(response.headers()["content-type"] || "")) {
      const body = await response.body();
      if (!hasPdfSignature(body)) return undefined;
      return this.saveBuffer(
        body,
        response.headers()["content-disposition"],
        title,
        requestedFilename,
        response.url(),
      );
    }
    return this.fetchCurrentPdf(page, title, requestedFilename);
  }

  private async fetchCurrentPdf(
    page: Page,
    title: string,
    requestedFilename?: string,
  ): Promise<Record<string, unknown> | undefined> {
    if (!/^https?:/i.test(page.url())) return undefined;
    return this.fetchPdf(page.context(), page.url(), page.url(), title, requestedFilename);
  }

  private async fetchPdf(
    context: BrowserContext,
    url: string,
    referer: string,
    title: string,
    requestedFilename?: string,
    timeoutMs = 60_000,
  ): Promise<Record<string, unknown> | undefined> {
    if (!/^https?:/i.test(url)) return undefined;
    let response: APIResponse;
    try {
      response = await context.request.get(url, {
        headers: { referer },
        timeout: timeoutMs,
        failOnStatusCode: false,
      });
    } catch {
      return undefined;
    }
    if (!response.ok()) return undefined;
    const disposition = response.headers()["content-disposition"];
    const body = await response.body();
    // A .pdf URL can redirect to an HTML SSO page; only the file signature is
    // authoritative enough to permit saving it as a paper.
    if (!hasPdfSignature(body)) return undefined;
    return this.saveBuffer(
      body,
      disposition,
      title,
      requestedFilename,
      response.url(),
    );
  }

  private responseMayContainPdf(response: Response): boolean {
    const headers = response.headers();
    const contentType = headers["content-type"] || "";
    const disposition = headers["content-disposition"] || "";
    return (
      response.ok() &&
      (/application\/pdf|application\/octet-stream/i.test(contentType) ||
        /\.pdf(?:$|[?#])/i.test(response.url()) ||
        /\.pdf(?:["'; ]|$)/i.test(disposition))
    );
  }

  private async saveBrowserResponsePdf(
    response: Response | undefined,
    title: string,
    requestedFilename?: string,
  ): Promise<Record<string, unknown> | undefined> {
    if (!response || !this.responseMayContainPdf(response)) return undefined;
    try {
      const headers = response.headers();
      const body = await response.body();
      if (!hasPdfSignature(body)) return undefined;
      return this.saveBuffer(
        body,
        headers["content-disposition"],
        title,
        requestedFilename,
        response.url(),
      );
    } catch {
      return undefined;
    }
  }

  private async embeddedPdfUrls(page: Page): Promise<string[]> {
    const urls = new Set<string>();
    const embedded = page.locator("embed[src], iframe[src], object[data]");
    for (let index = 0; index < Math.min(await embedded.count().catch(() => 0), 50); index += 1) {
      const item = embedded.nth(index);
      const value =
        (await item.getAttribute("src").catch(() => null)) ||
        (await item.getAttribute("data").catch(() => null));
      if (!value || !/^https?:/i.test(value)) continue;
      urls.add(new URL(value, page.url()).href);
    }
    for (const frame of page.frames()) {
      const url = frame.url();
      if (/^https?:/i.test(url) && url !== page.url()) urls.add(url);
    }
    return [...urls];
  }

  private async fetchPdfAcrossPages(
    pages: Iterable<Page>,
    preferredPage: Page,
    title: string,
    requestedFilename?: string,
  ): Promise<Record<string, unknown> | undefined> {
    const ordered = [preferredPage, ...[...pages].filter((page) => page !== preferredPage).reverse()];
    for (const candidatePage of ordered) {
      if (candidatePage.isClosed()) continue;
      const capturedDocument = await this.captureCurrentPdfDocument(
        candidatePage,
        title,
        requestedFilename,
      );
      if (capturedDocument) return capturedDocument;
      const current = await this.fetchCurrentPdf(candidatePage, title, requestedFilename);
      if (current) return current;
      for (const url of await this.embeddedPdfUrls(candidatePage)) {
        const embedded = await this.fetchPdf(
          candidatePage.context(),
          url,
          candidatePage.url(),
          title,
          requestedFilename,
        );
        if (embedded) return embedded;
      }
    }
    return undefined;
  }

  private async captureCurrentPdfDocument(
    page: Page,
    title: string,
    requestedFilename?: string,
  ): Promise<Record<string, unknown> | undefined> {
    const currentUrl = page.url();
    if (!/\.pdf(?:$|[?#])/i.test(currentUrl)) return undefined;
    if (this.reloadedPdfPages.get(page) === currentUrl) return undefined;
    this.reloadedPdfPages.set(page, currentUrl);

    const context = page.context();
    let cdpSession: Awaited<ReturnType<BrowserContext["newCDPSession"]>> | undefined;
    let cdpBodyPromise: Promise<Buffer | undefined> = Promise.resolve(undefined);
    try {
      cdpSession = await context.newCDPSession(page);
      await cdpSession.send("Network.enable");
      cdpBodyPromise = new Promise<Buffer | undefined>((resolve) => {
        let pdfRequestId: string | undefined;
        let settled = false;
        const finish = (value: Buffer | undefined): void => {
          if (settled) return;
          settled = true;
          clearTimeout(timer);
          cdpSession?.off("Network.responseReceived", onResponse);
          cdpSession?.off("Network.loadingFinished", onFinished);
          cdpSession?.off("Network.loadingFailed", onFailed);
          resolve(value);
        };
        const onResponse = (event: {
          requestId: string;
          response?: { url?: string; mimeType?: string; status?: number };
        }): void => {
          const response = event.response;
          if (!response) return;
          if (
            /application\/pdf|application\/octet-stream/i.test(response.mimeType || "") ||
            /\.pdf(?:$|[?#])/i.test(response.url || "")
          ) {
            pdfRequestId = event.requestId;
          }
        };
        const onFinished = async (event: { requestId: string }): Promise<void> => {
          if (!pdfRequestId || event.requestId !== pdfRequestId) return;
          try {
            const payload = (await cdpSession!.send("Network.getResponseBody", {
              requestId: event.requestId,
            })) as { body?: string; base64Encoded?: boolean };
            const body = payload.base64Encoded
              ? Buffer.from(payload.body || "", "base64")
              : Buffer.from(payload.body || "", "binary");
            finish(body);
          } catch {
            finish(undefined);
          }
        };
        const onFailed = (event: { requestId: string }): void => {
          if (pdfRequestId && event.requestId === pdfRequestId) finish(undefined);
        };
        const timer = setTimeout(() => finish(undefined), 90_000);
        cdpSession!.on("Network.responseReceived", onResponse);
        cdpSession!.on("Network.loadingFinished", onFinished);
        cdpSession!.on("Network.loadingFailed", onFailed);
      });
    } catch {
      cdpSession = undefined;
    }
    const responsePromise = context
      .waitForEvent("response", {
        predicate: (response) => this.responseMayContainPdf(response),
        timeout: 60_000,
      })
      .catch(() => undefined);
    const downloadPromise = page
      .waitForEvent("download", { timeout: 60_000 })
      .catch(() => undefined);
    await page.reload({ waitUntil: "commit", timeout: 60_000 }).catch(() => undefined);

    const download = await Promise.race([
      downloadPromise,
      new Promise<undefined>((resolve) => setTimeout(resolve, 5_000)),
    ]);
    if (download) {
      const saved = await this.saveDownload(download, title, requestedFilename);
      if (saved) {
        await cdpSession?.detach().catch(() => undefined);
        return { ...saved, confirmedBy: "browser-download-event-after-pdf-reload" };
      }
    }

    const response = await Promise.race([
      responsePromise,
      new Promise<undefined>((resolve) => setTimeout(resolve, 10_000)),
    ]);
    const saved = await this.saveBrowserResponsePdf(response, title, requestedFilename);
    if (saved) {
      await cdpSession?.detach().catch(() => undefined);
      return { ...saved, confirmedBy: "browser-response-after-pdf-reload" };
    }

    const cdpBody = await cdpBodyPromise;
    await cdpSession?.detach().catch(() => undefined);
    if (!cdpBody || !hasPdfSignature(cdpBody)) return undefined;
    const cdpSaved = await this.saveBuffer(
      cdpBody,
      undefined,
      title,
      requestedFilename,
      currentUrl,
    );
    return { ...cdpSaved, confirmedBy: "chromium-network-body-after-pdf-reload" };
  }

  private async officialDoiPdfCandidates(
    context: BrowserContext,
    doi: string,
    sourceHints: string[] = [],
  ): Promise<string[]> {
    const candidates: string[] = [];

    // NUS resolver URLs already contain OpenURL metadata. Use it first so an
    // openly hosted publisher PDF can still be reached when Crossref is slow.
    if (doi.startsWith("10.14778/")) {
      const decodedHints = new Set<string>();
      for (const source of sourceHints.filter(Boolean)) {
        let decoded = source;
        for (let pass = 0; pass < 3; pass += 1) {
          decodedHints.add(decoded);
          try {
            const next = decodeURIComponent(decoded.replace(/\+/g, " "));
            if (next === decoded) break;
            decoded = next;
          } catch {
            break;
          }
        }
      }
      const resolverValue = (name: string): string | undefined => {
        const escaped = name.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
        const pattern = new RegExp(`(?:[?&]|^)${escaped}=([^&#]+)`, "i");
        for (const hint of decodedHints) {
          const match = pattern.exec(hint);
          if (match?.[1]) return match[1].trim();
        }
        return undefined;
      };
      const volume = resolverValue("rft.volume")?.match(/\d+/)?.[0];
      const firstPage = resolverValue("rft.spage")?.match(/\d+/)?.[0];
      const author = resolverValue("rft.au");
      const family = author
        ?.split(",")[0]
        ?.toLocaleLowerCase()
        .replace(/[^a-z0-9-]/g, "");
      if (volume && firstPage && family) {
        candidates.push(`https://www.vldb.org/pvldb/vol${volume}/p${firstPage}-${family}.pdf`);
      }
    }

    try {
      const metadata = await context.request.get(
        `https://api.crossref.org/works/${encodeURIComponent(doi)}`,
        {
          headers: {
            accept: "application/json",
            "user-agent": "NUS-Library-MCP/0.2.0",
          },
          timeout: 20_000,
          failOnStatusCode: false,
        },
      );
      if (!metadata.ok()) return [...new Set(candidates)];
      const payload = (await metadata.json()) as {
        message?: {
          URL?: unknown;
          volume?: unknown;
          page?: unknown;
          author?: Array<{ family?: unknown }>;
          link?: Array<{ URL?: unknown; "content-type"?: unknown }>;
          resource?: { primary?: { URL?: unknown } };
        };
      };
      const message = payload.message;
      if (!message) return [...new Set(candidates)];

      // PVLDB papers are openly hosted by the publisher. Crossref provides the
      // volume/page/author metadata needed for its stable official PDF URL.
      if (doi.startsWith("10.14778/")) {
        const volume = typeof message.volume === "string" ? message.volume.match(/\d+/)?.[0] : undefined;
        const firstPage = typeof message.page === "string" ? message.page.match(/\d+/)?.[0] : undefined;
        const family =
          typeof message.author?.[0]?.family === "string"
            ? message.author[0].family.toLocaleLowerCase().replace(/[^a-z0-9-]/g, "")
            : undefined;
        if (volume && firstPage && family) {
          candidates.push(`https://www.vldb.org/pvldb/vol${volume}/p${firstPage}-${family}.pdf`);
        }
      }

      for (const link of message.link || []) {
        if (typeof link.URL !== "string") continue;
        if (/pdf/i.test(String(link["content-type"] || "")) || /\/pdf\/|\.pdf(?:$|[?#])/i.test(link.URL)) {
          candidates.push(link.URL);
        }
      }
      if (typeof message.resource?.primary?.URL === "string") {
        candidates.push(message.resource.primary.URL);
      }
      if (typeof message.URL === "string") candidates.push(message.URL);
    } catch {
      return [...new Set(candidates)].filter((url) => /^https:\/\//i.test(url));
    }
    return [...new Set(candidates)].filter((url) => /^https:\/\//i.test(url));
  }

  private async tryOfficialDoiPdf(
    context: BrowserContext,
    doi: string,
    referer: string,
    title: string,
    requestedFilename?: string,
    sourceHints: string[] = [],
  ): Promise<Record<string, unknown> | undefined> {
    for (const candidate of await this.officialDoiPdfCandidates(context, doi, sourceHints)) {
      const result = await this.fetchPdf(
        context,
        candidate,
        referer,
        title,
        requestedFilename,
        300_000,
      );
      if (result) return { ...result, resolvedBy: "official-doi-metadata", doi };
    }
    return undefined;
  }

  private async saveBuffer(
    body: Buffer,
    disposition: string | undefined,
    title: string,
    requestedFilename: string | undefined,
    sourceUrl: string,
  ): Promise<Record<string, unknown>> {
    const inferred = filenameFromDisposition(disposition);
    const filename = sanitizeFilename(requestedFilename || inferred || title);
    const target = await this.uniqueTarget(filename);
    try {
      await writeFile(target, body);
    } catch (error) {
      const { unlink } = await import("node:fs/promises");
      await unlink(target).catch(() => undefined);
      throw error;
    }
    return {
      downloaded: true,
      path: target,
      bytes: body.byteLength,
      sourceUrl,
    };
  }

  private async saveDownload(
    download: Download,
    title: string,
    requestedFilename?: string,
  ): Promise<Record<string, unknown> | undefined> {
    const filename = sanitizeFilename(requestedFilename || download.suggestedFilename() || title);
    const target = await this.uniqueTarget(filename);
    try {
      await download.saveAs(target);
      const { open, stat, unlink } = await import("node:fs/promises");
      const handle = await open(target, "r");
      const signature = Buffer.alloc(5);
      try {
        await handle.read(signature, 0, signature.length, 0);
      } finally {
        await handle.close();
      }
      if (!hasPdfSignature(signature)) {
        await unlink(target).catch(() => undefined);
        return undefined;
      }
      const info = await stat(target);
      return {
        downloaded: true,
        path: target,
        bytes: info.size,
        sourceUrl: download.url(),
        suggestedFilename: download.suggestedFilename(),
      };
    } catch (error) {
      const { unlink } = await import("node:fs/promises");
      await unlink(target).catch(() => undefined);
      throw error;
    } finally {
      // Chromium keeps its own extension-less artifact of every download. Once
      // the PDF is saved under a real name, that copy is a duplicate the user
      // cannot open, so drop it.
      await download.delete().catch(() => undefined);
    }
  }

  private async uniqueTarget(filename: string): Promise<string> {
    await mkdir(this.config.downloadDir, { recursive: true });
    const parsed = path.parse(filename);
    for (let suffix = 0; suffix < 10_000; suffix += 1) {
      const candidate = suffix === 0 ? filename : `${parsed.name} (${suffix})${parsed.ext}`;
      const target = pathInside(this.config.downloadDir, candidate);
      try {
        const { open } = await import("node:fs/promises");
        const reservation = await open(target, "wx");
        await reservation.close();
        return target;
      } catch (error) {
        const code = (error as NodeJS.ErrnoException).code;
        if (code !== "EEXIST") throw error;
      }
    }
    throw new Error("Could not allocate a unique download filename.");
  }

  /**
   * Give lazy publisher pages time to finish rendering before a PDF action.
   * The staged wheel movement is deliberately modest and auditable; it is for
   * lazy loading and control readiness, not for bypassing a challenge page.
   */
  private async preparePageForDownload(
    page: Page,
    target: Locator,
  ): Promise<{ actionable: boolean; actions: string[] }> {
    const actions: string[] = [];
    await page.bringToFront().catch(() => undefined);
    await page.waitForLoadState("domcontentloaded", { timeout: 30_000 }).catch(() => undefined);
    await page.waitForTimeout(600);

    const pageKey = page.url();
    if (this.preparedDownloadPages.get(page) !== pageKey) {
      const metrics = await page
        .evaluate(() => ({
          viewportHeight: Math.max(window.innerHeight, 1),
          viewportWidth: Math.max(window.innerWidth, 1),
          scrollTop: window.scrollY,
          scrollHeight: Math.max(
            document.documentElement.scrollHeight,
            document.body?.scrollHeight || 0,
          ),
        }))
        .catch(() => undefined);
      if (metrics) {
        const remaining = Math.max(
          0,
          Math.min(
            metrics.scrollHeight - metrics.viewportHeight - metrics.scrollTop,
            Math.round(metrics.viewportHeight * 2.4),
          ),
        );
        if (remaining > 80) {
          await page.mouse
            .move(
              Math.round(metrics.viewportWidth * 0.68),
              Math.round(metrics.viewportHeight * 0.72),
              { steps: 5 },
            )
            .catch(() => undefined);
          let moved = 0;
          const pauses = [420, 560, 680, 520];
          for (let step = 0; step < pauses.length && moved < remaining; step += 1) {
            const distance = Math.min(
              remaining - moved,
              Math.round(metrics.viewportHeight * (0.42 + step * 0.08)),
            );
            if (distance <= 0) break;
            await page.mouse.wheel(0, distance).catch(() => undefined);
            moved += distance;
            await page.waitForTimeout(pauses[step]);
          }
          actions.push(`Staged page scroll completed (${moved}px)`);
        } else {
          actions.push("Publisher page did not require additional downward scrolling");
        }
      }
      this.preparedDownloadPages.set(page, pageKey);
    }

    await target.scrollIntoViewIfNeeded({ timeout: 10_000 }).catch(() => undefined);
    await page.waitForTimeout(700);
    for (let check = 0; check < 30; check += 1) {
      const [visible, enabled, disabled, ariaDisabled] = await Promise.all([
        target.isVisible().catch(() => false),
        target.isEnabled().catch(() => false),
        target.getAttribute("disabled").catch(() => null),
        target.getAttribute("aria-disabled").catch(() => null),
      ]);
      if (visible && enabled && disabled === null && ariaDisabled !== "true") {
        actions.push("PDF control is visible and enabled");
        return { actionable: true, actions };
      }
      await page.waitForTimeout(500);
    }
    return { actionable: false, actions };
  }

  private async candidateLocators(page: Page): Promise<Locator[]> {
    const templates = await this.publisherTemplates();
    // NUS resolver/detail pages do not always expose "Full Text Online" as a
    // normal anchor. Some render it as a button (or an element with a button
    // role) whose first click performs another redirect to the publisher.
    // Include those controls so the download state machine can make the extra
    // hop instead of stopping on the resolver page.
    const anchors = page.locator(
      "a[href], button, [role='button'], input[type='button'], input[type='submit']",
    );
    // Read every control in one round trip. Publisher pages carry hundreds of
    // links, and five calls per link took minutes on ScienceDirect.
    const controls = await anchors
      .evaluateAll((elements) =>
        elements.slice(0, 500).map((element) => {
          const rect = element.getBoundingClientRect();
          const style = getComputedStyle(element);
          const attribute = (name: string) => element.getAttribute(name) || "";
          return {
            visible: rect.width > 0 && rect.height > 0 && style.visibility !== "hidden",
            text: `${(element as HTMLElement).innerText || ""} ${attribute("value")} ${attribute("aria-label")} ${attribute("title")}`
              .replace(/\s+/g, " ")
              .trim(),
            href: attribute("href"),
          };
        }),
      )
      .catch(() => [] as Array<{ visible: boolean; text: string; href: string }>);
    const matches: Array<{ locator: Locator; score: number }> = [];
    controls.forEach((control, i) => {
      if (!control.visible) return;
      // PDF links of cited or recommended papers name another article.
      if (control.href && pointsToOtherArticle(control.href, page.url())) return;
      const score = scoreFullTextCandidate(control.text, control.href, templates.pdfLinkLabels);
      if (score > 0) matches.push({ locator: anchors.nth(i), score });
    });
    return matches.sort((a, b) => b.score - a.score).map((item) => item.locator);
  }

  private async candidateSignature(locator: Locator, pageUrl: string): Promise<string> {
    const identity = await locator
      .evaluate((element) => {
        const html = element instanceof HTMLElement ? element.outerHTML : element.textContent || "";
        return html.replace(/\s+/g, " ").slice(0, 1_000);
      })
      .catch(async () => {
        const href = (await locator.getAttribute("href")) || "";
        const label = (await locator.innerText().catch(() => "")).replace(/\s+/g, " ").trim();
        return `${href}|${label}`;
      });
    return `${pageUrl}|${identity}`;
  }

  /**
   * Apply small, auditable publisher-access templates. This never enters
   * credentials or bypasses an access control. It only selects Student when a
   * page explicitly offers both Staff and Student branches.
   */
  private async advanceAccessTemplates(initialPage: Page): Promise<AccessAutomationResult> {
    let page = initialPage;
    const actions: string[] = [];
    const templates = await this.publisherTemplates();

    for (let step = 0; step < 4; step += 1) {
      const body = (await page.locator("body").innerText().catch(() => "")).slice(0, 40_000);
      const normalizedBody = body.toLocaleLowerCase();
      if (isNusAdfsSignInPage(body, page.url())) {
        const submitted = await this.submitPrefilledNusSignIn(page);
        if (submitted) {
          actions.push("NUS ADFS sign-in: submitted existing browser-entered credentials");
          await page.waitForLoadState("domcontentloaded", { timeout: 30_000 }).catch(() => undefined);
          await page.waitForTimeout(1_000);
          continue;
        }
        await page.bringToFront().catch(() => undefined);
        break;
      }
      const isNusGate = isNusEresourcesIdentityGate(body, page.url());
      const template = isNusGate
        ? {
            id: "nus-eresources-current-student",
            requireAllText: [] as string[],
            preferredLabels: ["NUS Current Student", "Current Student"],
          }
        : templates.accessChoiceTemplates.find((item) =>
            item.requireAllText.every((term) => normalizedBody.includes(term.toLocaleLowerCase())),
          );
      if (!template) break;

      const controls = page.locator(
        "button, a[href], [role='button'], input[type='button'], input[type='submit'], " +
          "input[type='image'], label[for], [onclick], [tabindex='0']",
      );
      let chosen: Locator | undefined;
      let chosenLabel = "Student";
      let bestScore = 0;
      for (let i = 0; i < Math.min(await controls.count(), 300); i += 1) {
        const control = controls.nth(i);
        if (!(await control.isVisible().catch(() => false))) continue;
        const label = `${await control.innerText().catch(() => "")} ${
          (await control.getAttribute("value")) || ""
        } ${(await control.getAttribute("aria-label")) || ""} ${
          (await control.getAttribute("alt")) || ""
        } ${(await control.getAttribute("title")) || ""} ${
          (await control.getAttribute("name")) || ""
        }`
          .replace(/\s+/g, " ")
          .trim();
        let score = isNusGate
          ? scoreNusCurrentStudentControl(body, label, page.url())
          : scoreStudentAccessControl(body, label);
        const normalizedLabel = label.toLocaleLowerCase();
        for (const preferred of template.preferredLabels) {
          const normalizedPreferred = preferred.toLocaleLowerCase();
          if (normalizedLabel === normalizedPreferred) score += 200;
          else if (normalizedLabel.includes(normalizedPreferred)) score += 60;
        }
        if (score > bestScore) {
          bestScore = score;
          chosen = control;
          chosenLabel = label;
        }
      }

      if (!chosen || bestScore <= 0) break;
      const beforePages = new Set(page.context().pages());
      await chosen.click({ timeout: 10_000 }).catch(() => undefined);
      await page.waitForTimeout(1_500);
      const opened = page.context().pages().find((item) => !beforePages.has(item));
      page = opened || page;
      await page.waitForLoadState("domcontentloaded", { timeout: 30_000 }).catch(() => undefined);
      actions.push(
        isNusGate
          ? `NUS access gate: selected ${chosenLabel}`
          : `Publisher template ${template.id}: selected ${chosenLabel}`,
      );
    }

    return { page, actions };
  }

  private async submitPrefilledNusSignIn(page: Page): Promise<boolean> {
    if (this.submittedCredentialPages.has(page)) return false;
    const username = page
      .locator(
        "input[type='email'], input[name*='user' i], input[id*='user' i], input[type='text']",
      )
      .filter({ visible: true })
      .first();
    const password = page.locator("input[type='password']").filter({ visible: true }).first();
    if ((await username.count()) === 0 || (await password.count()) === 0) return false;
    const [usernameValue, passwordValue] = await Promise.all([
      username.inputValue().catch(() => ""),
      password.inputValue().catch(() => ""),
    ]);
    if (!usernameValue.trim() || !passwordValue) {
      await page.bringToFront().catch(() => undefined);
      return false;
    }

    const controls = page.locator(
      "button, input[type='submit'], input[type='button'], [role='button']",
    );
    let submit: Locator | undefined;
    for (let index = 0; index < Math.min(await controls.count(), 100); index += 1) {
      const control = controls.nth(index);
      if (!(await control.isVisible().catch(() => false))) continue;
      const label = `${await control.innerText().catch(() => "")} ${
        (await control.getAttribute("value")) || ""
      } ${(await control.getAttribute("aria-label")) || ""} ${
        (await control.getAttribute("id")) || ""
      } ${(await control.getAttribute("name")) || ""}`
        .replace(/\s+/g, " ")
        .trim();
      if (/forgot|change|register|reset/i.test(label)) continue;
      if (/\b(sign\s*in|log\s*in|login|submit)\b|登录|登入/i.test(label)) {
        submit = control;
        break;
      }
    }
    if (!submit) return false;
    this.submittedCredentialPages.add(page);
    try {
      await submit.click({ timeout: 10_000 });
      return true;
    } catch {
      this.submittedCredentialPages.delete(page);
      return false;
    }
  }

  private async advanceAccessTemplatesAcrossPages(
    pages: Set<Page>,
    preferredPage: Page,
  ): Promise<AccessAutomationResult> {
    let page = preferredPage;
    const actions: string[] = [];
    const ordered = [preferredPage, ...[...pages].filter((item) => item !== preferredPage).reverse()];
    for (const candidate of ordered) {
      if (candidate.isClosed()) continue;
      const automated = await this.advanceAccessTemplates(candidate);
      pages.add(automated.page);
      if (automated.actions.length > 0) page = automated.page;
      actions.push(...automated.actions);
    }
    return { page, actions };
  }

  private async pageState(page: Page): Promise<PageState> {
    const body = (await page.locator("body").innerText().catch(() => "")).slice(0, 50_000);
    const likelyNusAccessChoicePage = isNusEresourcesIdentityGate(body, page.url());
    const likelyNusAdfsSignInPage = isNusAdfsSignInPage(body, page.url());
    const candidates = await this.candidateLocators(page);
    const pdfCandidates: Array<{ text: string; url: string }> = [];
    for (const candidate of candidates.slice(0, 10)) {
      const href = await candidate.getAttribute("href");
      if (!href) continue;
      pdfCandidates.push({
        text: (await candidate.innerText().catch(() => "")).replace(/\s+/g, " ").trim(),
        url: new URL(href, page.url()).href,
      });
    }
    const hasVisiblePasswordField =
      (await page
        .locator("input[type='password']")
        .filter({ visible: true })
        .count()
        .catch(() => 0)) > 0;
    return {
      url: page.url(),
      title: await page.title(),
      likelyLoginPage:
        !likelyNusAccessChoicePage &&
        isLikelySignInPage(body, page.url(), hasVisiblePasswordField),
      likelyAccessDenied: /access denied|not authorized|no access|institutional access required/i.test(body),
      likelyBotChallenge: isBotChallengePage(await page.title().catch(() => ""), page.url(), body),
      likelyNusAccessChoicePage,
      likelyNusAdfsSignInPage,
      pdfCandidates,
    };
  }

  private publicResult(result: StoredPaper): PaperResult {
    const { accessUrl: _accessUrl, ...publicResult } = result;
    return publicResult;
  }

  async close(): Promise<void> {
    await this.context?.close().catch(() => undefined);
    this.context = undefined;
    this.page = undefined;
  }
}
