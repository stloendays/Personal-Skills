import assert from "node:assert/strict";
import test from "node:test";
import path from "node:path";
import {
  buildSearchUrl,
  extractDoi,
  filenameFromDisposition,
  hasPdfSignature,
  isLikelySignInPage,
  isNusProxiedUrl,
  isSafeExternalHttpUrl,
  isTrustedSummonLink,
  isNusEresourcesIdentityGate,
  isNusAdfsSignInPage,
  nusProxyUrl,
  pathInside,
  referenceTargetUrl,
  sanitizeFilename,
  scoreFullTextCandidate,
  scoreNusCurrentStudentControl,
  scoreStudentAccessControl,
} from "./utils.js";

test("buildSearchUrl encodes the query and requested facets", () => {
  const url = buildSearchUrl({
    query: "graph neural networks",
    page: 2,
    journalArticlesOnly: true,
    peerReviewedOnly: true,
    fullTextOnly: true,
  });
  assert.match(url, /q=graph\+neural\+networks/);
  assert.match(url, /pn=2/);
  assert.match(url, /ContentType%2CJournal\+Article%2Cf/);
  assert.match(url, /IsPeerReviewed%2Ctrue%2Cf/);
  assert.match(url, /%7C/);
});

test("trusted Summon links reject arbitrary hosts", () => {
  assert.equal(
    isTrustedSummonLink("https://nus.summon.serialssolutions.com/2.0.0/link/0/token"),
    true,
  );
  assert.equal(isTrustedSummonLink("https://example.com/2.0.0/link/0/token"), false);
  assert.equal(isTrustedSummonLink("javascript:alert(1)"), false);
});

test("sanitizeFilename removes Windows-special characters", () => {
  assert.equal(sanitizeFilename('A: paper / with * chars?.pdf'), "A_ paper _ with _ chars_.pdf");
  assert.equal(sanitizeFilename("   "), "paper.pdf");
});

test("filenameFromDisposition supports UTF-8 and plain names", () => {
  assert.equal(filenameFromDisposition("attachment; filename=paper.pdf"), "paper.pdf");
  assert.equal(
    filenameFromDisposition("attachment; filename*=UTF-8''graph%20paper.pdf"),
    "graph paper.pdf",
  );
});

test("PDF signature rejects HTML returned by an SSO redirect", () => {
  assert.equal(hasPdfSignature(Buffer.from("%PDF-1.7\n")), true);
  assert.equal(hasPdfSignature(Buffer.from("<!DOCTYPE html><title>Sign in</title>")), false);
});

test("pathInside prevents traversal", () => {
  const root = path.resolve("downloads");
  assert.equal(pathInside(root, "paper.pdf"), path.join(root, "paper.pdf"));
  assert.throws(() => pathInside(root, "../outside.pdf"));
});

test("student access template only scores explicit staff/student choices", () => {
  const page = "Choose your account type: Staff or Student";
  assert.ok(scoreStudentAccessControl(page, "Student") > 100);
  assert.equal(scoreStudentAccessControl(page, "Staff"), 0);
  assert.equal(scoreStudentAccessControl("Welcome students", "Student"), 0);
  assert.equal(scoreStudentAccessControl(page, "Prospective student admission"), 0);
});

test("full-text candidates prioritize the NUS resolver's extra online hop", () => {
  const labels = ["Download PDF", "Full Text Online", "PDF"];
  assert.ok(scoreFullTextCandidate("Full Text Online", "", labels) > 200);
  assert.ok(
    scoreFullTextCandidate("Download PDF", "https://publisher.example/paper.pdf", labels) >
      scoreFullTextCandidate("Export Citation", "", labels),
  );
  assert.equal(scoreFullTextCandidate("Email", "", labels), 0);
});

test("extractDoi reads encoded NUS resolver links", () => {
  assert.equal(
    extractDoi("https://resolver.test/?rft_id=info:doi/10.14778%2F3712221.3712222"),
    "10.14778/3712221.3712222",
  );
  assert.equal(extractDoi("no identifier here"), undefined);
});

test("NUS acceptable-use gate is detected without confusing policy text for a password form", () => {
  const page = `NUS Libraries
Appropriate Use of E-Resources Licensed by NUS Libraries
Access to the licensed electronic resources is for appropriate use.
By proceeding on this site, you confirm that you have read this Acceptable Use Policy.
I am a ... NUS Staff/CFS NUS Alumni NUS Current Student`;
  const url = "https://libproxy1.nus.edu.sg/login";
  assert.equal(isNusEresourcesIdentityGate(page, url), true);
  assert.ok(scoreNusCurrentStudentControl(page, "NUS Current Student", url) > 700);
  assert.equal(scoreNusCurrentStudentControl(page, "NUS Staff/CFS", url), 0);
  assert.equal(scoreNusCurrentStudentControl("Password reset for students", "Student", url), 0);
});

