"""Offline tests for the topic-compiler helper script.

Run from the repository root:

    python3 -m unittest discover -s tests

Nothing here touches the network: every test builds a throwaway project in a temp directory.
"""
import contextlib
import importlib.util
import io
import json
import os
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / ".claude" / "skills" / "topic-compiler" / "scripts" / "compiler.py"
spec = importlib.util.spec_from_file_location("compiler", SCRIPT)
compiler = importlib.util.module_from_spec(spec)
spec.loader.exec_module(compiler)


def run(*argv):
    """Run one command; returns (exit code, stdout, stderr)."""
    out, err = io.StringIO(), io.StringIO()
    code = 0
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            compiler.main([str(a) for a in argv])
        except SystemExit as exc:
            if isinstance(exc.code, str):  # sys.exit("message")
                err.write(exc.code)
                code = 1
            else:
                code = exc.code or 0
    return code, out.getvalue(), err.getvalue()


SCOPE = """# Scope: Bread

## Facets

| Facet | Key questions | Chapter | Status |
|---|---|---|---|
| history | Where does it come from? | 01 | done |
| method | How is it made? | 02 | done |

## Fields

- **Microbiology** [scholarly]: yeasts and bacteria
- **Food history**: how bread changed
- **Economics**: prices, bakeries

## Search log

| Query / place searched | New sources | Notes |
|---|---|---|
"""


class ProjectCase(unittest.TestCase):
    """A fresh project with a small scope and three sources."""

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.project = Path(self._tmp.name) / "bread"
        code, _, _ = run("init", self.project, "--title", "Bread", "--purpose", "write a book")
        self.assertEqual(code, 0)
        (self.project / "00-scope.md").write_text(SCOPE, encoding="utf-8")
        self.add("--title", "The Bread Book", "--type", "book", "--author", "Miller, A.", "--year", "1999",
                 "--reliability", "4", "--status", "seen", "--facets", "history", "--lens", "practitioner",
                 "--field", "food history", "--lang", "en")
        self.add("--title", "Yeast at work", "--type", "paper", "--author", "Okafor, B.", "--year", "2015",
                 "--url", "https://example.org/yeast", "--reliability", "5", "--status", "confirmed",
                 "--facets", "method", "--lens", "scholarly", "--field", "microbiology", "--lang", "en")
        self.add("--title", "Brot backen", "--type", "website", "--url", "https://example.org/brot",
                 "--reliability", "2", "--facets", "method", "--lens", "community", "--field", "economics",
                 "--lang", "German")

    def add(self, *options):
        code, out, err = run("add", self.project, *options)
        self.assertEqual(code, 0, err)
        return out

    def sources(self):
        return {s["id"]: s for s in compiler.load_sources(self.project)}

    def write(self, relative, text):
        path = self.project / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        return path


class TagHelpers(unittest.TestCase):
    def test_split_keeps_brackets_together(self):
        self.assertEqual(compiler.split_tags("yoga, sleep science (EEG, PET); history"),
                         ["yoga", "sleep science (EEG, PET)", "history"])

    def test_as_list_accepts_lists_and_strings_and_drops_duplicates(self):
        self.assertEqual(compiler.as_list("a, b,a ,, c"), ["a", "b", "c"])
        self.assertEqual(compiler.as_list(["a; b", "b", " c "]), ["a", "b", "c"])
        self.assertIsNone(compiler.as_list(None))
        self.assertEqual(compiler.as_list(""), [])

    def test_language_codes(self):
        self.assertEqual(compiler.lang2("German"), "de")
        self.assertEqual(compiler.lang2("ger"), "de")
        self.assertEqual(compiler.lang2("en-US"), "en")
        self.assertEqual(compiler.lang2("pt_BR"), "pt")
        self.assertEqual(compiler.lang2("lav"), "lv")  # Latvian, not Latin
        self.assertEqual(compiler.lang2("xyz"), "xyz")  # unknown codes are kept, not guessed
        self.assertEqual(compiler.lang2(""), "")

    def test_title_key_ignores_case_punctuation_and_accents_but_keeps_scripts(self):
        self.assertEqual(compiler.title_key("Yoga-Nidrâ: Rêve"), compiler.title_key("yoga nidra reve"))
        self.assertNotEqual(compiler.title_key("木版画"), compiler.title_key("浮世絵"))
        self.assertTrue(compiler.title_key("योग निद्रा"))

    def test_ids_from_author_and_year(self):
        self.assertEqual(compiler.make_id("Miller, R.", "2005", "Yoga Nidra", set()), "miller2005")
        self.assertEqual(compiler.make_id("Miller, R.", "2005", "Yoga Nidra", {"miller2005"}), "miller2005a")
        self.assertEqual(compiler.make_id(None, None, "The Sleep of the Yogis", set()), "sleepyogis")

    def test_heading_anchors(self):
        anchors = compiler.heading_anchors("# Title\n\n## 3.2 Core ideas (new)\n\n## Core\n\n## Core\n")
        self.assertEqual(anchors, {"title", "32-core-ideas-new", "core", "core-1"})

    def test_decade(self):
        self.assertEqual(compiler.decade("1976"), "1970s")
        self.assertEqual(compiler.decade("c. 850"), "pre-1900")
        self.assertIsNone(compiler.decade(None))


