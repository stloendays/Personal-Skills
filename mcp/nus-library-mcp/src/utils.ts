import path from "node:path";

const SUMMON_ORIGIN = "https://nus.summon.serialssolutions.com";

export interface SearchOptions {
  query: string;
  page: number;
  journalArticlesOnly: boolean;
  peerReviewedOnly: boolean;
  fullTextOnly: boolean;
}

export function buildSearchUrl(options: SearchOptions): string {
  const query = new URLSearchParams();
  query.set("pn", String(options.page));
  query.set("ho", "t");
  query.set("include.ft.matches", "t");
  query.set("l", "en");
  query.set("q", options.query.trim());

  // Summon's hash router expects multiple facets in one pipe-delimited `fvf`.
  // Repeating the query key can render a blank results pane.
  const facets: string[] = [];
  if (options.journalArticlesOnly) facets.push("ContentType,Journal Article,f");
  if (options.peerReviewedOnly) facets.push("IsPeerReviewed,true,f");
  if (options.fullTextOnly) facets.push("IsFullText,true,f");
  if (facets.length > 0) query.set("fvf", facets.join("|"));

  return `${SUMMON_ORIGIN}/#!/search?${query.toString()}`;
}

export function isTrustedSummonLink(value: string): boolean {
  try {
    const url = new URL(value);
    return (
      url.protocol === "https:" &&
      url.hostname === "nus.summon.serialssolutions.com" &&
      (url.pathname.startsWith("/2.0.0/link/") || url.pathname === "/search")
    );
  } catch {
    return false;
  }
}

/**
 * Allow only public http(s) targets. Loopback, private, and link-local hosts are
 * rejected so a manifest row can never point the browser at something on the LAN.
 */
export function isSafeExternalHttpUrl(value: string): boolean {
  let url: URL;
  try {
    url = new URL(value);
  } catch {
    return false;
  }
  if (url.protocol !== "https:" && url.protocol !== "http:") return false;
  if (url.username || url.password) return false;

  const host = url.hostname.replace(/^\[|\]$/g, "").toLowerCase();
  if (!host) return false;
  if (host === "localhost" || host.endsWith(".localhost")) return false;
  if (host === "::1" || /^fe80:/i.test(host) || /^f[cd][0-9a-f]{2}:/i.test(host)) return false;
  if (/^(?:127|0|10)\./.test(host)) return false;
  if (/^192\.168\./.test(host)) return false;
  if (/^172\.(?:1[6-9]|2\d|3[01])\./.test(host)) return false;
  if (/^169\.254\./.test(host)) return false;
  return true;
}

/**
 * Rewrite a publisher URL into its NUS EZproxy host form, e.g.
 * `pubs.acs.org/doi/x` -> `pubs-acs-org.libproxy1.nus.edu.sg/doi/x`.
 *
 * NUS serves `*.libproxy1.nus.edu.sg` by wildcard, and this form lands directly
 * on the licensed resource. The `login?url=` form drops the target for hosts it
 * does not recognise and silently returns the proxy menu instead.
 */
export function nusProxyUrl(proxyOrigin: string, target: string): string {
  const proxyHost = new URL(proxyOrigin).hostname;
  const url = new URL(target);
  if (url.hostname === proxyHost || url.hostname.endsWith(`.${proxyHost}`)) return url.toString();
  url.protocol = "https:";
  url.hostname = `${url.hostname.replace(/\./g, "-")}.${proxyHost}`;
  url.port = "";
  return url.toString();
}

/** True once a URL has been routed onto the library proxy's rewritten host space. */
/**
 * Rewrite a dotted EZproxy host (pubs.aip.org.libproxy1.nus.edu.sg) to the
 * hyphenated form (pubs-aip-org.libproxy1.nus.edu.sg). The proxy's wildcard
 * certificate covers one label only, so the dotted form fails TLS. Returns
 * undefined when the URL is not a dotted proxy host.
 */
export function hyphenateProxyHost(proxyOrigin: string, value: string): string | undefined {
  try {
    const proxyHost = new URL(proxyOrigin).hostname;
    const url = new URL(value);
    if (!url.hostname.endsWith(`.${proxyHost}`)) return undefined;
    const prefix = url.hostname.slice(0, -(proxyHost.length + 1));
    if (!prefix.includes(".")) return undefined;
    url.hostname = `${prefix.replace(/\./g, "-")}.${proxyHost}`;
    return url.toString();
  } catch {
    return undefined;
  }
}

export function isNusProxiedUrl(proxyOrigin: string, value: string): boolean {
  try {
    const proxyHost = new URL(proxyOrigin).hostname;
    const host = new URL(value).hostname;
    return host.endsWith(`.${proxyHost}`) && host !== `login.${proxyHost}`;
  } catch {
    return false;
  }
}

/** Turn a manifest cell — bare DOI, doi.org link, or publisher URL — into a fetchable URL. */
export function referenceTargetUrl(value: string): string | undefined {
  const trimmed = value.trim();
  if (!trimmed) return undefined;
  if (/^https?:\/\//i.test(trimmed)) {
    return isSafeExternalHttpUrl(trimmed) ? trimmed : undefined;
  }
  const doi = extractDoi(trimmed);
  return doi ? `https://doi.org/${doi}` : undefined;
}

