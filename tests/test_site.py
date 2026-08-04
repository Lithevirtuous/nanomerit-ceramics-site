from __future__ import annotations

import re
import unittest
import xml.etree.ElementTree as ET
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit


ROOT = Path(__file__).resolve().parents[1]


class SiteParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.ids: list[str] = []
        self.references: set[str] = set()
        self.images: list[dict[str, str | None]] = []
        self.filter_states: list[str | None] = []
        self.nav_controls: list[str | None] = []
        self.title_parts: list[str] = []
        self.in_title = False
        self.meta_description: str | None = None
        self.canonical: str | None = None

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        values = dict(attrs)
        if element_id := values.get("id"):
            self.ids.append(element_id)
        for attribute in ("src", "href"):
            if reference := values.get(attribute):
                self.references.add(reference)
        if tag == "img":
            self.images.append(values)
        if "data-filter" in values:
            self.filter_states.append(values.get("aria-pressed"))
        if "data-nav-toggle" in values:
            self.nav_controls.append(values.get("aria-controls"))
        if tag == "title":
            self.in_title = True
        if tag == "meta" and values.get("name") == "description":
            self.meta_description = values.get("content")
        if tag == "link" and values.get("rel") == "canonical":
            self.canonical = values.get("href")

    def handle_endtag(self, tag: str) -> None:
        if tag == "title":
            self.in_title = False

    def handle_data(self, data: str) -> None:
        if self.in_title:
            self.title_parts.append(data)


def local_path(reference: str) -> Path | None:
    parsed = urlsplit(reference)
    if parsed.scheme or parsed.netloc or reference.startswith(("#", "mailto:", "tel:")):
        return None
    return ROOT / parsed.path


class SiteTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.html = (ROOT / "index.html").read_text(encoding="utf-8")
        cls.css = (ROOT / "styles.css").read_text(encoding="utf-8")
        cls.script = (ROOT / "script.js").read_text(encoding="utf-8")
        cls.parser = SiteParser()
        cls.parser.feed(cls.html)

    def test_metadata_is_present(self) -> None:
        self.assertTrue("".join(self.parser.title_parts).strip())
        self.assertTrue(self.parser.meta_description)
        self.assertEqual(self.parser.canonical, "https://nanomeritceramics.com/")

    def test_ids_are_unique(self) -> None:
        self.assertEqual(len(self.parser.ids), len(set(self.parser.ids)))

    def test_images_have_alt_text(self) -> None:
        for image in self.parser.images:
            self.assertIn("alt", image)

    def test_all_local_references_exist(self) -> None:
        css_references = set(re.findall(r"url\(['\"]?([^)'\"]+)", self.css))
        for reference in self.parser.references | css_references:
            path = local_path(reference)
            if path is not None:
                self.assertTrue(path.is_file(), f"Missing local reference: {reference}")

    def test_every_public_asset_is_used(self) -> None:
        used = {
            path.relative_to(ROOT).as_posix()
            for ref in self.parser.references
            if (path := local_path(ref)) is not None and "assets" in path.parts
        }
        used.update(
            ref
            for ref in re.findall(r"url\(['\"]?([^)'\"]+)", self.css)
            if ref.startswith("assets/")
        )
        published = {
            path.relative_to(ROOT).as_posix()
            for path in (ROOT / "assets").rglob("*")
            if path.is_file()
        }
        self.assertEqual(published, used)

    def test_interactive_controls_expose_state(self) -> None:
        self.assertEqual(self.parser.filter_states[0], "true")
        self.assertTrue(
            all(state in {"true", "false"} for state in self.parser.filter_states)
        )
        self.assertEqual(self.parser.nav_controls, ["site-navigation"])
        self.assertIn('setAttribute("aria-pressed"', self.script)
        self.assertIn('setAttribute("aria-label"', self.script)

    def test_sitemap_and_robots_match_canonical_domain(self) -> None:
        tree = ET.parse(ROOT / "sitemap.xml")
        locations = [element.text for element in tree.findall("{*}url/{*}loc")]
        self.assertEqual(locations, ["https://nanomeritceramics.com/"])
        robots = (ROOT / "robots.txt").read_text(encoding="utf-8")
        self.assertIn("https://nanomeritceramics.com/sitemap.xml", robots)


if __name__ == "__main__":
    unittest.main()
