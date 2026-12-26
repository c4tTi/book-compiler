# Per-source reading notes

Use this when the user wants the sources themselves summarized for study:
"summarize these books for me", "what does each one actually say?". The
compendium compares sources by theme; a reading note stays with one source.

One file per source: `<project>/reading/<source-id>.md`, named after the
source's registry ID, plus `reading/00-index.md`.

## The order: the book first, the paperwork last

The reader opens a note to learn about the book. Lists of what you opened to
write it, where to buy it and which edition is which are useful, but they are
not what the reader came for. In one real project the notes began with up to
1,900 words of such material before the first sentence about the book. Keep
the top to one line and put the rest at the end.

```markdown
# <Title> — <Author> (<year>)

> **Based on:** <grade and one clause>. Details: [Sources and method](#sources-and-method).

## In one paragraph
## Structure
## Core ideas
## The practice / method / argument as this source presents it
## What's distinctive
## Strengths and limitations
## For your own <book / course / decision>
## Short quotes
## About the book          (where to get it legitimately, tradition or school, length and format, editions)
## Confidence              (what is solid, what is inferred, what to check)
## Sources and method      (exactly what was read: pages, URLs, searches, what could not be opened)
```

Adapt the middle headings to the topic. "For your own …" is the section the
user will use most: say what to take, what to leave, and what to check first.
If the note is not really a summary (the source could not be found, or it
turned out to be irrelevant), say so in a short **Status** line above
"Based on".

## Say what the note is based on, in one honest line

Use one of these grades, and the same words in the index:

| Grade | Meaning |
|---|---|
| Full text | The whole source was read (a free legitimate copy, or the user's own file). |
| Sample | The publisher's sample or preview chapters were read. |
| Snippets | Only search-inside fragments were seen. |
| Not read | Built from the contents list, publisher text, reviews and the author's own talks or pages. |

A note built on reviews is still worth having, as long as nobody mistakes it
for a reading of the book. Inside the note, mark what comes from the book
itself and what comes from someone describing it. Give page numbers only for
pages you saw, and say which pagination they follow (a PDF's page count is
not the printed page number).

## Rules

- **Legitimate sources only.** Free full texts from the publisher, author,
  a library or the public domain; publisher samples; the user's own copy in
  `library/raw/`. Never open, cite or link pirated uploads, and say so in the
  note when the only full text online is one.
- **The user's own files stay local.** Read them through `C ingest` and
  `C search`; they are git-ignored and are never committed or uploaded.
- **Own words.** At most two short quotes per source (under 25 words each),
  with the page. No long excerpts, no reproduced scripts or exercises.
- **Register the trail.** Every page, record or recording you consult goes
  into the registry with the facet `reading` (add that facet to the scope).
  The bibliography keeps these apart from the sources cited in the text.
- **Have it checked.** When you can use subagents, give each finished note to
  an independent reviewer for facts, legitimacy and usefulness, and record
  what could not be confirmed under "Confidence".
- **Feed corrections back.** A close reading often shows that the compendium
  got something wrong. Fix the chapter, keep the citation, and note the
  change in a change log.

## The index

`reading/00-index.md` has one table row per note: a short title linked to
the file, the grade, and one line on what the source is. Group the rows the
way the user thinks about the field (by school, period, language). Above the
tables put: how to read a note, the few notes to start with, the free
legitimate full texts found, and the findings that cut across several
sources. End with the caveats, the largest gap first.
