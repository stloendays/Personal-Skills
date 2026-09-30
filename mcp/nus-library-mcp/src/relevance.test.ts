import assert from "node:assert/strict";
import test from "node:test";
import { rankSearchResults, scoreRelevance, tokenizeForRelevance } from "./relevance.js";

test("tokenization supports Unicode and normalization", () => {
  assert.deepEqual(tokenizeForRelevance("Ｇraph-based 方法"), ["graph-based", "方法"]);
});

test("lexical relevance is normalized and reports coverage", () => {
  const score = scoreRelevance("graph neural networks", {
    title: "Graph neural networks for recommendation",
    snippet: "A graph learning survey",
  });
  assert.ok(score.score > 0.7 && score.score <= 1);
  assert.equal(score.coverage, 1);
  assert.deepEqual(score.matchedTerms, ["graph", "neural", "networks"]);
  assert.equal(scoreRelevance("", { title: "anything" }).score, 0);
});

test("rankSearchResults sorts stably, filters, and limits", () => {
  const results = [
    { id: "weak", title: "Graph databases" },
    { id: "best", title: "Graph neural networks" },
    { id: "unrelated", title: "Marine biology" },
  ];
  const ranked = rankSearchResults("graph neural networks", results, { minScore: 0.2, limit: 2 });
  assert.deepEqual(ranked.map(({ item }) => item.id), ["best", "weak"]);
  assert.deepEqual(ranked.map(({ rank }) => rank), [1, 2]);
  assert.ok(ranked.every(({ relevance }) => relevance.score >= 0 && relevance.score <= 1));
});
