# Topic-compiler test results

Each run gives the skill a realistic request and scores the output with
`grade.py`: 15 automatic checks covering structure, verification and
diversity (lenses, fields, languages, source types).

| Iteration | Skill version | Test | Score | Sources | Read / confirmed / unverified | Lenses | Fields | Languages |
|---|---|---|---|---|---|---|---|---|
| 1 | none (baseline) | sourdough book | 1/15 | ~72 URLs in one file | – | – | – | – |
| 1 | v1 | sourdough book | 10/15 | 90 | 20 / – / 70 | not tracked | not tracked | 1 |
| 1 | v1 | intermittent fasting decision | 10/15 | 90 | 22 / – / 68 | not tracked | not tracked | 1 |
| 2 | v2 | sourdough book | 15/15 | 156 | 47 / 108 / 1 | 10/10 | 11 | 4 |
| 2 | v2 | home battery decision (CH) | 15/15 | 105 | 33 / 69 / 3 | 10/10 | 12 | 4 |
| 2 | v2 | mokuhanga workshop | 15/15 | 189 | 59 / 129 / 1 | 10/10 | 9 | 6 |
| 2 | v2 | yoga nidra upgrade (real project) | – | 75 → 158 | 81 / 68 / 9 | 0 → 10 | 0 → 16 | 1 → 5 |
| 3 | v3 | Silk Road novel (c. 750) | 14/15* | 145 | 30 / 112 / 3 | 10/10 | 11 | 6 (en, zh, fr, ru, ja, fa) |
| 3 | v3 | urban beekeeping, Zurich | 15/15 | 102 | 62 / 39 / 1 | 10/10 | 16 | 3 |

\* scored 15/15 once the "read" check was aligned with v3's rule (≥20%, and
every load-bearing source read). Humanities monographs are mostly confirmed
from catalogues, not read.

## What changed between versions

- **v1 → v2:**
  - lens, field and language tags with diversity warnings
  - catalogue discovery and automatic verification
  - a "confirmed" status between read and unverified
  - gathering in rounds, including a fields and lenses sweep
  - batch add, update, rename and log commands
- **v2 → v3:** fixes for friction reported in iteration 2:
  - OpenAlex catalogue, `--sort cited`, candidate picking with shared tags
  - fallbacks for blocked sites (abstracts via Crossref/OpenAlex, a `pdf`
    command, retry on rate limits)
  - Unicode-aware duplicate detection, language code normalisation, author
    formatting
  - diversity exceptions explained in the scope
  - field coverage checked against the scope
  - a filter for pirated uploads
- **v3 → v4:** fixes for friction reported in iteration 3:
  - a rule that rules, numbers and legal points must be read in the primary
    text, because in testing fetch summaries and snippets had inverted or
    invented details
  - pirate-host links flagged by `check`
  - abstracts rejected when they look like boilerplate
  - `pdf` handles HTML responses and takes a regular expression for `--grep`
  - Crossref "cited" sort kept relevant
  - Cyrillic/Greek transliteration for IDs; language names normalised
  - project-local `.work/` scratch directory
  - a story-bible workbench for fiction
- **v4 → v5:** fixes for what a full review of the largest real project
  (yoga nidra, 1,030 sources, 65 reading notes) turned up:
  - free-text tags had multiplied (281 field labels for 16 fields): `add` and
    `update` now note tags that are not in the scope, `retag` lists and merges
    them in bulk, and tags are no longer split on commas inside brackets
  - hand-typed source counts had gone stale: `bib` now fills a generated
    coverage block in the README and overview, and `check` warns when it is
    out of date
  - `bib` lists cited sources first and the rest as "further sources"
  - `check` finds broken links between project files and duplicate titles in
    any script; scratch files in `.work/` no longer count as citations
  - `stats` is short by default; `sources` can filter by field, by a missing
    key and by "not cited"
  - `--facets -x` (remove a tag) was rejected by the argument parser; fixed
  - reading notes documented as an optional layer (`references/reading-notes.md`):
    the book first, the provenance last, one honest "based on" line
  - 41 offline tests in `tests/test_compiler.py`

  v5 has **not** been re-run against the six test prompts. It was checked by
  the offline tests and by `check` passing with 0 problems on the five example
  projects and the yoga nidra project.

The finished test projects are in `examples/`.
