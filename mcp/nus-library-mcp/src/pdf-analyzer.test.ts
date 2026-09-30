import assert from "node:assert/strict";
import { mkdtemp, readFile, rm, writeFile } from "node:fs/promises";
import os from "node:os";
import path from "node:path";
import test from "node:test";
import { analyzePdf, extractStructuredFields, resolveAnalysisDir } from "./pdf-analyzer.js";

function minimalPdf(lines: string[]): Buffer {
  const escaped = lines.map((line) => line.replace(/([\\()])/g, "\\$1"));
  const stream = `BT /F1 11 Tf 72 740 Td 14 TL ${escaped.map((line, index) => `${index ? "T* " : ""}(${line}) Tj`).join(" ")} ET`;
  const objects = [
    "<< /Type /Catalog /Pages 2 0 R >>",
    "<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
    "<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Resources << /Font << /F1 4 0 R >> >> /Contents 5 0 R >>",
    "<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>",
    `<< /Length ${Buffer.byteLength(stream)} >>\nstream\n${stream}\nendstream`,
  ];
  let pdf = "%PDF-1.4\n";
  const offsets = [0];
  objects.forEach((object, index) => {
    offsets.push(Buffer.byteLength(pdf));
    pdf += `${index + 1} 0 obj\n${object}\nendobj\n`;
  });
  const xref = Buffer.byteLength(pdf);
  pdf += `xref\n0 ${objects.length + 1}\n0000000000 65535 f \n`;
  pdf += offsets.slice(1).map((offset) => `${String(offset).padStart(10, "0")} 00000 n \n`).join("");
  pdf += `trailer\n<< /Size ${objects.length + 1} /Root 1 0 R >>\nstartxref\n${xref}\n%%EOF\n`;
  return Buffer.from(pdf, "binary");
}

test("extractStructuredFields finds scholarly metadata and sections", () => {
  const fields = extractStructuredFields(`A Useful Graph Study
doi: 10.1234/ABC.567.
Abstract
We study graph neural networks.
Keywords
graphs; neural networks; ranking
1 Introduction
Background text.
2 Methods
We trained a message passing model.
3 Results
Accuracy improved by ten percent.
4 Conclusion
The method was effective.
References
Example reference.`);
  assert.equal(fields.title, "A Useful Graph Study");
  assert.equal(fields.doi, "10.1234/abc.567");
  assert.match(fields.abstract || "", /graph neural networks/);
  assert.match(fields.methods || "", /message passing/);
  assert.match(fields.results || "", /Accuracy improved/);
  assert.match(fields.conclusion || "", /effective/);
  assert.deepEqual(fields.keywords, ["graphs", "neural networks", "ranking"]);
});

test("resolveAnalysisDir honors the dedicated and data-root environment variables", () => {
  assert.equal(resolveAnalysisDir({ NUS_MCP_ANALYSIS_DIR: "X:/custom" }), path.resolve("X:/custom"));
  assert.equal(resolveAnalysisDir({ NUS_MCP_DATA_DIR: "X:/data" }), path.resolve("X:/data", "analysis"));
});

test("analyzePdf extracts a real minimal PDF and writes structured JSON", async () => {
  const temporary = await mkdtemp(path.join(os.tmpdir(), "nus-pdf-test-"));
  try {
    const pdfPath = path.join(temporary, "sample.pdf");
    await writeFile(pdfPath, minimalPdf([
      "Graph Neural Network Study",
      "Abstract",
      "Graph neural networks improve ranking.",
      "Methods",
      "We trained a graph model.",
      "Results",
      "The model improved accuracy.",
      "Conclusion",
      "Graph learning was effective.",
    ]));
    const result = await analyzePdf(pdfPath, "graph neural networks", path.join(temporary, "analysis"));
    assert.equal(result.pageCount, 1);
    assert.ok(result.fullTextCharacters > 80);
    assert.ok((result.relevance?.score || 0) > 0.5);
    assert.match(result.abstract || "", /Graph neural networks improve ranking/);
    assert.match(result.methods || "", /trained a graph model/);
    assert.match(result.results || "", /improved accuracy/);
    assert.match(result.conclusion || "", /effective/);
    const saved = JSON.parse(await readFile(result.jsonPath, "utf8")) as { sourcePath: string };
    assert.equal(saved.sourcePath, path.resolve(pdfPath));
  } finally {
    await rm(temporary, { recursive: true, force: true });
  }
});

test("analyzePdf rejects non-PDF files before loading the parser", async () => {
  await assert.rejects(() => analyzePdf("notes.txt"), /Only \.pdf files/);
});
