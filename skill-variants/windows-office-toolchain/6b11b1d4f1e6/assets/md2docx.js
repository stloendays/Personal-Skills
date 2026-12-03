// md2docx.js — lightweight Markdown-ish → .docx converter for printed study notes.
// Usage: node tools/md2docx.js input.md output.docx
// Supported block syntax:
//   # / ## / ###      headings (H1..H3)
//   plain lines        paragraphs (consecutive lines joined)
//   - item / * item    bullets (indent 2 spaces per level, max 3 levels)
//   1. item            numbered list (restarts per list)
//   | a | b |          tables (first row header, second row |---| separator optional)
//   $$ ... $$          display formula (single line)
//   > text             callout / note (left border)
//   ---pagebreak       page break
//   ---                horizontal rule
//   %%title: ...       document title (cover page)  %%subtitle: ... %%author: ... %%date: ... %%toc
//   ```                code block (monospace)
// Inline: **bold**, `code`, $formula$ (Cambria Math), inside formulas: x_{ab} x^{2} x_i x^2

const fs = require("fs");
const path = require("path");
const {
  Document, Packer, Paragraph, TextRun, HeadingLevel, Table, TableRow, TableCell,
  WidthType, BorderStyle, AlignmentType, TableOfContents, PageNumber, Footer, Header,
  LevelFormat, PageBreak, ShadingType, VerticalAlign, TabStopType, SectionType, ImageRun,
} = require("docx");

const FONT_BODY = { ascii: "Times New Roman", hAnsi: "Times New Roman", eastAsia: "宋体", cs: "Times New Roman" };
const FONT_HEAD = { ascii: "Arial", hAnsi: "Arial", eastAsia: "黑体", cs: "Arial" };
const FONT_CODE = { ascii: "Consolas", hAnsi: "Consolas", eastAsia: "宋体", cs: "Consolas" };
const FONT_MATH = { ascii: "Cambria Math", hAnsi: "Cambria Math", eastAsia: "宋体", cs: "Cambria Math" };

const PAGE_W = 11906, PAGE_H = 16838, MARGIN = 1300; // A4, ~2.3 cm
const CONTENT_W = PAGE_W - 2 * MARGIN; // 9306 DXA
const BODY_SIZE = 23; // 11.5 pt in half-points

// ---------- inline parsing ----------
function formulaRuns(text, base) {
  // handles _{..} ^{..} _c ^c inside formula text
  const runs = [];
  let i = 0, buf = "";
  const flush = () => { if (buf) { runs.push(new TextRun({ text: buf, font: FONT_MATH, ...base })); buf = ""; } };
  while (i < text.length) {
    const ch = text[i];
    if ((ch === "_" || ch === "^") && i + 1 < text.length) {
      let content = "";
      if (text[i + 1] === "{") {
        const end = text.indexOf("}", i + 2);
        if (end === -1) { buf += ch; i++; continue; }
        content = text.slice(i + 2, end);
        i = end + 1;
      } else {
        content = text[i + 1];
        i += 2;
      }
      flush();
      runs.push(new TextRun({ text: content, font: FONT_MATH, ...base, ...(ch === "_" ? { subScript: true } : { superScript: true }) }));
      continue;
    }
    buf += ch; i++;
  }
  flush();
  return runs;
}

