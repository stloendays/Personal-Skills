import { mkdir, readFile, readdir, stat, writeFile } from "node:fs/promises";
import path from "node:path";
import { scoreRelevance, type RelevanceScore } from "./relevance.js";

const DEFAULT_MAX_FILE_BYTES = 100 * 1024 * 1024;
const DEFAULT_MAX_PAGES = 250;
const DEFAULT_MAX_TEXT_CHARACTERS = 2_000_000;
const MAX_SECTION_CHARACTERS = 30_000;

export interface PdfStructuredFields {
  title?: string;
  doi?: string;
  abstract?: string;
  methods?: string;
  results?: string;
  conclusion?: string;
  keywords: string[];
}

export interface PdfAnalysisResult extends PdfStructuredFields {
  sourcePath: string;
  jsonPath: string;
  analyzedAt: string;
  pageCount: number;
  analyzedPages: number;
  fullTextCharacters: number;
  relevance?: RelevanceScore;
  warnings: string[];
}

export interface DirectoryAnalysisResult {
  directory: string;
  outputDir: string;
  analyzed: PdfAnalysisResult[];
  errors: Array<{ sourcePath: string; error: string }>;
}

function cleanText(value: string): string {
  return value
    .replace(/\u0000/g, "")
    .replace(/\r\n?/g, "\n")
    .replace(/[ \t]+/g, " ")
    .replace(/ *\n */g, "\n")
    .replace(/\n{3,}/g, "\n\n")
    .trim();
}

function clip(value: string | undefined): string | undefined {
  if (!value) return undefined;
  const cleaned = cleanText(value);
  return cleaned ? cleaned.slice(0, MAX_SECTION_CHARACTERS) : undefined;
}

function metadataString(info: Record<string, unknown> | undefined, key: string): string | undefined {
  const value = info?.[key];
  return typeof value === "string" ? clip(value) : undefined;
}

const SECTION_HEADING =
  "abstract|keywords?|index terms?|introduction|background|related work|literature review|materials?(?: and methods?)?|methods?|methodology|experimental(?: setup| design)?|results?(?: and discussion)?|findings|discussion|conclusions?|summary|acknowledg(?:e)?ments?|references|bibliography|appendix";

function section(text: string, headings: string): string | undefined {
  const pattern = new RegExp(
    `(?:^|\\n)\\s*(?:\\d+(?:\\.\\d+)*[.)]?\\s*)?(?:${headings})\\s*[:.-]?\\s*(?:\\n|$)([\\s\\S]*?)(?=\\n\\s*(?:\\d+(?:\\.\\d+)*[.)]?\\s*)?(?:${SECTION_HEADING})\\s*[:.-]?\\s*(?:\\n|$)|$)`,
    "i",
  );
  return clip(pattern.exec(text)?.[1]);
}

function inferTitle(text: string): string | undefined {
  const candidates = text
    .split("\n")
    .map((line) => line.trim())
    .filter(
      (line) =>
        line.length >= 8 &&
        line.length <= 300 &&
        !/^(abstract|keywords?|doi|https?:|www\.|journal|volume|copyright|preprint)\b/i.test(line),
    );
  return clip(candidates[0]);
}

function extractDoi(text: string): string | undefined {
  const match = /\b10\.\d{4,9}\/[A-Z0-9][A-Z0-9._;()/:+-]*/i.exec(text);
  return match?.[0].replace(/[),.;:\]}]+$/g, "").toLowerCase();
}

function extractKeywords(text: string): string[] {
  const raw = section(text, "keywords?|index terms?");
  if (!raw) return [];
  const firstParagraph = raw.split(/\n\n|\n(?=[A-Z][A-Za-z ]{2,40}$)/)[0] ?? raw;
  return [...new Set(firstParagraph.split(/[;,\u2022|]/).map((term) => term.trim()).filter((term) => term.length > 1 && term.length <= 100))].slice(0, 50);
}

/** Extract common scholarly sections from already-extracted PDF text. */
export function extractStructuredFields(
  rawText: string,
  metadata: Record<string, unknown> = {},
): PdfStructuredFields {
  const text = cleanText(rawText);
  const metadataTitle = metadataString(metadata, "Title");
  return {
    title: metadataTitle && !/^(?:untitled|document|microsoft word)$/i.test(metadataTitle)
      ? metadataTitle
      : inferTitle(text),
    doi: extractDoi(text),
    abstract: section(text, "abstract"),
    methods: section(text, "materials?(?: and methods?)?|methods?|methodology|experimental(?: setup| design)?"),
    results: section(text, "results?(?: and discussion)?|findings"),
    conclusion: section(text, "conclusions?|summary"),
    keywords: extractKeywords(text),
  };
}

export function resolveAnalysisDir(env: NodeJS.ProcessEnv = process.env): string {
  if (env.NUS_MCP_ANALYSIS_DIR) return path.resolve(env.NUS_MCP_ANALYSIS_DIR);
  const dataRoot = env.NUS_MCP_DATA_DIR || (process.platform === "win32"
    ? "D:\\NUS-Library-MCP"
    : path.join(process.env.HOME || process.cwd(), ".local", "share", "nus-library-mcp"));
  return path.resolve(dataRoot, "analysis");
}