class Registry(ProjectCase):
    def test_init_creates_the_layout(self):
        for name in ("00-scope.md", "README.md", "sources.jsonl", "compendium", "workbench", "library/raw",
                     ".gitignore"):
            self.assertTrue((self.project / name).exists(), name)
        readme = (self.project / "README.md").read_text()
        self.assertIn(compiler.COVERAGE_START, readme)
        self.assertIn("write a book", readme)

    def test_init_again_keeps_existing_files(self):
        self.write("README.md", "mine\n")
        run("init", self.project, "--title", "Bread")
        self.assertEqual((self.project / "README.md").read_text(), "mine\n")
        self.assertEqual((self.project / "00-scope.md").read_text(), SCOPE)

    def test_add_normalises_and_assigns_ids(self):
        sources = self.sources()
        self.assertEqual(set(sources), {"miller1999", "okafor2015", "brotbacken"})
        self.assertEqual(sources["brotbacken"]["lang"], "de")
        self.assertEqual(sources["brotbacken"]["status"], "unverified")
        self.assertEqual(sources["miller1999"]["facets"], ["history"])

    def test_duplicates_are_refused(self):
        code, _, err = run("add", self.project, "--title", "Other", "--type", "website", "--url",
                           "https://example.org/brot")
        self.assertEqual(code, 1)
        self.assertIn("already registered", err)
        code, _, err = run("add", self.project, "--title", "the bread-book!", "--type", "book", "--author", "Miller, A.")
        self.assertEqual(code, 1)
        self.assertIn("possible duplicate", err)
        # same title as another type is a different thing (a review of the book, say)
        code, _, _ = run("add", self.project, "--title", "The Bread Book", "--type", "review", "--author",
                         "Miller, A.", "--url", "https://example.org/review")
        self.assertEqual(code, 0)

    def test_batch_add_catches_duplicates_inside_the_batch(self):
        batch = self.write(".work/batch.jsonl", "\n".join(json.dumps(r) for r in [
            {"cand": "c1", "title": "Crumb", "type": "book", "author": "Lee, C.", "facets": "method, history"},
            {"cand": "c2", "title": "Crumb", "type": "book", "author": "Lee, C."},
            {"cand": "c3", "title": "Crust", "type": "video", "url": "https://example.org/crust", "lens": ["popular"]},
            {"cand": "c4", "title": "Skipped", "type": "book"},
        ]))
        code, out, _ = run("add", self.project, "--from-jsonl", batch, "--pick", "c1,c2,c3", "--lang", "fr")
        self.assertEqual(code, 0)
        self.assertIn("2 added, 1 skipped", out)
        sources = self.sources()
        self.assertEqual(sources["lee"]["facets"], ["method", "history"])
        self.assertEqual(sources["lee"]["lang"], "fr")  # option given with --from-jsonl acts as a default
        self.assertNotIn("Skipped", [s["title"] for s in sources.values()])

    def test_add_notes_tags_the_scope_does_not_have(self):
        out = self.add("--title", "Ovens", "--type", "article", "--url", "https://example.org/ovens",
                       "--facets", "equipment", "--field", "metallurgy")
        self.assertIn("facet tag(s) not in the Facets table", out)
        self.assertIn("'equipment'", out)
        self.assertIn("'metallurgy'", out)
        out = self.add("--title", "Flour", "--type", "article", "--url", "https://example.org/flour",
                       "--facets", "method", "--field", "microbiology")
        self.assertNotIn("note:", out)

    def test_update_appends_removes_and_replaces(self):
        run("update", self.project, "miller1999", "--facets", "+method", "--lens", "+historical")
        self.assertEqual(self.sources()["miller1999"]["facets"], ["history", "method"])
        self.assertEqual(self.sources()["miller1999"]["lens"], ["practitioner", "historical"])
        run("update", self.project, "miller1999", "--facets", "-history", "--year", "2001")
        self.assertEqual(self.sources()["miller1999"]["facets"], ["method"])
        self.assertEqual(self.sources()["miller1999"]["year"], "2001")
        code, _, err = run("update", self.project, "miller1999", "--lens", "nonsense")
        self.assertEqual(code, 1)
        self.assertIn("unknown lens", err)

    def test_delete_refuses_cited_sources(self):
        self.write("compendium/01-history.md", "# History\n\nBread is old [@miller1999].\n")
        code, _, err = run("delete", self.project, "miller1999,brotbacken")
        self.assertEqual(code, 1)
        self.assertIn("Still cited", err)
        self.assertEqual(len(self.sources()), 3)
        run("delete", self.project, "brotbacken")
        self.assertNotIn("brotbacken", self.sources())
        run("delete", self.project, "miller1999", "--force")
        self.assertNotIn("miller1999", self.sources())

    def test_rename_rewrites_citations_in_project_files_only(self):
        chapter = self.write("compendium/01-history.md", "Old [@miller1999; @okafor2015] and [@miller1999b].\n")
        own = self.write("library/raw/notes.md", "my notes mention @miller1999\n")
        code, _, _ = run("rename", self.project, "miller1999", "miller-bread")
        self.assertEqual(code, 0)
        self.assertEqual(chapter.read_text(), "Old [@miller-bread; @okafor2015] and [@miller1999b].\n")
        self.assertEqual(own.read_text(), "my notes mention @miller1999\n")
        self.assertIn("miller-bread", self.sources())

    def test_sources_filters(self):
        self.write("compendium/01-history.md", "Bread is old [@miller1999].\n")
        _, out, _ = run("sources", self.project, "--field", "microbiology")
        self.assertIn("okafor2015", out)
        self.assertNotIn("miller1999", out)
        _, out, _ = run("sources", self.project, "--missing", "url")
        self.assertEqual([line.split("]")[0] for line in out.splitlines()], ["[miller1999"])
        _, out, _ = run("sources", self.project, "--uncited")
        self.assertNotIn("miller1999", out)
        self.assertIn("brotbacken", out)

    def test_log_appends_to_the_search_log(self):
        run("log", self.project, "bread history | catalogue", "--found", "3", "--notes", "good")
        text = (self.project / "00-scope.md").read_text()
        self.assertIn("| bread history / catalogue | 3 | good |", text)


