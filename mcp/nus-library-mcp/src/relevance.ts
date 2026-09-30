export interface RelevanceDocument {
  title?: string;
  abstract?: string;
  snippet?: string;
  keywords?: string[] | string;
  authors?: string;
  publication?: string;
  contentType?: string;
}

export interface RelevanceScore {
  /** Combined lexical relevance, normalized to the inclusive range 0..1. */
  score: number;
  cosine: number;
  coverage: number;
  matchedTerms: string[];
  queryTerms: string[];
}

export interface RankedResult<T> {
  item: T;
  rank: number;
  relevance: RelevanceScore;
}

export interface RankOptions {
  /** Discard results below this score. Values outside 0..1 are clamped. */
  minScore?: number;
  /** Limit the number returned after sorting. */
  limit?: number;
}

const TOKEN_PATTERN = /[\p{L}\p{N}]+(?:[-'][\p{L}\p{N}]+)*/gu;
const FIELD_WEIGHTS: ReadonlyArray<readonly [keyof RelevanceDocument, number]> = [
  ["title", 4],
  ["keywords", 3],
  ["abstract", 2],
  ["snippet", 2],
  ["publication", 0.75],
  ["authors", 0.5],
  ["contentType", 0.25],
];

function clamp01(value: number): number {
  return Math.max(0, Math.min(1, Number.isFinite(value) ? value : 0));
}

function roundScore(value: number): number {
  return Math.round(clamp01(value) * 1_000_000) / 1_000_000;
}

/** Tokenize Latin, CJK, and other Unicode text without locale-specific dependencies. */
export function tokenizeForRelevance(value: unknown): string[] {
  const text = Array.isArray(value) ? value.join(" ") : typeof value === "string" ? value : "";
  return (text.normalize("NFKC").toLocaleLowerCase().match(TOKEN_PATTERN) ?? []).filter(Boolean);
}

function termFrequency(tokens: readonly string[], weight = 1): Map<string, number> {
  const frequencies = new Map<string, number>();
  for (const token of tokens) frequencies.set(token, (frequencies.get(token) ?? 0) + weight);
  return frequencies;
}

function documentVector(document: RelevanceDocument): Map<string, number> {
  const vector = new Map<string, number>();
  for (const [field, weight] of FIELD_WEIGHTS) {
    for (const token of tokenizeForRelevance(document[field])) {
      vector.set(token, (vector.get(token) ?? 0) + weight);
    }
  }
  return vector;
}

function cosineSimilarity(left: Map<string, number>, right: Map<string, number>): number {
  let dot = 0;
  let leftMagnitude = 0;
  let rightMagnitude = 0;
  for (const value of left.values()) leftMagnitude += value * value;
  for (const [term, value] of right) {
    rightMagnitude += value * value;
    dot += value * (left.get(term) ?? 0);
  }
  if (leftMagnitude === 0 || rightMagnitude === 0) return 0;
  return clamp01(dot / Math.sqrt(leftMagnitude * rightMagnitude));
}

/**
 * Score a search result using weighted lexical cosine similarity and unique-query-term coverage.
 * This intentionally has no network or embedding dependency, so agents can rank in parallel/offline.
 */
export function scoreRelevance(query: string, document: RelevanceDocument): RelevanceScore {
  const queryTerms = [...new Set(tokenizeForRelevance(query))];
  if (queryTerms.length === 0) {
    return { score: 0, cosine: 0, coverage: 0, matchedTerms: [], queryTerms: [] };
  }

  const queryVector = termFrequency(tokenizeForRelevance(query));
  const candidateVector = documentVector(document);
  const matchedTerms = queryTerms.filter((term) => candidateVector.has(term));
  const cosine = cosineSimilarity(queryVector, candidateVector);
  const coverage = matchedTerms.length / queryTerms.length;
  return {
    score: roundScore(cosine * 0.65 + coverage * 0.35),
    cosine: roundScore(cosine),
    coverage: roundScore(coverage),
    matchedTerms,
    queryTerms,
  };
}

/** Stable descending rank; ties keep the original search-engine order. */
export function rankSearchResults<T extends RelevanceDocument>(
  query: string,
  results: readonly T[],
  options: RankOptions = {},
): RankedResult<T>[] {
  const minScore = clamp01(options.minScore ?? 0);
  const limit = Math.max(0, Math.floor(options.limit ?? results.length));
  return results
    .map((item, originalIndex) => ({ item, originalIndex, relevance: scoreRelevance(query, item) }))
    .filter(({ relevance }) => relevance.score >= minScore)
    .sort((a, b) => b.relevance.score - a.relevance.score || a.originalIndex - b.originalIndex)
    .slice(0, limit)
    .map(({ item, relevance }, index) => ({ item, relevance, rank: index + 1 }));
}
