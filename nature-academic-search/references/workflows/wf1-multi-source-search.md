# Workflow 1: Multi-Source Literature Search

**Purpose:** Find and screen papers by keyword search and, when useful, by following citation links from relevant papers.

**Uses:** [Dedup Engine](../dedup-engine.md) — deduplication and merge preference logic.

## Procedure

1. **Translate the question into screening criteria.** Identify the system, property or mechanism, and relevant methods or conditions. Use the user's limits and build provider-specific queries from a core keyword query plus useful synonyms or method variants. See [Search Strategy](../search-strategy.md).
2. **Search independent routes in parallel.** Follow [source routing](../../static/core/routing-and-ops.md). For chemistry and materials start with broad discovery such as OpenAlex plus a complementary source such as CrossRef or a publisher search. Use PubMed for biomedical questions. Invoke the available `search_papers` or source-specific tools, or use the OpenAlex CLI when MCP is unavailable.
3. **Expand from relevant seeds when useful.** Do this when supplied a known paper, when terminology varies, or when covering a topic comprehensively. Follow [Citation Trails and Evidence](../citation-trails.md). Ordinary known-item lookup and simple recent-paper requests can stop at step 2.
4. **Merge and screen.** Keep retrieval source and citation direction when merging [duplicate records](../dedup-engine.md). Rank by whether the material, measurement, and conditions answer the question. Apply requested date or impact ranking among relevant candidates.
5. **Present evidence at the level read.** For a quick map, report why each candidate is relevant and the evidence level. For a specific mechanism, comparison, or number, use the full text or supporting information and record a figure, table, section, or page locator where possible. Follow the [evidence rules](../citation-trails.md#screen-and-give-evidence) for claim-level requests.

## Output Format

```
**Title**: [Paper Title]
**Authors**: [Author list]
**Journal**: [Journal name]
**Year**: [Year]  |  **DOI**: [DOI]  |  **PMID**: [PMID]
**Citations**: [count if available]
**Evidence**: [Metadata, abstract, full text, or supporting information]
**Relevance**: [What it addresses and locator if read]
**Discovery route**: [Keyword source and seed/direction when applicable]
```

## Error Modes

- **Tool unavailable:** continue with the next available source and identify any material gap in coverage.
- **No results:** broaden synonyms or use a known DOI to find related terminology. Use MeSH only for an applicable biomedical query.