class Retag(ProjectCase):
    def setUp(self):
        super().setUp()
        self.add("--title", "Mills", "--type", "article", "--url", "https://example.org/mills",
                 "--facets", "History", "--field", "economic history (mills, guilds)", "--lens", "historical")

    def test_listing_marks_tags_outside_the_scope(self):
        code, out, _ = run("retag", self.project, "field")
        self.assertEqual(code, 0)
        self.assertIn("4 distinct tag(s)", out)
        self.assertNotIn("not in 00-scope.md", [l for l in out.splitlines() if "microbiology" in l][0])
        before = (self.project / "sources.jsonl").read_text()
        run("retag", self.project, "facets")
        self.assertEqual((self.project / "sources.jsonl").read_text(), before)  # listing changes nothing

    def test_merge_drop_and_replace_by_several(self):
        code, out, _ = run("retag", self.project, "field", "--map", "economic history (mills, guilds)=economics,food history",
                           "--map", "microbiology=", "--map", "nothing=else")
        self.assertEqual(code, 0)
        self.assertIn("'nothing': not in use", out)
        sources = self.sources()
        self.assertEqual(sources["mills"]["field"], ["economics", "food history"])
        self.assertNotIn("field", sources["okafor2015"])
        self.assertEqual(sources["miller1999"]["field"], ["food history"])

    def test_merging_into_an_existing_tag_leaves_no_duplicate(self):
        run("update", self.project, "mills", "--facets", "+history")
        run("retag", self.project, "facets", "--map", "History=history")
        self.assertEqual(self.sources()["mills"]["facets"], ["history"])

    def test_dry_run_saves_nothing(self):
        before = (self.project / "sources.jsonl").read_text()
        code, out, _ = run("retag", self.project, "facets", "--map", "History=history", "--dry-run")
        self.assertEqual(code, 0)
        self.assertIn("1 source(s) changed (dry run", out)
        self.assertEqual((self.project / "sources.jsonl").read_text(), before)

    def test_from_tsv_and_split(self):
        rows = [json.loads(line) for line in (self.project / "sources.jsonl").read_text().splitlines()]
        rows[0]["field"] = ["food history; economics"]  # how a careless batch file can leave it
        (self.project / "sources.jsonl").write_text("\n".join(json.dumps(r) for r in rows) + "\n")
        tsv = self.write(".work/map.tsv", "# old\tnew\neconomics\teconomy\n")
        code, out, _ = run("retag", self.project, "field", "--from-tsv", tsv)
        self.assertEqual(code, 0, out)
        self.assertEqual(self.sources()["miller1999"]["field"], ["food history", "economy"])
        self.assertEqual(self.sources()["brotbacken"]["field"], ["economy"])

    def test_lens_must_stay_valid(self):
        code, _, err = run("retag", self.project, "lens", "--map", "historical=ancient")
        self.assertEqual(code, 1)
        self.assertIn("unknown lens", err)
        self.assertEqual(self.sources()["mills"]["lens"], ["historical"])


