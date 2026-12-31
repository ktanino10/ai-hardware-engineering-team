"""Public reader navigation checks; no CAD, design regeneration or network."""
import html.parser
import json
import pathlib
import re
import shutil
import subprocess
import unittest
import urllib.parse


ROOT = pathlib.Path(__file__).resolve().parents[2]
INVENTORY = json.loads((ROOT / "docs/language-coverage.json").read_text(encoding="utf-8"))


def edition_paths():
    pairs = INVENTORY["entry_points"] + INVENTORY["new_pairs"]
    return {pair[lang] for pair in pairs for lang in ("en", "ja")}


def without_fences(text):
    return re.sub(r"^```.*?^```[^\n]*", "", text, flags=re.MULTILINE | re.DOTALL)


def anchors(text):
    counts = {}
    result = set()
    for title in re.findall(r"^#{1,6}\s+(.+)", without_fences(text), re.MULTILINE):
        slug = re.sub(r"[^\w\- ]", "", title.lower()).replace(" ", "-")
        count = counts.get(slug, 0)
        counts[slug] = count + 1
        result.add(f"{slug}-{count}" if count else slug)
    return result


class Page(html.parser.HTMLParser):
    def __init__(self, text):
        super().__init__()
        self.lang = None
        self.ids = set()
        self.links = []
        self.local_assets = []
        self.videos = []
        self.tracks = []
        self.has_main = False
        self.feed(text)

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if "id" in attrs:
            self.ids.add(attrs["id"])
        if tag == "html":
            self.lang = attrs.get("lang")
        if tag == "main":
            self.has_main = True
        if tag == "a":
            self.links.append(attrs.get("href", ""))
        if tag == "link":
            self.local_assets.append(attrs.get("href", ""))
        if tag == "script" and "src" in attrs:
            self.local_assets.append(attrs["src"])
        if "data-poster" in attrs:
            self.local_assets.append(attrs["data-poster"])
        if tag == "video":
            self.videos.append(attrs)
        if tag == "track":
            self.tracks.append(attrs)


