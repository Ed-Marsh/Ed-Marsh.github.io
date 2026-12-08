"""Checks for the published files in site/."""

import json
import os
import re
import unittest
from html.parser import HTMLParser
from pathlib import Path
from xml.etree import ElementTree

SITE = Path(__file__).resolve().parent.parent / "site"
BASE = "https://ed-marsh.github.io"
PAGES = {
    "/": (
        "Ed Marsh | Software developer at SL Software",
        "Ed Marsh builds software at SL Software in the UK. MeshToys for Meshtastic, "
        "the FaceChan imageboard, an anechoic chamber planner and more.",
    ),
    "/meshtoys/": (
        "MeshToys: Meshtastic bot with LoRa games and tools",
        "Run weather, mail, offline Wikipedia and text games like Zork over Meshtastic "
        "LoRa radio, from a PC or Raspberry Pi at home. Free to download.",
    ),
    "/chamber-planner/": (
        "Anechoic Chamber Panel Planner: cut lists, BOM and DXF",
        "Free tool to plan an anechoic chamber: enter the dimensions and get a panel "
        "cut list, hat and flat cut list, bill of materials and DXF drawings.",
    ),
    "/facechan/": (
        "FaceChan: self-hosted anonymous imageboard (ActivityPub)",
        "A free, MIT licensed anonymous imageboard you host yourself, over Tor or "
        "clearnet, with ActivityPub federation between instances. Runs with Docker.",
    ),
}
MAX_IMAGE_BYTES = 400 * 1024


class Page(HTMLParser):
    """Collects the parts of a page that the checks look at."""

    def __init__(self, source):
        super().__init__()
        self.lang = None
        self.title = ""
        self.meta = {}
        self.canonical = None
        self.h1_count = 0
        self.refs = []
        self.images = []
        self.scripts = []  # (type attribute, body)
        self._open = None
        self.feed(source)

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "html":
            self.lang = attrs.get("lang")
        elif tag == "title":
            self._open = "title"
        elif tag == "meta":
            key = attrs.get("name") or attrs.get("property")
            if key:
                self.meta[key] = attrs.get("content", "")
        elif tag == "link" and attrs.get("rel") == "canonical":
            self.canonical = attrs.get("href")
        elif tag == "h1":
            self.h1_count += 1
        elif tag == "img":
            self.images.append(attrs)
        elif tag == "script":
            self.scripts.append([attrs.get("type"), ""])
            self._open = "script"
        for name in ("href", "src"):
            if attrs.get(name):
                self.refs.append(attrs[name])

    def handle_endtag(self, tag):
        if tag == self._open:
            self._open = None

    def handle_data(self, data):
        if self._open == "title":
            self.title += data
        elif self._open == "script":
            self.scripts[-1][1] += data


def file_for(url_path):
    """The file GitHub Pages would serve for a root-relative path."""
    url_path = url_path.split("#")[0].split("?")[0]
    if url_path.endswith("/"):
        url_path += "index.html"
    return url_path.lstrip("/")


def exists_exact_case(relative):
    """True only if every part of the path matches, letter case included."""
    folder = SITE
    for part in relative.split("/"):
        if not folder.is_dir() or part not in os.listdir(folder):
            return False
        folder = folder / part
    return folder.is_file()


