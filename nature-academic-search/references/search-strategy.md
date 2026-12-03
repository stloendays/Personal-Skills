# Search Strategy Guide

## Query Construction

### From topic to query
1. Extract core concepts from the research question
2. Identify synonyms and alternate spellings for each concept
3. For biomedical topics: map concepts to MeSH terms via `pubmed_lookup_mesh`
4. Assemble Boolean query: `(concept1 OR synonym1) AND (concept2 OR synonym2)`
5. Add field qualifiers for precision: `[Title/Abstract]`, `[MeSH Terms]`, `[Journal]`
6. Test and refine — if >500 results, add filters; if <10, broaden terms

### Query templates by domain

| Domain | Template |
|--------|----------|
| Medical | `("disease"[MeSH] OR "disease"[tiab]) AND ("treatment"[MeSH] OR "treatment"[tiab])` |
| Molecular | `("gene"[tiab] OR "protein"[tiab]) AND ("pathway"[tiab] OR "mechanism"[tiab])` |
| Epidemiology | `("condition"[MeSH]) AND (incidence OR prevalence OR "risk factor")` |
| Materials / chemistry | `("polyurethane" OR "urethane") AND ("shear thinning" OR "flow curve")`; try a separate application variant such as `hot-melt adhesive` |
| Methods (PubMed) | `("method"[tiab]) AND ("application"[tiab]) AND (validation OR comparison)` |

## Source Selection

### Decision tree
```
Topic is medical/clinical?
├─ Yes → PubMed primary, Semantic Scholar or other complementary source
└─ No → Topic is CS/physics/math?
    ├─ Yes → arXiv primary, Semantic Scholar secondary
    └─ No → OpenAlex topical discovery + CrossRef or a publisher; expand from a verified DOI when useful
```

### Journal scope awareness
- Nature Portfolio journals: use `nature.com` domain filter
- Chinese journals: CNKI/万方 not indexed in PubMed/CrossRef — flag for manual check
- Preprints only: arXiv, bioRxiv, medRxiv — no peer review status available

## Deduplication Logic

See [Dedup Engine](dedup-engine.md) for the unified deduplication strategy shared by Workflows 1, 2, and 5a.

## Result Ranking

### Default: relevance
Use the search engine's default relevance ranking.

### Date-weighted
When user requests "recent" or "latest": sort by publication date descending.

### Citation-weighted
When user cares about impact: sort by citation count descending (available via CrossRef or Semantic Scholar).

### Evidence-first screening
For a scientific question, prefer studies that match the system, measurement, conditions, and comparator. Citation counts and recency can break ties or answer explicit user requests. For systematic reviews, apply the stated inclusion and exclusion criteria and retain the query, source, and screening log.
