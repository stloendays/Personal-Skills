# Workflow 5: Reference Management

**Purpose:** Manage and enrich reference collections.

**Uses:** [Dedup Engine](../dedup-engine.md) — for 5a (related papers overlap).

## 5a. Find Related Papers

1. Resolve the seed by DOI, OpenAlex work ID, or PMID. If supplied a title, verify the exact paper first.
2. For an explicit citation trail or a chemistry/materials paper, use [Citation Trails and Evidence](../citation-trails.md). PubMed related articles remain useful for biomedical seeds with PMIDs. Label similarity results separately from direct citation links.
3. Filter by scientific relevance and any requested date or journal. [Deduplicate](../dedup-engine.md) against the seed and preserve discovery routes.
4. Present why each paper was selected, how it relates to the seed, and the evidence level inspected.

## 5b. BibTeX Generation

1. DOI → `search_crossref` → format as BibTeX.
2. PMID → `pubmed_fetch_articles` → format as BibTeX.
3. Batch: process multiple IDs via `scripts/format-converter.py`.
4. Clean: deduplicate by citation key, sort, validate required fields.
   See [BibTeX Format](../ris-bibtex-format.md#bibtex-format) for field requirements.

## 5c. ID Conversion

1. Accept DOI, PMID, or PMCID (up to 50).
2. Use `pubmed_convert_ids` for conversion.
3. Fetch metadata for newly resolved IDs via `pubmed_fetch_articles`.

## 5d. Citation Formatting

1. Accept PMIDs.
2. Use `pubmed_format_citations` for APA / MLA / BibTeX / RIS output.

## 5e. Full-Text Access

1. `pubmed_fetch_fulltext` for articles with PMC copies (structured JATS).
2. Try publisher or repository open copies, then the existing `nus-fetch` / NUS Library tools if institutional full text is needed and available.
3. Report: structured text / PDF-as-text / metadata-only.