class SiteTests(unittest.TestCase):
    def load(self, path):
        file = SITE / file_for(path)
        self.assertTrue(file.is_file(), f"missing {file}")
        return Page(file.read_text(encoding="utf-8"))

    def test_head(self):
        for path in PAGES:
            with self.subTest(page=path):
                page = self.load(path)
                title, description = PAGES[path]
                self.assertEqual(page.lang, "en-GB")
                self.assertIn("width=device-width", page.meta.get("viewport", ""))
                self.assertEqual(page.title, title)
                self.assertEqual(page.meta.get("description"), description)
                self.assertLessEqual(len(title), 60)
                self.assertLessEqual(len(description), 160)
                self.assertEqual(page.canonical, BASE + path)

    def test_open_graph(self):
        for path in PAGES:
            with self.subTest(page=path):
                page = self.load(path)
                self.assertTrue(page.meta.get("og:title"))
                self.assertTrue(page.meta.get("og:description"))
                self.assertEqual(page.meta.get("og:url"), BASE + path)
                image = page.meta.get("og:image", "")
                self.assertTrue(image.startswith(BASE + "/"), image)
                self.assertTrue(exists_exact_case(file_for(image[len(BASE) :])), image)

    def test_json_ld(self):
        for path in PAGES:
            with self.subTest(page=path):
                page = self.load(path)
                self.assertEqual([kind for kind, _ in page.scripts], ["application/ld+json"])
                self.assertIn("@type", json.loads(page.scripts[0][1]))

    def test_one_h1(self):
        for path in PAGES:
            with self.subTest(page=path):
                page = self.load(path)
                self.assertEqual(page.h1_count, 1)

    def test_internal_links(self):
        for path in PAGES:
            with self.subTest(page=path):
                page = self.load(path)
                for ref in page.refs:
                    if ref.startswith("/"):
                        self.assertTrue(exists_exact_case(file_for(ref)), f"broken: {ref}")
                    else:
                        self.assertTrue(
                            ref.startswith(("https://", "#")), f"not root-relative: {ref}"
                        )

    def test_images(self):
        for path in PAGES:
            with self.subTest(page=path):
                page = self.load(path)
                for image in page.images:
                    src = image.get("src", "")
                    self.assertTrue(image.get("alt", "").strip(), f"no alt: {src}")
                    self.assertTrue(image.get("width"), f"no width: {src}")
                    self.assertTrue(image.get("height"), f"no height: {src}")
                    size = (SITE / file_for(src)).stat().st_size
                    self.assertLessEqual(size, MAX_IMAGE_BYTES, f"too big: {src}")

    def test_no_email(self):
        self.assertTrue(SITE.is_dir(), "no site/ folder")
        for file in SITE.rglob("*"):
            if file.suffix in (".html", ".txt", ".xml"):
                with self.subTest(file=file.name):
                    text = file.read_text(encoding="utf-8")
                    self.assertNotIn("mailto:", text)
                    self.assertIsNone(re.search(r"[\w.+-]+@[\w-]+\.[a-z]{2,}", text))

    def test_facechan_is_honest_about_ip_logging(self):
        text = (SITE / "facechan" / "index.html").read_text(encoding="utf-8")
        self.assertNotIn("no data collection", text)
        self.assertIn("IP address is stored", text)

    def test_facechan_screenshots(self):
        names = ["feed", "boards", "board", "communities", "create-community",
                 "moderation", "admin", "admin-federation", "settings", "thread"]
        page = self.load("/facechan/")
        self.assertEqual(
            sorted(image["src"] for image in page.images),
            sorted(f"/assets/facechan/{name}.png" for name in names),
        )
        self.assertEqual(page.meta["og:image"], f"{BASE}/assets/facechan/boards.png")
        home = self.load("/")
        self.assertIn("/assets/facechan/boards.png", [image["src"] for image in home.images])

    def test_header_focus_ring_shows_on_the_band(self):
        css = (SITE / "assets" / "style.css").read_text(encoding="utf-8")
        self.assertIn(".site-header :focus-visible", css)

    def test_favicon(self):
        for path in PAGES:
            with self.subTest(page=path):
                text = (SITE / file_for(path)).read_text(encoding="utf-8")
                self.assertIn('<link rel="icon" href="/assets/favicon.svg"', text)
        self.assertTrue(exists_exact_case("assets/favicon.svg"))

    def test_sitemap(self):
        file = SITE / "sitemap.xml"
        self.assertTrue(file.is_file(), "missing sitemap.xml")
        urls = [el.text for el in ElementTree.parse(file).iter() if el.tag.endswith("loc")]
        self.assertEqual(sorted(urls), sorted(BASE + path for path in PAGES))

    def test_robots(self):
        file = SITE / "robots.txt"
        self.assertTrue(file.is_file(), "missing robots.txt")
        lines = file.read_text(encoding="utf-8").splitlines()
        self.assertIn(f"Sitemap: {BASE}/sitemap.xml", lines)
        self.assertNotIn("Disallow: /", lines)


if __name__ == "__main__":
    unittest.main()