class BilingualWorkflowDocsTests(unittest.TestCase):
    def test_inventory_has_unique_sources_and_real_language_destinations(self):
        sources = [row["source"] for row in INVENTORY["entry_points"]]
        self.assertEqual(len(sources), len(set(sources)))
        self.assertRegex(INVENTORY["source_revision"], r"^[0-9a-f]{40}$")
        self.assertEqual(INVENTORY["source_revision"], INVENTORY["config_revision"])
        for row in INVENTORY["entry_points"]:
            with self.subTest(source=row["source"]):
                self.assertIn(row["kind"], {"translation", "reading-edition"})
                self.assertNotEqual(row["en"], row["ja"])
                for key in ("source", "en", "ja"):
                    self.assertTrue((ROOT / row[key]).is_file(), row[key])
                japanese = (ROOT / row["ja"]).read_text(encoding="utf-8")
                self.assertRegex(japanese, r"[\u3040-\u30ff]")

    def test_every_reader_readme_and_markdown_path_is_classified(self):
        tracked = subprocess.run(
            ["git", "ls-files", "-z", "*.md"], cwd=ROOT,
            check=True, capture_output=True, text=True,
        ).stdout.split("\0")
        sources = {row["source"] for row in INVENTORY["entry_points"]}
        editions = edition_paths()
        references = set(INVENTORY["shared_reference_paths"])
        prefixes = tuple(
            INVENTORY["shared_machine_policy_prefixes"]
            + INVENTORY["shared_engineering_record_prefixes"]
        )
        for name in filter(None, tracked):
            with self.subTest(path=name):
                if pathlib.PurePosixPath(name).name == "README.md":
                    self.assertIn(name, sources | editions)
                self.assertTrue(
                    name in sources | editions | references or name.startswith(prefixes),
                    f"Unclassified Markdown: {name}",
                )

    def test_local_links_and_fragments_in_reader_editions(self):
        # Original domain ledgers retain their historical prose unchanged.
        paths = {p for p in edition_paths() if p.startswith("docs/") or "/" not in p}
        for name in sorted(paths):
            path = ROOT / name
            text = without_fences(path.read_text(encoding="utf-8"))
            for target in re.findall(r"\[[^\]]+\]\(([^)\s]+)\)", text):
                parsed = urllib.parse.urlsplit(target)
                if parsed.scheme or parsed.netloc:
                    continue
                destination = (path.parent / urllib.parse.unquote(parsed.path)).resolve()
                if not parsed.path:
                    destination = path
                with self.subTest(page=name, target=target):
                    self.assertTrue(destination.is_relative_to(ROOT))
                    self.assertTrue(destination.exists(), target)
                    if destination.suffix == ".md" and parsed.fragment:
                        self.assertIn(
                            urllib.parse.unquote(parsed.fragment),
                            anchors(destination.read_text(encoding="utf-8")),
                        )

    def test_reader_skill_links_match_the_portable_plugin(self):
        expected = {
            path.relative_to(ROOT).as_posix()
            for path in (ROOT / "plugins/hardware-maker-toolkit/skills").glob("*/SKILL.md")
        }
        prefix = "https://github.com/ktanino10/ai-hardware-engineering-team/blob/main/"
        for suffix in ("", ".ja"):
            with self.subTest(edition=suffix):
                readme = (ROOT / f"README{suffix}.md").read_text(encoding="utf-8")
                landing = Page((ROOT / f"visualization/index{suffix}.html").read_text(encoding="utf-8"))
                self.assertEqual(set(re.findall(r"\]\(([^)\s]+/SKILL\.md)\)", readme)), expected)
                self.assertEqual({link for link in landing.links if link.endswith("/SKILL.md")},
                                 {prefix + name for name in expected})

    def test_pages_routes_stay_inside_uploaded_directory(self):
        pages_root = ROOT / "visualization"
        for lang, filename, other in (
            ("en", "index.html", "index.ja.html"),
            ("ja", "index.ja.html", "index.html"),
        ):
            page = Page((pages_root / filename).read_text(encoding="utf-8"))
            with self.subTest(lang=lang):
                self.assertEqual(page.lang, lang)
                self.assertTrue(page.has_main)
                self.assertIn(other, page.links)
                self.assertIn(f"dashboard/index.html?lang={lang}", page.links)
                self.assertIn("annealing/index.html", page.links)
                self.assertIn("annealing/en/index.html", page.links)

        for filename in ("index.html", "index.ja.html", "annealing/index.html", "annealing/en/index.html"):
            source = pages_root / filename
            page = Page(source.read_text(encoding="utf-8"))
            with self.subTest(page=filename):
                for target in page.links + page.local_assets:
                    url = urllib.parse.urlsplit(target)
                    if url.scheme or url.netloc:
                        continue
                    self.assertTrue(url.path or url.fragment, target)
                    path = (source.parent / url.path).resolve() if url.path else source
                    self.assertTrue(path.is_relative_to(pages_root), target)
                    self.assertTrue(path.is_file(), target)
                    if url.fragment:
                        destination = page if path == source else Page(path.read_text(encoding="utf-8"))
                        self.assertIn(url.fragment, destination.ids, target)

    def test_japanese_annealing_lessons_have_local_media_and_both_return_links(self):
        path = ROOT / "visualization/annealing/index.html"
        lesson = Page(path.read_text(encoding="utf-8"))
        self.assertEqual(lesson.lang, "ja")
        self.assertIn("../index.html", lesson.links)
        self.assertIn("../index.ja.html", lesson.links)
        self.assertIn("../index.ja.html#setup", lesson.links)
        self.assertIn("en/index.html", lesson.links)
        self.assertTrue({"classical", "quantum", "practice", "routing", "references"} <= lesson.ids)
        self.assertEqual(len(lesson.videos), 2)
        self.assertEqual(len(lesson.tracks), 2)
        for name, video, track in zip(("classical", "quantum"), lesson.videos, lesson.tracks):
            with self.subTest(lesson=name):
                self.assertTrue({"controls", "muted", "playsinline"} <= video.keys())
                self.assertNotIn("autoplay", video)
                self.assertEqual(video["preload"], "none")
                self.assertEqual((track["kind"], track["srclang"]), ("captions", "ja"))
                for asset, suffix in ((video["src"], ".mp4"), (video["poster"], ".png"),
                                      (track["src"], ".vtt")):
                    self.assertEqual(asset, name + suffix)
                    self.assertTrue((path.parent / asset).is_file(), asset)

    def test_english_lessons_offer_matching_media_without_a_preselected_movie(self):
        path = ROOT / "visualization/annealing/en/index.html"
        lesson = Page(path.read_text(encoding="utf-8"))
        self.assertEqual(lesson.lang, "en")
        self.assertIn("../index.html", lesson.links)
        self.assertIn("../../index.html#setup", lesson.links)
        video, = lesson.videos
        track, = lesson.tracks
        self.assertTrue({"controls", "muted", "playsinline"} <= video.keys())
        self.assertFalse({"autoplay", "src", "poster"} & video.keys())
        self.assertEqual(video["preload"], "none")
        self.assertEqual((track["kind"], track["srclang"]), ("captions", "en"))
        self.assertNotIn("default", track)  # The videos already have on-screen subtitles.
        titles = {"classical", "quantum", "01-footprint", "02-routing", "03-layers",
                  "04-height", "05-assembly", "06-overview"}
        for folder, extension in (("media", "mp4"), ("media", "vtt"), ("media", "png"), ("notes", "txt")):
            with self.subTest(extension=extension):
                expected = {f"{folder}/{name}.{extension}" for name in titles}
                links = lesson.links + lesson.local_assets
                self.assertEqual({url for url in links if url.endswith("." + extension)}, expected)
                self.assertEqual({p.relative_to(path.parent).as_posix()
                                  for p in (path.parent / folder).glob(f"*.{extension}")}, expected)

    def test_firmware_direction_command_keeps_preconditions_in_table_cell(self):
        text = (ROOT / "docs/bench-imu-01-firmware.ja.md").read_text(encoding="utf-8")
        rows = [line for line in text.splitlines() if line.startswith("| `DIR ")]
        self.assertEqual(len(rows), 1)
        cells = re.split(r"(?<!\\)\|", rows[0].strip().strip("|"))
        self.assertEqual(len(cells), 2, "An unescaped pipe hides the DIR preconditions in GFM")
        self.assertEqual(cells[0].strip().replace(r"\|", "|"), "`DIR <0|1>`")
        for condition in ("0 forward / 1 reverse", "armed", "duty 0"):
            self.assertIn(condition, cells[1])

    @unittest.skipUnless(shutil.which("node"), "Node unavailable: dashboard VM check not run")
    def test_dashboard_language_behavior(self):
        result = subprocess.run(
            ["node", "tools/tests/test_dashboard_i18n.cjs"], cwd=ROOT,
            capture_output=True, text=True,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)


if __name__ == "__main__":
    unittest.main()