function inlineRuns(text, base = {}) {
  // tokens: **bold**, `code`, $math$
  const runs = [];
  // bold: non-greedy so nested *italic* survives; italic: must be delimited by non-word chars so
  // adsorbate notation like *CO–*CO or CH3* + H* is left alone.
  const re = /(\*\*.+?\*\*|(?<![\w*])\*(?=[^\s*])[^*]+?\*(?![\w*])|`[^`]+`|\$[^$]+\$)/g;
  let last = 0, m;
  while ((m = re.exec(text)) !== null) {
    if (m.index > last) runs.push(new TextRun({ text: text.slice(last, m.index), font: FONT_BODY, ...base }));
    const tok = m[0];
    if (tok.startsWith("**")) runs.push(...inlineRuns(tok.slice(2, -2), { ...base, bold: true }));
    else if (tok.startsWith("*")) runs.push(...inlineRuns(tok.slice(1, -1), { ...base, italics: true }));
    else if (tok.startsWith("`")) runs.push(new TextRun({ text: tok.slice(1, -1), font: FONT_CODE, ...base, size: (base.size || BODY_SIZE) - 2 }));
    else runs.push(...formulaRuns(tok.slice(1, -1), base));
    last = m.index + tok.length;
  }
  if (last < text.length) runs.push(new TextRun({ text: text.slice(last), font: FONT_BODY, ...base }));
  return runs;
}

// ---------- block parsing ----------
function parse(md) {
  const lines = md.replace(/\r\n/g, "\n").split("\n");
  const blocks = [];
  const meta = { toc: false };
  let i = 0;
  let para = [];
  const flushPara = () => { if (para.length) { blocks.push({ type: "p", text: para.join("") }); para = []; } };
  while (i < lines.length) {
    const raw = lines[i];
    const line = raw.replace(/\s+$/, "");
    if (/^%%/.test(line)) {
      flushPara();
      const mm = line.match(/^%%(\w+):?\s*(.*)$/);
      if (mm) { if (mm[1] === "toc") meta.toc = true; else meta[mm[1]] = mm[2]; }
      i++; continue;
    }
    if (line.trim() === "") { flushPara(); i++; continue; }
    if (line.startsWith("```")) {
      flushPara();
      const code = [];
      i++;
      while (i < lines.length && !lines[i].startsWith("```")) { code.push(lines[i].replace(/\r$/, "")); i++; }
      i++;
      blocks.push({ type: "code", lines: code });
      continue;
    }
    if (line === "---pagebreak") { flushPara(); blocks.push({ type: "pagebreak" }); i++; continue; }
    const img = line.match(/^!\[(.*)\]\((.+)\)\s*$/);
    if (img) { flushPara(); blocks.push({ type: "img", caption: img[1], src: img[2] }); i++; continue; }
    if (/^---+$/.test(line)) { flushPara(); blocks.push({ type: "hr" }); i++; continue; }
    const h = line.match(/^(#{1,3})\s+(.*)$/);
    if (h) { flushPara(); blocks.push({ type: "h", level: h[1].length, text: h[2] }); i++; continue; }
    if (/^\$\$.*\$\$$/.test(line.trim())) { flushPara(); blocks.push({ type: "formula", text: line.trim().slice(2, -2).trim() }); i++; continue; }
    if (line.startsWith(">")) {
      flushPara();
      const q = [];
      while (i < lines.length && lines[i].startsWith(">")) { q.push(lines[i].replace(/^>\s?/, "").replace(/\s+$/, "")); i++; }
      blocks.push({ type: "note", text: q.join("") });
      continue;
    }
    if (line.trim().startsWith("|")) {
      flushPara();
      const rows = [];
      while (i < lines.length && lines[i].trim().startsWith("|")) {
        const cells = lines[i].trim().replace(/^\|/, "").replace(/\|$/, "").split("|").map(c => c.trim());
        if (!cells.every(c => /^:?-{2,}:?$/.test(c))) rows.push(cells);
        i++;
      }
      blocks.push({ type: "table", rows });
      continue;
    }
    const bullet = raw.match(/^(\s*)[-*]\s+(.*)$/);
    if (bullet) {
      flushPara();
      const items = [];
      while (i < lines.length) {
        const b = lines[i].match(/^(\s*)[-*]\s+(.*)$/);
        if (b) { items.push({ level: Math.min(2, Math.floor(b[1].length / 2)), text: b[2].replace(/\s+$/, "") }); i++; }
        else if (lines[i].match(/^\s{2,}\S/) && items.length) { items[items.length - 1].text += lines[i].trim(); i++; }
        else break;
      }
      blocks.push({ type: "ul", items });
      continue;
    }
    const num = raw.match(/^(\s*)\d+[.)]\s+(.*)$/);
    if (num) {
      flushPara();
      const items = [];
      while (i < lines.length) {
        const b = lines[i].match(/^(\s*)\d+[.)]\s+(.*)$/);
        if (b) { items.push({ level: Math.min(2, Math.floor(b[1].length / 2)), text: b[2].replace(/\s+$/, "") }); i++; }
        else if (lines[i].match(/^\s{2,}\S/) && items.length) { items[items.length - 1].text += lines[i].trim(); i++; }
        else break;
      }
      blocks.push({ type: "ol", items });
      continue;
    }
    para.push(line.trim());
    i++;
  }
  flushPara();
  return { meta, blocks };
}

