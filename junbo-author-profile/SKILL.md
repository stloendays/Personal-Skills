---
name: junbo-author-profile
description: Junbo Tong's author identity (publication name, affiliation, ORCID iD) for filling author blocks, affiliation lines and ORCID fields in manuscripts, SI, cover letters, journal submission systems (Nature Communications, Editorial Manager, ScholarOne), CITATION.cff, Zenodo/figshare metadata, LaTeX \author, BibTeX, docx properties, patent disclosures and application forms. Use whenever a document or form needs the author list or creator metadata — 作者, 作者信息, 署名, 单位, 所属机构, affiliation, ORCID, author block, creators.
---

# Author profile: Junbo Tong

Source: the user, 2026-10-16 ("作者是junbotong，单位是nus，ORCID是0009-0006-5158-3471"). The printed spelling
"Junbo Tong" is the one in the CV vault (`D:\Database\Tony`). The ORCID check digit was verified (ISO 7064 11,2).

| Field | Value |
|---|---|
| Name as printed | Junbo Tong |
| Family / given name | Tong / Junbo |
| Account ID (NUS, Vanda) | `junbotong`. This is a login, never the printed author name. |
| Affiliation | National University of Singapore, Singapore |
| ORCID iD | 0009-0006-5158-3471 |
| ORCID URL | https://orcid.org/0009-0006-5158-3471 |

## Rules

- Copy these values verbatim.
- Do not invent:
  - a department, street address or postcode;
  - funding, grant numbers or acknowledgements;
  - co-authors or their order;
  - CRediT roles or competing interests.

  If a field needs one of these, ask the user.
- **Department.** The CV vault records "Department of Chemistry". The user's 2026-10-16 instruction gives the
  affiliation as NUS alone, so print NUS alone unless the user asks for the department.
- **Email.** The CV vault records `junbotong@u.nus.edu`. Use it only where a correspondence field requires it, and
  only in private deliverables or submission forms. Never commit it to a public repository. `stloendays/QoI` and
  `stloendays/Monitor` are public.

## Formats

Nature-family manuscript, markdown source (title, then authors, then affiliations):

```markdown
Junbo Tong<sup>1</sup>

<sup>1</sup>National University of Singapore, Singapore.

ORCID: Junbo Tong, https://orcid.org/0009-0006-5158-3471
```

LaTeX (revtex/achemso style; adapt to the class):

```latex
\author{Junbo Tong}
\affiliation{National University of Singapore, Singapore}
% ORCID 0009-0006-5158-3471
```

`CITATION.cff`:

```yaml
authors:
  - family-names: Tong
    given-names: Junbo
    affiliation: National University of Singapore
    orcid: "https://orcid.org/0009-0006-5158-3471"
```

Zenodo `.zenodo.json` creator:

```json
{"name": "Tong, Junbo", "affiliation": "National University of Singapore", "orcid": "0009-0006-5158-3471"}
```

BibTeX: `author = {Tong, Junbo}`.

## Updating

When the user gives new identity facts (a department, a new affiliation, co-authors for a paper), update this file.
Then copy it to `D:\Research\Personal-Skills\junbo-author-profile\` (private repo `stloendays/Personal-Skills`) and
push.
