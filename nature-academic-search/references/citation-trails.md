# Citation Trails and Evidence

## Choose seeds and expand

1. Resolve the user's DOI or OpenAlex work ID to the exact title and publication. For a topic search, start with a few relevant seeds from different methods, materials, or eras. A seed can also come from a user-provided bibliography or an available Zotero library.
2. Search **backward** for works the seed references and **forward** for works that cite it. A related-paper or co-citation suggestion is a distinct discovery route. Start with one hop and follow another only when it helps answer a gap.
3. Use available OpenAlex tools or the CLI below. If a graph direction is absent or fails, try another accessible index or the seed's publisher reference list for backward links. Preserve each result's discovery routes when combining keyword and graph results.
4. For broad reviews, record engines, queries, seed identifiers, retrieval dates, directions checked, and any filters or result caps. Treat reported counts as coverage of the selected index and filters.

## Run the seed search

From the skill directory on this Windows installation:

```powershell
& 'D:\Research\CatalystForge\.venv\Scripts\python.exe' -X utf8 scripts/academic_search.py --seed 10.1016/j.apcata.2010.09.004 --direction both --limit 5
& 'D:\Research\CatalystForge\.venv\Scripts\python.exe' -X utf8 scripts/academic_search.py 'ceria' --seed W2040229464 --direction forward --year-from 2024 --limit 5
```

Repeat `--seed` for multiple DOI or OpenAlex work IDs. The script queries one page per seed and direction (up to `--limit` per request). By default, a topic query ranks by relevance, backward browsing by citation count, and forward browsing by recency. An explicit `--sort` changes that ordering. Result-level `seed_links` records the directed paths. Each `coverage` row gives the count reported by OpenAlex, records retrieved and whether the result was capped. `status: partial` indicates at least one request failed and at least one expansion succeeded. An entirely failed expansion exits non-zero and still writes the report. Keyless requests have a limited budget; the optional `OPENALEX_API_KEY` is read from the environment.

## Screen and give evidence

- For chemical engineering and materials, screen against the requested system and conditions. For example, distinguish shear-rate sweeps from isothermal time series, and a computed adsorption energy from a measured kinetic result.
- Label the strongest evidence actually inspected for each claim: bibliographic metadata, abstract, full text, or supporting information. The CLI returns metadata and abstract snippets. Use the existing institutional or open-access retrieval when a paper's main text or supplement is needed.
- A citation edge is an indexed link between two papers. For a question about what was supported, challenged, or cited as background, verify the link and read the citing passage in context (Scite may help locate it if available). Classify it relative to the exact claim and distinguish textual discussion from direct experimental or computational evidence. If context is inaccessible or ambiguous, mark it as such.
- For claims about mechanisms, measurements, numbers, or methods, provide a checkable locator such as `Fig. 3b`, `Table S2`, or section and page where available. Preserve relevant conditions and units. Present the most relevant papers first, followed by materially conflicting findings and coverage gaps as needed.
- A compact evidence row can use: paper/DOI · discovery route and seed · system/method/conditions · finding and locator · evidence level. A quick bibliography can use fewer fields.

## Upstream patterns

- [citationchaser](https://github.com/nealhaddaway/citationchaser) documents multi-seed, forward/backward citation chasing as a supplementary search.
- [PaperSeek](https://github.com/paperseek/paperseek) uses provider-specific queries and maps citation expansion alongside text search.
- [Scite's skill](https://github.com/scitedotai/scite-mcp-skill) distinguishes citation statements that support, contrast, or mention a work.
- [PaperQA](https://github.com/Future-House/paper-qa) grounds answers in document-level evidence and supports page-aware PDF extraction.
- [OpenAlex filter reference](https://github.com/ourresearch/openalex-docs/blob/main/api-entities/works/filter-works.md) defines the two citation directions used by the CLI.