class CheckAndBibliography(ProjectCase):
    def test_clean_project_passes(self):
        self.write("compendium/01-history.md", "# History\n\nBread is old [@miller1999].\n")
        code, out, _ = run("check", self.project)
        self.assertEqual(code, 0, out)
        self.assertIn("3 sources, 0 problem(s)", out)

    def test_dangling_citation_is_a_problem(self):
        self.write("compendium/01-history.md", "Bread is old [@nobody2000].\n")
        code, out, _ = run("check", self.project)
        self.assertEqual(code, 1)
        self.assertIn("cited but not registered: @nobody2000", out)

    def test_citations_in_code_and_scratch_files_are_ignored(self):
        self.write("compendium/01-history.md", "Cite as `[@id]`.\n\n```\n[@example]\n```\n")
        self.write(".work/draft.md", "scratch [@nobody2000]\n")
        self.write("library/raw/own.md", "mine [@nobody2001]\n")
        code, out, _ = run("check", self.project)
        self.assertEqual(code, 0, out)

    def test_broken_links_are_warned_about(self):
        self.write("compendium/01-history.md", "# History\n\n## Early bread\n\ntext\n")
        self.write("compendium/00-overview.md",
                   "[ok](01-history.md) [ok](01-history.md#early-bread) [web](https://example.org/x) "
                   "[top](#overview) [gone](02-missing.md) [bad anchor](01-history.md#late-bread) "
                   "[own file](../library/raw/book.pdf) `[code](nowhere.md)`\n\n# Overview\n")
        code, out, _ = run("check", self.project)
        self.assertEqual(code, 0)
        self.assertIn("2 broken link(s)", out)
        self.assertIn("02-missing.md", out)
        self.assertIn("01-history.md#late-bread", out)
        self.assertNotIn("book.pdf", out)
        self.assertNotIn("nowhere.md", out)
        code, _, _ = run("check", self.project, "--strict")
        self.assertEqual(code, 1)

    def test_same_title_in_another_script_is_caught(self):
        with (self.project / "sources.jsonl").open("a", encoding="utf-8") as registry:
            for n in (1, 2):
                registry.write(json.dumps({"id": f"jp{n}", "type": "book", "title": "木版画", "reliability": 3},
                                          ensure_ascii=False) + "\n")
            for n, title in enumerate(("浮世絵", "錦絵"), start=3):  # different titles must not collide
                registry.write(json.dumps({"id": f"jp{n}", "type": "book", "title": title, "reliability": 3},
                                          ensure_ascii=False) + "\n")
        code, out, _ = run("check", self.project)
        self.assertEqual(code, 1)
        problems = [line for line in out.splitlines() if line.startswith("PROBLEM")]
        self.assertEqual(problems, ["PROBLEM duplicate title (same author and type): jp1, jp2"])

    def test_pirate_links_are_a_problem(self):
        run("update", self.project, "brotbacken", "--url", "https://libgen.example/book")
        code, out, _ = run("check", self.project)
        self.assertEqual(code, 1)
        self.assertIn("pirate host", out)

    def test_bibliography_lists_cited_sources_first(self):
        self.write("compendium/01-history.md", "Bread is old [@miller1999] and alive [@okafor2015; @miller1999].\n")
        code, out, _ = run("bib", self.project)
        self.assertEqual(code, 0)
        self.assertIn("2 cited, 1 further", out)
        text = (self.project / "compendium" / "99-bibliography.md").read_text()
        cited_part, further_part = text.split("## Part 2: Further sources (1)")
        self.assertIn("## Part 1: Cited in the text (2)", cited_part)
        self.assertIn("**[@miller1999]** Miller, A. *The Bread Book*. 1999. (r4, read, practitioner, cited ×2)", cited_part)
        self.assertIn("**[@okafor2015]**", cited_part)
        self.assertIn("**[@brotbacken]**", further_part)
        self.assertIn("*unverified*", further_part)
        self.assertNotIn("@brotbacken", cited_part)

    def test_bibliography_is_one_list_when_everything_is_cited(self):
        self.write("compendium/01-history.md", "[@miller1999] [@okafor2015] [@brotbacken]\n")
        run("bib", self.project)
        text = (self.project / "compendium" / "99-bibliography.md").read_text()
        self.assertNotIn("Part 1", text)
        self.assertIn("## Books", text)
        # the bibliography's own [@id] entries never count as citations
        run("bib", self.project)
        self.assertEqual(text, (self.project / "compendium" / "99-bibliography.md").read_text())

    def test_coverage_block_is_generated_and_kept_fresh(self):
        self.write("compendium/01-history.md", "Bread is old [@miller1999].\n")
        readme = self.project / "README.md"
        code, out, _ = run("check", self.project)
        self.assertIn("coverage block out of date in README.md", out)
        run("bib", self.project)
        text = readme.read_text()
        self.assertIn("**3 sources:** 1 read, 1 confirmed, 1 unverified; 1 cited in the text.", text)
        self.assertIn("Languages: en 2, de 1.", text)
        self.assertIn("| scholarly | 1 |", text)
        self.assertIn("| Microbiology | 1 |", text)
        self.assertEqual(text.count(compiler.COVERAGE_START), 1)
        code, out, _ = run("check", self.project)
        self.assertNotIn("coverage block", out)
        run("bib", self.project)
        self.assertEqual(readme.read_text(), text)  # running again changes nothing
        self.add("--title", "Salt", "--type", "dataset", "--url", "https://example.org/salt")
        code, out, _ = run("check", self.project)
        self.assertIn("coverage block out of date", out)

    def test_markers_mentioned_in_running_text_are_left_alone(self):
        note = "Put `<!-- coverage:start -->` and `<!-- coverage:end -->` in a file.\n"
        path = self.write("workbench/notes.md", note)
        run("bib", self.project)
        self.assertEqual(path.read_text(), note)

    def test_stats_is_short_unless_asked(self):
        rows = [{"id": f"s{n}", "type": "website", "title": f"Site {n}", "url": f"https://example.org/{n}",
                 "reliability": 2, "facets": [f"odd-facet-{n}"], "lens": ["popular"]} for n in range(30)]
        with (self.project / "sources.jsonl").open("a", encoding="utf-8") as registry:
            registry.writelines(json.dumps(r) + "\n" for r in rows)
        code, short, _ = run("stats", self.project)
        self.assertEqual(code, 0)
        self.assertIn("... +", short)
        self.assertIn("by field (lines under ## Fields", short)
        _, full, _ = run("stats", self.project, "--all")
        self.assertNotIn("... +", full)
        self.assertGreater(len(full.splitlines()), len(short.splitlines()))
        self.assertIn("odd-facet-29", full)

    def test_field_variants_roll_up_to_the_scope_line(self):
        run("update", self.project, "miller1999", "--field", "food-history, history of food")
        rows, unmatched = compiler.field_rollup(self.project, compiler.load_sources(self.project))
        self.assertEqual(dict(rows), {"Microbiology": 1, "Food history": 1, "Economics": 1})
        self.assertFalse(unmatched)
        run("update", self.project, "brotbacken", "--field", "astrology")
        _, unmatched = compiler.field_rollup(self.project, compiler.load_sources(self.project))
        self.assertEqual(dict(unmatched), {"astrology": 1})