// ---------- docx building ----------
function cellBorders() {
  const b = { style: BorderStyle.SINGLE, size: 6, color: "000000" };
  return { top: b, bottom: b, left: b, right: b };
}

function buildTable(rows) {
  const ncol = Math.max(...rows.map(r => r.length));
  // width heuristic: proportional to max cell text length, clamped
  // display length: CJK counts double; cap long cells, add a floor so short columns stay readable
  const dispLen = s => { let n = 0; for (const ch of s.replace(/[*`$]/g, "")) n += /[　-鿿＀-￯]/.test(ch) ? 2 : 1; return n; };
  const lens = Array(ncol).fill(0);
  rows.forEach(r => r.forEach((c, j) => { lens[j] = Math.max(lens[j], Math.min(36, dispLen(c))); }));
  const weights = lens.map(l => Math.max(l, 6) + 10);
  const total = weights.reduce((a, b) => a + b, 0);
  const widths = weights.map(w => Math.round(CONTENT_W * w / total));
  const diff = CONTENT_W - widths.reduce((a, b) => a + b, 0);
  widths[widths.length - 1] += diff;
  const trs = rows.map((r, ri) => new TableRow({
    tableHeader: ri === 0,
    cantSplit: true,
    children: Array.from({ length: ncol }, (_, j) => new TableCell({
      width: { size: widths[j], type: WidthType.DXA },
      borders: cellBorders(),
      verticalAlign: VerticalAlign.CENTER,
      margins: { top: 60, bottom: 60, left: 90, right: 90 },
      children: [new Paragraph({
        spacing: { before: 0, after: 0, line: 276 },
        children: inlineRuns(r[j] || "", { size: 20, bold: ri === 0 }),
      })],
    })),
  }));
  return new Table({ width: { size: CONTENT_W, type: WidthType.DXA }, columnWidths: widths, rows: trs });
}

function build(md, outPath) {
  const { meta, blocks } = parse(md);
  const children = [];
  let listInstance = 0;

  // cover
  if (meta.title) {
    children.push(new Paragraph({ spacing: { before: 3600, after: 200 }, alignment: AlignmentType.CENTER,
      children: [new TextRun({ text: meta.title, font: FONT_HEAD, size: 52, bold: true })] }));
    if (meta.subtitle) children.push(new Paragraph({ spacing: { after: 200 }, alignment: AlignmentType.CENTER,
      children: [new TextRun({ text: meta.subtitle, font: FONT_HEAD, size: 30 })] }));
    if (meta.author) children.push(new Paragraph({ spacing: { before: 1200, after: 120 }, alignment: AlignmentType.CENTER,
      children: [new TextRun({ text: meta.author, font: FONT_BODY, size: 26 })] }));
    if (meta.date) children.push(new Paragraph({ spacing: { after: 120 }, alignment: AlignmentType.CENTER,
      children: [new TextRun({ text: meta.date, font: FONT_BODY, size: 26 })] }));
    if (meta.note) children.push(new Paragraph({ spacing: { before: 600 }, alignment: AlignmentType.CENTER,
      children: [new TextRun({ text: meta.note, font: FONT_BODY, size: 22 })] }));
    children.push(new Paragraph({ children: [new PageBreak()] }));
  }
  if (meta.toc) {
    children.push(new Paragraph({ spacing: { after: 200 }, children: [new TextRun({ text: "目录", font: FONT_HEAD, size: 36, bold: true })] }));
    children.push(new TableOfContents("目录", { hyperlink: true, headingStyleRange: "1-2" }));
    children.push(new Paragraph({ children: [new PageBreak()] }));
  }

  let chap = 0, figN = 0;
  for (const b of blocks) {
    switch (b.type) {
      case "img": {
        // PNG only: natural size from the IHDR chunk, scaled to fit the text block
        const buf = fs.readFileSync(b.src);
        const pw = buf.readUInt32BE(16), ph = buf.readUInt32BE(20);
        let W = 560, H = Math.round(ph * W / pw);
        if (H > 640) { H = 640; W = Math.round(pw * H / ph); }
        figN++;
        const label = `图 ${chap}-${figN}`;
        children.push(new Paragraph({ alignment: AlignmentType.CENTER, keepNext: true, spacing: { before: 160, after: 80 },
          children: [new ImageRun({ type: "png", data: buf, transformation: { width: W, height: H },
            altText: { title: label, description: b.caption, name: path.basename(b.src) } })] }));
        children.push(new Paragraph({ alignment: AlignmentType.LEFT, keepLines: true, spacing: { after: 220, line: 300 }, indent: { left: 420, right: 420 },
          children: [new TextRun({ text: label + "　", bold: true, font: FONT_HEAD, size: 21 }), ...inlineRuns(b.caption, { size: 21 })] }));
        break;
      }
      case "h": {
        if (b.level === 1) { chap++; figN = 0; }
        const lvl = [HeadingLevel.HEADING_1, HeadingLevel.HEADING_2, HeadingLevel.HEADING_3][b.level - 1];
        const size = [34, 28, 24][b.level - 1];
        children.push(new Paragraph({ heading: lvl, pageBreakBefore: b.level === 1,
          children: [new TextRun({ text: b.text, font: FONT_HEAD, size, bold: true, color: "000000" })] }));
        break;
      }
      case "p": {
        // justified CJK text stretches badly around long unbreakable paths/identifiers: left-align those paragraphs
        const longTok = /[^\s　-鿿＀-￯]{16,}/.test(b.text.replace(/[`*$]/g, ""));
        children.push(new Paragraph({ spacing: { after: 200, line: 380 }, alignment: longTok ? AlignmentType.LEFT : AlignmentType.JUSTIFIED, children: inlineRuns(b.text) }));
        break;
      }
      case "formula":
        children.push(new Paragraph({ spacing: { before: 80, after: 160 }, alignment: AlignmentType.CENTER, children: formulaRuns(b.text, { size: 24 }) }));
        break;
      case "note":
        children.push(new Paragraph({
          spacing: { before: 120, after: 240, line: 360 }, indent: { left: 360, right: 200 },
          border: { left: { style: BorderStyle.SINGLE, size: 24, color: "000000", space: 8 } },
          children: inlineRuns(b.text, { size: 22 }),
        }));
        break;
      case "code":
        b.lines.forEach(l => children.push(new Paragraph({ spacing: { before: 0, after: 0, line: 260 }, indent: { left: 360 },
          children: [new TextRun({ text: l || " ", font: FONT_CODE, size: 19 })] })));
        children.push(new Paragraph({ spacing: { after: 100 }, children: [] }));
        break;
      case "ul":
        b.items.forEach(it => children.push(new Paragraph({ numbering: { reference: "bullets", level: it.level },
          spacing: { after: 110, line: 360 }, children: inlineRuns(it.text) })));
        break;
      case "ol":
        listInstance++;
        b.items.forEach(it => children.push(new Paragraph({ numbering: { reference: "numbers", level: it.level, instance: listInstance },
          spacing: { after: 110, line: 360 }, children: inlineRuns(it.text) })));
        break;
      case "table":
        children.push(buildTable(b.rows));
        children.push(new Paragraph({ spacing: { after: 120 }, children: [] }));
        break;
      case "pagebreak":
        children.push(new Paragraph({ children: [new PageBreak()] }));
        break;
      case "hr":
        children.push(new Paragraph({ border: { bottom: { style: BorderStyle.SINGLE, size: 6, color: "000000", space: 1 } }, spacing: { after: 160 }, children: [] }));
        break;
    }
  }

  const headingStyle = (id, name, size, before, after, lvl) => ({
    id, name, basedOn: "Normal", next: "Normal", quickFormat: true,
    run: { size, bold: true, font: FONT_HEAD, color: "000000" },
    paragraph: { spacing: { before, after, line: 300 }, keepNext: true, keepLines: true, outlineLevel: lvl },
  });

  const doc = new Document({
    creator: "Junbo Tong",
    title: meta.title || path.basename(outPath, ".docx"),
    features: { updateFields: true },
    styles: {
      default: {
        document: { run: { font: FONT_BODY, size: BODY_SIZE, color: "000000" }, paragraph: { spacing: { line: 340 } } },
      },
      paragraphStyles: [
        headingStyle("Heading1", "Heading 1", 34, 240, 200, 0),
        headingStyle("Heading2", "Heading 2", 28, 280, 140, 1),
        headingStyle("Heading3", "Heading 3", 24, 200, 100, 2),
      ],
    },
    numbering: {
      config: [
        { reference: "bullets", levels: [
          { level: 0, format: LevelFormat.BULLET, text: "•", alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 560, hanging: 320 } } } },
          { level: 1, format: LevelFormat.BULLET, text: "◦", alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 1000, hanging: 320 } } } },
          { level: 2, format: LevelFormat.BULLET, text: "▪", alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 1440, hanging: 320 } } } },
        ] },
        { reference: "numbers", levels: [
          { level: 0, format: LevelFormat.DECIMAL, text: "%1.", alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 560, hanging: 360 } } } },
          { level: 1, format: LevelFormat.LOWER_LETTER, text: "%2)", alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 1000, hanging: 360 } } } },
          { level: 2, format: LevelFormat.LOWER_ROMAN, text: "%3.", alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 1440, hanging: 360 } } } },
        ] },
      ],
    },
    sections: [{
      properties: { page: { size: { width: PAGE_W, height: PAGE_H }, margin: { top: MARGIN, bottom: MARGIN, left: MARGIN, right: MARGIN } } },
      headers: { default: new Header({ children: [new Paragraph({ alignment: AlignmentType.RIGHT,
        border: { bottom: { style: BorderStyle.SINGLE, size: 4, color: "000000", space: 2 } },
        children: [new TextRun({ text: meta.header || meta.title || "", font: FONT_BODY, size: 18 })] })] }) },
      footers: { default: new Footer({ children: [new Paragraph({ alignment: AlignmentType.CENTER,
        children: [new TextRun({ text: "第 ", font: FONT_BODY, size: 18 }), new TextRun({ children: [PageNumber.CURRENT], font: FONT_BODY, size: 18 }),
                   new TextRun({ text: " 页 / 共 ", font: FONT_BODY, size: 18 }), new TextRun({ children: [PageNumber.TOTAL_PAGES], font: FONT_BODY, size: 18 }),
                   new TextRun({ text: " 页", font: FONT_BODY, size: 18 })] })] }) },
      children,
    }],
  });
  return Packer.toBuffer(doc).then(buf => { fs.writeFileSync(outPath, buf); return outPath; });
}

if (require.main === module) {
  const [inp, out] = process.argv.slice(2);
  if (!inp || !out) { console.error("usage: node md2docx.js input.md output.docx"); process.exit(1); }
  build(fs.readFileSync(inp, "utf8"), out).then(p => console.log("wrote", p)).catch(e => { console.error(e); process.exit(1); });
}
module.exports = { build, parse };
