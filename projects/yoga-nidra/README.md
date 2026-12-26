# Yoga Nidra: Compiled Resource

The source base for writing my own yoga nidra book. It covers the history,
the major books, concepts, practice structures, techniques, research,
safety and the debates in the field, drawing on yoga books and on
religious studies, history of modern yoga, neuroscience, sleep medicine,
clinical psychology, nursing, hypnosis research, anthropology, official
bodies, industry and trial registries, in English, German, French and Hindi.

## Where to start

| If you want to… | Open |
|---|---|
| see the whole field on one page | `compendium/00-overview.md` |
| read about one book | `reading/00-index.md` (65 summaries, grouped by school) |
| decide what goes into your own book | `workbench/keep-cut-log.md`, then `workbench/voice-and-positions.md` and `workbench/book-outline.md` |
| check where a statement comes from | the `[@id]` after it, looked up in `compendium/99-bibliography.md` |

## What is in here

| | |
|---|---|
| `compendium/` | The compiled resource: `00-overview.md`, chapters `01`–`08` (history, source books, concepts, practice structures, techniques, research, teaching and safety, debates), `10` (recordings, apps, video, trainings, communities), `11` (German, French and Hindi sources, institutions, markets), `90-glossary.md`, `99-bibliography.md` (generated) |
| `reading/` | Personal reading summaries of 65 yoga nidra books; each says in its first line whether the book was read in full, from a sample, or not at all |
| `workbench/` | Book writing: keep/cut log, positions, outline |
| `00-scope.md` | Scope, facets, fields, lenses, search log |
| `sources.jsonl` | Registry of every source (cited in the text as `[@id]`) |
| `compendium-changes.md` | Log of corrections made to the compendium |
| `library/` | Your own copies of books go in `library/raw/` (git-ignored, never uploaded) |

Marks used in the text: ✅ read and checked · ⚠️ contested or self-reported ·
🔎 not read or not re-checked, verify before relying on it.

## Status

<!-- coverage:start -->
*Generated from `sources.jsonl` by `compiler.py bib`. Don't edit between the markers.*

**1,030 sources:** 359 read, 622 confirmed, 49 unverified; 210 cited in the text. 21 source types. Languages: en 753, fr 100, de 96, es 45, hi 11, sv 7, ca 3, it 3, +9 more.

A source can carry several lenses and fields.

| Lens | Sources |
|---|---|
| practitioner | 422 |
| scholarly | 160 |
| popular | 128 |
| official | 120 |
| data | 117 |
| historical | 95 |
| industry | 76 |
| community | 66 |
| critical | 49 |
| cultural | 48 |

| Field | Sources |
|---|---|
| Yoga tradition and teaching | 422 |
| Publishing and bibliography | 203 |
| Clinical psychology and psychiatry | 79 |
| Medicine and integrative health | 76 |
| Religious studies, Indology, philology | 71 |
| Pedagogy | 70 |
| History of modern yoga | 61 |
| Neuroscience and psychophysiology | 35 |
| Wellness industry and media | 35 |
| Hypnosis and relaxation research | 29 |
| Sleep medicine | 26 |
| Consciousness studies | 16 |
| History of medicine and psychotherapy | 13 |
| Sociology | 11 |
| Gender studies | 8 |
| Law, ethics and institutional accountability | 5 |
| Nursing | 4 |
| Anthropology | 4 |
<!-- coverage:end -->

`compiler.py check`: 0 problems, 0 warnings.

## Gaps and things to check before relying on it

- **Satyananda's *Yoga Nidra* has not been read in full.** It is the core
  book, and its summary rests on a short sample. Your own copy in Google
  Drive could be opened only to about p. 72 (the file is too large for the
  Drive connection to hand over whole), and that part is not yet worked in.
  A copy split into two or three smaller files, or dropped into
  `library/raw/`, would close this gap. Until then, statements about the
  book's later chapters (`04` §4.1, `02` §A) carry a 🔎.
- **Only 5 of the 65 reading summaries rest on a full text.** About 30 rest
  on a publisher's sample; the rest on contents lists, reviews and the
  authors' own talks. `reading/00-index.md` shows which.
- Sources marked *unverified* in the bibliography have not been checked.
  Many papers were read from their abstracts only.
- The Royal Commission's findings report could not be opened (site down), so
  its findings are quoted second-hand. Check its release date (April vs.
  September 2016) and wording before publishing.
- Most German and French books are confirmed from publisher pages or read
  from samples. Scandinavian, Spanish and Italian material is thin.
- No fieldwork on how yoga nidra is actually taught was found. Reddit,
  YouTube comments, app stores and some training pages could not be opened.
- Follower counts, prices and market figures in `10` and `11` are
  September 2026 snapshots.
- Also worth checking before publishing: which recording the Copenhagen PET
  studies used (`10` §10.2); exact verse numbers of the medieval
  *yoganidrā* passages (`01`).

## Working with it

```bash
C=.claude/skills/topic-compiler/scripts/compiler.py

# add your own books (they stay on your machine) and search them
cp ~/Books/*.pdf projects/yoga-nidra/library/raw/
python3 $C ingest projects/yoga-nidra
python3 $C search projects/yoga-nidra sankalpa

# after editing chapters or sources: check, then rebuild bibliography and the numbers above
python3 $C check projects/yoga-nidra
python3 $C bib projects/yoga-nidra
```