class IngestAndSearch(ProjectCase):
    def test_ingest_then_search(self):
        self.write("library/raw/notes.txt", "First part about sourdough.\n\n\n\nSecond part: rye and Roggen.\n")
        self.write("library/raw/page.html", "<html><script>x()</script><p>Crust &amp; crumb</p></html>")
        code, out, _ = run("ingest", self.project)
        self.assertEqual(code, 0)
        self.assertIn("notes.txt: 2 sections", out)
        code, out, _ = run("search", self.project, "crumb")
        self.assertIn("1 match(es)", out)
        self.assertIn("**crumb**", out)
        self.assertNotIn("x()", out)
        code, out, _ = run("search", self.project, r"r(ye|oggen)", "--regex")
        self.assertIn("2 match(es)", out)
        code, out, _ = run("search", self.project, "r(ye|oggen)")
        self.assertIn("0 match(es)", out)

    def test_unchanged_files_are_not_extracted_again(self):
        raw = self.write("library/raw/notes.txt", "Text.\n")
        run("ingest", self.project)
        code, out, _ = run("ingest", self.project)
        self.assertIn("unchanged, skipped", out)
        code, out, _ = run("ingest", self.project, "--force")
        self.assertIn("1 sections", out)
        later = os.stat(self.project / "library" / "extracted" / "notes.txt.jsonl").st_mtime + 5
        raw.write_text("New text.\n")
        os.utime(raw, (later, later))
        code, out, _ = run("ingest", self.project)
        self.assertIn("1 sections", out)

    def test_search_without_ingested_files_says_so(self):
        code, _, err = run("search", self.project, "anything")
        self.assertEqual(code, 1)
        self.assertIn("Nothing to search", err)