test("NUS ADFS sign-in page uses several independent signals", () => {
  const page = `NUS National University of Singapore
Sign in
Please sign in with your NUS-ID, e.g. NUS-ID@u.nus.edu or NUS-ID
Change Password Forgot Password Register MFA Reset MFA
Property of NUS and for authorized users only.`;
  assert.equal(isNusAdfsSignInPage(page, "https://vafs.u.nus.edu/adfs/ls/"), true);
  assert.equal(isNusAdfsSignInPage("Generic publisher sign in", "https://example.com/login"), false);
});

test("isSafeExternalHttpUrl rejects non-public and non-http targets", () => {
  assert.equal(isSafeExternalHttpUrl("https://doi.org/10.3390/s22093310"), true);
  assert.equal(isSafeExternalHttpUrl("http://www.mdpi.com/paper.pdf"), true);
  assert.equal(isSafeExternalHttpUrl("file:///D:/secret.pdf"), false);
  assert.equal(isSafeExternalHttpUrl("https://user:pass@example.com/a.pdf"), false);
  assert.equal(isSafeExternalHttpUrl("http://localhost:43127/api/config"), false);
  assert.equal(isSafeExternalHttpUrl("http://127.0.0.1/a.pdf"), false);
  assert.equal(isSafeExternalHttpUrl("http://192.168.1.10/a.pdf"), false);
  assert.equal(isSafeExternalHttpUrl("http://172.16.4.4/a.pdf"), false);
  assert.equal(isSafeExternalHttpUrl("http://172.32.4.4/a.pdf"), true);
  assert.equal(isSafeExternalHttpUrl("http://169.254.169.254/latest/meta-data"), false);
  assert.equal(isSafeExternalHttpUrl("http://[::1]/a.pdf"), false);
});

test("referenceTargetUrl accepts bare DOIs, doi.org links and article URLs", () => {
  assert.equal(
    referenceTargetUrl("10.3390/s22093310"),
    "https://doi.org/10.3390/s22093310",
  );
  assert.equal(
    referenceTargetUrl("  doi:10.1021/acs.chas.5c00134 "),
    "https://doi.org/10.1021/acs.chas.5c00134",
  );
  assert.equal(
    referenceTargetUrl("https://www.nature.com/articles/s41598-025-11185-6"),
    "https://www.nature.com/articles/s41598-025-11185-6",
  );
  assert.equal(referenceTargetUrl(""), undefined);
  assert.equal(referenceTargetUrl("not a reference"), undefined);
  assert.equal(referenceTargetUrl("http://127.0.0.1/a.pdf"), undefined);
});

test("nusProxyUrl rewrites the publisher host into the NUS proxy host space", () => {
  assert.equal(
    nusProxyUrl("https://libproxy1.nus.edu.sg", "https://pubs.acs.org/doi/10.1021/acs.chas.5c00134"),
    "https://pubs-acs-org.libproxy1.nus.edu.sg/doi/10.1021/acs.chas.5c00134",
  );
  assert.equal(
    nusProxyUrl("https://libproxy1.nus.edu.sg", "https://www.mdpi.com/1424-8220/22/9/3310?x=1#y"),
    "https://www-mdpi-com.libproxy1.nus.edu.sg/1424-8220/22/9/3310?x=1#y",
  );
  // Already proxied targets must not be wrapped twice.
  assert.equal(
    nusProxyUrl("https://libproxy1.nus.edu.sg", "https://pubs-acs-org.libproxy1.nus.edu.sg/doi/x"),
    "https://pubs-acs-org.libproxy1.nus.edu.sg/doi/x",
  );
});

test("isNusProxiedUrl separates a proxied resource from the proxy login host", () => {
  assert.equal(isNusProxiedUrl("https://libproxy1.nus.edu.sg", "https://pubs-acs-org.libproxy1.nus.edu.sg/doi/x"), true);
  assert.equal(isNusProxiedUrl("https://libproxy1.nus.edu.sg", "https://login.libproxy1.nus.edu.sg/menu"), false);
  assert.equal(isNusProxiedUrl("https://libproxy1.nus.edu.sg", "https://pubs.acs.org/doi/x"), false);
  assert.equal(isNusProxiedUrl("https://libproxy1.nus.edu.sg", "not a url"), false);
});

test("isLikelySignInPage ignores a publisher page that merely offers sign-in", () => {
  const acs = `ACS Publications Sign in Register Password Integrated Fault Tree Analysis
Download PDF View Full Text`;
  const acsUrl = "https://pubs-acs-org.libproxy1.nus.edu.sg/doi/10.1021/acs.chas.5c00134";
  assert.equal(isLikelySignInPage(acs, acsUrl, false), false);
  // "author" in the path must not read as an auth endpoint.
  assert.equal(isLikelySignInPage(acs, "https://pubs.acs.org/author/Zhao%2C+Y", false), false);
  // A visible credential form is real evidence.
  assert.equal(isLikelySignInPage(acs, acsUrl, true), true);
  // So is an auth endpoint path.
  assert.equal(isLikelySignInPage("", "https://login.libproxy1.nus.edu.sg/login?qurl=x", false), true);
  assert.equal(isLikelySignInPage("", "https://vafs.u.nus.edu/adfs/ls/?wa=x", false), true);
});