export function sanitizeFilename(value: string, extension = ".pdf"): string {
  const ext = extension.startsWith(".") ? extension : `.${extension}`;
  let base = value
    .normalize("NFKC")
    .replace(/[<>:"/\\|?*\u0000-\u001F]/g, "_")
    .replace(/[. ]+$/g, "")
    .replace(/\s+/g, " ")
    .trim();

  if (!base) base = "paper";
  if (base.length > 160) base = base.slice(0, 160).trimEnd();
  if (!base.toLowerCase().endsWith(ext.toLowerCase())) base += ext;
  return base;
}

export function filenameFromDisposition(header: string | undefined): string | undefined {
  if (!header) return undefined;
  const encoded = /filename\*=UTF-8''([^;]+)/i.exec(header)?.[1];
  if (encoded) {
    try {
      return decodeURIComponent(encoded.replace(/^['"]|['"]$/g, ""));
    } catch {
      // Fall through to the plain filename form.
    }
  }
  return /filename\s*=\s*["']?([^;"']+)/i.exec(header)?.[1]?.trim();
}

/** Require a real PDF file signature; URL suffixes and MIME headers can be SSO HTML. */
export function hasPdfSignature(value: Uint8Array): boolean {
  return value.byteLength >= 5 && Buffer.from(value.subarray(0, 5)).toString("ascii") === "%PDF-";
}

export function pathInside(parent: string, childName: string): string {
  const candidate = path.resolve(parent, childName);
  const relative = path.relative(path.resolve(parent), candidate);
  if (relative.startsWith("..") || path.isAbsolute(relative)) {
    throw new Error("Resolved download path escapes the configured download directory.");
  }
  return candidate;
}

export function scoreStudentAccessControl(pageText: string, label: string): number {
  if (!/\bstaff\b/i.test(pageText) || !/\bstudent(?:s)?\b/i.test(pageText)) return 0;
  if (!/\bstudent(?:s)?\b/i.test(label) || /staff/i.test(label)) return 0;

  let score = 10;
  if (/^(nus\s+)?student(?:s)?$/i.test(label.trim())) score += 100;
  if (/student\s+(login|sign[ -]?in|access)/i.test(label)) score += 70;
  if (/current|undergraduate|graduate/i.test(label)) score += 20;
  if (/prospective|apply|admission/i.test(label)) score -= 100;
  return Math.max(0, score);
}

/** High-confidence detection for the NUS e-resources acceptable-use identity gate. */
export function isNusEresourcesIdentityGate(pageText: string, url = ""): boolean {
  const text = pageText.normalize("NFKC").toLocaleLowerCase();
  const policySignals = [
    "appropriate use of e-resources",
    "acceptable use policy",
    "licensed by nus libraries",
    "by proceeding on this site",
    "access to the licensed electronic resources",
    "educational, scholarly, research purposes",
  ];
  const identitySignals = [
    "nus staff/cfs",
    "nus current student",
    "nus alumni",
    "i am a",
  ];
  const policyMatches = policySignals.filter((signal) => text.includes(signal)).length;
  const identityMatches = identitySignals.filter((signal) => text.includes(signal)).length;
  const nusContext = /nus\s+libraries|national university of singapore/i.test(pageText) ||
    /(?:^|\.)nus\.edu\.sg|libproxy\d*\.nus\.edu\.sg/i.test(url);
  return nusContext && policyMatches >= 2 && identityMatches >= 2;
}

export function scoreNusCurrentStudentControl(
  pageText: string,
  label: string,
  url = "",
): number {
  if (!isNusEresourcesIdentityGate(pageText, url)) return 0;
  const normalized = label.normalize("NFKC").replace(/\s+/g, " ").trim();
  if (!/\bstudent(?:s)?\b/i.test(normalized)) return 0;
  if (/staff|cfs|alumni|prospective|admission/i.test(normalized)) return 0;
  let score = 200;
  if (/\bcurrent\s+student\b/i.test(normalized)) score += 250;
  if (/^nus\s+current\s+student$/i.test(normalized)) score += 300;
  return score;
}

/** Detect the NUS ADFS credential page without depending on one language or button label. */
export function isNusAdfsSignInPage(pageText: string, url = ""): boolean {
  const text = pageText.normalize("NFKC").toLocaleLowerCase();
  const signals = [
    "please sign in with your nus-id",
    "nus-id@u.nus.edu",
    "register mfa",
    "reset mfa",
    "change password",
    "forgot password",
    "property of nus and for authorized users only",
    "start connecting",
  ];
  const matches = signals.filter((signal) => text.includes(signal)).length;
  const adfsUrl = /^https:\/\/vafs\.u\.nus\.edu\/adfs\/ls\//i.test(url);
  const nusContext = /national university of singapore|\bnus\b/i.test(pageText) || adfsUrl;
  return nusContext && (adfsUrl ? matches >= 1 : matches >= 3);
}

const AUTH_ENDPOINT_PATH =
  /^\/(?:login|signin|sign-in|logon|adfs|saml|saml2|sso|shibboleth|idp|oauth2?|session)(?:\/|$)/i;

/**
 * Decide whether a page is really a credential wall.
 *
 * Every publisher article page carries "Sign in" and "Password" in its header,
 * and plenty of them put "author" in the path, so matching those words or a
 * loose `auth` substring flags fully readable full text as a login page. Require
 * a visible credential form, an auth endpoint path, or the NUS ADFS signature.
 */
export function isLikelySignInPage(
  pageText: string,
  url: string,
  hasVisiblePasswordField: boolean,
): boolean {
  if (isNusAdfsSignInPage(pageText, url)) return true;
  if (hasVisiblePasswordField) return true;
  try {
    return AUTH_ENDPOINT_PATH.test(new URL(url).pathname);
  } catch {
    return false;
  }
}

/**
 * True when a publisher answered with a bot check (Cloudflare interstitial,
 * ScienceDirect's cra_js_challenge bounce) instead of the content. The check
 * is aimed at automated browsers, so the automation must stop and hand the
 * article to the user rather than retry or try to get past it.
 */
export function isBotChallengePage(title: string, url: string, bodyText = ""): boolean {
  if (/[?&]ref=cra_js_challenge\b/i.test(url)) return true;
  if (/^\s*(?:(?:just a moment|attention required|verify you are human|one more step)\b|请稍候)/i.test(title)) return true;
  return /verifying you are human|checking your browser before accessing|cf-chl-|challenge-platform/i.test(
    bodyText.slice(0, 20_000),
  );
}

/** True when the URL path is an identity-provider endpoint (not merely "author" in the path). */
export function isAuthEndpointUrl(url: string): boolean {
  try {
    return AUTH_ENDPOINT_PATH.test(new URL(url).pathname);
  } catch {
    return false;
  }
}

const SCIENCEDIRECT_PII = /\/pii\/(S?[0-9X]{15,17})/i;

function articleKey(url: string): { pii?: string; doi?: string } {
  return {
    pii: SCIENCEDIRECT_PII.exec(url)?.[1]?.toUpperCase(),
    doi: extractDoi(url),
  };
}

/**
 * True when a link names a different article than the page it sits on.
 *
 * Publisher pages list PDF links for cited and recommended papers too. Clicking
 * one of those saves the wrong paper, so a link carrying another PII or DOI is
 * not a candidate for this article.
 */
export function pointsToOtherArticle(href: string, pageUrl: string): boolean {
  let absolute: string;
  try {
    absolute = new URL(href, pageUrl).href;
  } catch {
    return false;
  }
  const page = articleKey(pageUrl);
  const link = articleKey(absolute);
  if (page.pii && link.pii) return page.pii !== link.pii;
  if (page.doi && link.doi) return !page.doi.startsWith(link.doi) && !link.doi.startsWith(page.doi);
  return false;
}

/** Rank safe full-text/PDF controls, including NUS resolver detail-page buttons. */
export function scoreFullTextCandidate(
  text: string,
  href = "",
  preferredLabels: readonly string[] = [],
): number {
  let score = 0;
  if (/download\s*(full\s*text\s*)?pdf/i.test(text)) score += 100;
  if (/\b(view|open|full[ -]?text)?\s*pdf\b/i.test(text)) score += 70;
  if (/^\s*full\s+text\s+online\s*$/i.test(text)) score += 110;
  if (/download|full text/i.test(text)) score += 30;
  if (/\.pdf(?:$|[?#])/i.test(href)) score += 60;

  const normalizedText = text.toLocaleLowerCase();
  for (const label of preferredLabels) {
    const normalizedLabel = label.toLocaleLowerCase();
    if (normalizedText === normalizedLabel) score += 120;
    else if (normalizedText.includes(normalizedLabel)) score += 40;
  }
  if (/citation|ris|bibtex|supplement/i.test(text)) score -= 100;
  return Math.max(0, score);
}

/**
 * True when an error means the Chromium session itself is gone, rather than the
 * page merely refusing to cooperate. Every later call fails the same way until
 * the session is rebuilt, so callers treat this differently from a page miss.
 */
export function isBrowserSessionLost(error: unknown): boolean {
  const message = error instanceof Error ? error.message : String(error);
  return /Target page, context or browser has been closed|browser has been closed|Browser closed|Target closed|Cannot start the NUS browser profile/i.test(
    message,
  );
}

/** Extract a DOI from resolver URLs, decoded query strings, or page text. */
export function extractDoi(value: string): string | undefined {
  let decoded = value;
  try {
    decoded = decodeURIComponent(value);
  } catch {
    // The original value may already be decoded or contain an incomplete escape.
  }
  const match = /\b10\.\d{4,9}\/[A-Z0-9][A-Z0-9._;()/:+-]*/i.exec(decoded);
  return match?.[0].replace(/[),.;:\]}]+$/g, "").toLowerCase();
}