class ShippedProjects(unittest.TestCase):
    """The projects in this repository must keep passing their own check."""

    def test_examples_and_projects_have_no_problems(self):
        for parent in ("examples", "projects"):
            for project in sorted((ROOT / parent).iterdir()):
                if not (project / "sources.jsonl").exists():
                    continue
                with self.subTest(project=project.name):
                    code, out, _ = run("check", project)
                    self.assertEqual(code, 0, out[-600:])
                    self.assertNotIn("broken link", out)
                    self.assertNotIn("coverage block out of date", out)

    def test_packaged_skill_matches_the_source(self):
        import zipfile
        package = ROOT / "dist" / "topic-compiler.skill"
        if not package.exists():
            self.skipTest("no packaged skill")
        skill = SCRIPT.parents[1]
        with zipfile.ZipFile(package) as archive:
            packed = {name for name in archive.namelist() if not name.endswith("/")}
            source = {f"topic-compiler/{p.relative_to(skill).as_posix()}" for p in skill.rglob("*")
                      if p.is_file() and "__pycache__" not in p.parts}
            self.assertEqual(packed, source)
            for name in sorted(packed):
                self.assertEqual(archive.read(name), (skill / name.split("/", 1)[1]).read_bytes(),
                                 f"{name} differs: repackage dist/topic-compiler.skill")


if __name__ == "__main__":
    unittest.main()