export function analysisFilename(pdfPath: string): string {
  const base = path.basename(pdfPath, path.extname(pdfPath)).replace(/[^\p{L}\p{N}._ -]+/gu, "_").slice(0, 160) || "paper";
  return `${base}.analysis.json`;
}

function errorMessage(error: unknown): string {
  return error instanceof Error ? error.message : String(error);
}

/**
 * Extract and structure a local PDF. File size, pages, retained text, and section sizes are bounded.
 * Image-only PDFs return a useful warning and empty sections; OCR is deliberately not attempted here.
 */
export async function analyzePdf(
  pdfPath: string,
  query = "",
  outputDir = resolveAnalysisDir(),
): Promise<PdfAnalysisResult> {
  const sourcePath = path.resolve(pdfPath);
  if (path.extname(sourcePath).toLowerCase() !== ".pdf") throw new Error("Only .pdf files can be analyzed.");
  const file = await stat(sourcePath);
  if (!file.isFile()) throw new Error(`PDF path is not a file: ${sourcePath}`);
  if (file.size > DEFAULT_MAX_FILE_BYTES) {
    throw new Error(`PDF is too large (${file.size} bytes); safety limit is ${DEFAULT_MAX_FILE_BYTES} bytes.`);
  }

  const warnings: string[] = [];
  // Load pdf.js only when analysis actually starts. This keeps normal MCP/GUI
  // startup quiet and avoids initializing optional rendering polyfills for
  // sessions that only search or download.
  const { getDocument } = await import("pdfjs-dist/legacy/build/pdf.mjs");
  const loadingTask = getDocument({
    data: new Uint8Array(await readFile(sourcePath)),
    isEvalSupported: false,
    useSystemFonts: true,
    stopAtErrors: false,
  });
  const document = await loadingTask.promise;
  const pageCount = document.numPages;
  const analyzedPages = Math.min(pageCount, DEFAULT_MAX_PAGES);
  const chunks: string[] = [];
  let retainedCharacters = 0;
  for (let pageNumber = 1; pageNumber <= analyzedPages && retainedCharacters < DEFAULT_MAX_TEXT_CHARACTERS; pageNumber += 1) {
    const page = await document.getPage(pageNumber);
    const content = await page.getTextContent();
    const pageText = content.items
      .map((item) => ("str" in item ? `${item.str}${item.hasEOL ? "\n" : " "}` : ""))
      .filter(Boolean)
      .join("");
    chunks.push(pageText);
    retainedCharacters += pageText.length + 1;
    page.cleanup();
  }
  const metadata = await document.getMetadata().catch(() => undefined);
  await document.destroy();
  const rawText = cleanText(chunks.join("\n"));
  const text = rawText.slice(0, DEFAULT_MAX_TEXT_CHARACTERS);
  if (pageCount > DEFAULT_MAX_PAGES) warnings.push(`Only the first ${DEFAULT_MAX_PAGES} of ${pageCount} pages were analyzed.`);
  if (rawText.length > DEFAULT_MAX_TEXT_CHARACTERS) warnings.push(`Extracted text was truncated at ${DEFAULT_MAX_TEXT_CHARACTERS} characters.`);
  if (text.length < 80) warnings.push("Little or no selectable text was found; this may be an image-only PDF requiring OCR.");

  const fields = extractStructuredFields(text, metadata?.info as unknown as Record<string, unknown> | undefined);
  const relevance = query.trim()
    ? scoreRelevance(query, {
        title: fields.title,
        abstract: fields.abstract,
        keywords: fields.keywords,
        snippet: [fields.methods, fields.results, fields.conclusion].filter(Boolean).join(" "),
      })
    : undefined;

  const resolvedOutputDir = path.resolve(outputDir);
  await mkdir(resolvedOutputDir, { recursive: true });
  const jsonPath = path.join(resolvedOutputDir, analysisFilename(sourcePath));
  const result: PdfAnalysisResult = {
    sourcePath,
    jsonPath,
    analyzedAt: new Date().toISOString(),
    pageCount,
    analyzedPages,
    fullTextCharacters: text.length,
    ...fields,
    relevance,
    warnings,
  };
  await writeFile(jsonPath, `${JSON.stringify(result, null, 2)}\n`, "utf8");
  return result;
}

/** Analyze all top-level PDFs in deterministic filename order, continuing past individual failures. */
export async function analyzePdfDirectory(
  directory: string,
  query = "",
  outputDir = resolveAnalysisDir(),
): Promise<DirectoryAnalysisResult> {
  const resolvedDirectory = path.resolve(directory);
  const entries = (await readdir(resolvedDirectory, { withFileTypes: true }))
    .filter((entry) => entry.isFile() && path.extname(entry.name).toLowerCase() === ".pdf")
    .sort((a, b) => a.name.localeCompare(b.name));
  const analyzed: PdfAnalysisResult[] = [];
  const errors: Array<{ sourcePath: string; error: string }> = [];
  for (const entry of entries) {
    const sourcePath = path.join(resolvedDirectory, entry.name);
    try {
      analyzed.push(await analyzePdf(sourcePath, query, outputDir));
    } catch (error) {
      errors.push({ sourcePath, error: errorMessage(error) });
    }
  }
  return { directory: resolvedDirectory, outputDir: path.resolve(outputDir), analyzed, errors };
}
