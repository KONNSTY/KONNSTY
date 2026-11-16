"""Offline checks for the public profile README.

The profile page is the only artifact in this repository. These tests keep
links on HTTPS and on known hosts, require image labels, and reject secret-like
assignments before they can be committed.
"""

import re
import unittest
from pathlib import Path

README = Path(__file__).resolve().parents[1] / "README.md"

ALLOWED_HOSTS = {
    "linkedin.com",
    "www.linkedin.com",
    "reglerproductions.com",
    "www.reglerproductions.com",
    "github.com",
    "img.shields.io",
}

URLS = re.compile(r"https?://[^\s)\"'>]+")
HTML_IMAGES = re.compile(r"<img\b[^>]*>", re.IGNORECASE)
MARKDOWN_IMAGES = re.compile(r"!\[([^\]]*)\]\(([^)]+)\)")
SECRET_ASSIGNMENT = re.compile(
    r"(?i)\b(api[_-]?key|secret|password|token|webhook)\b\s*[:=]\s*\S+"
)


class ReadmeSafetyTests(unittest.TestCase):
    def setUp(self):
        self.text = README.read_text(encoding="utf-8")

    def test_readme_is_utf8_text_with_trailing_newline(self):
        raw = README.read_bytes()
        raw.decode("utf-8")
        self.assertTrue(raw.endswith(b"\n"))

    def test_links_are_https_and_allowlisted(self):
        urls = URLS.findall(self.text)
        self.assertGreaterEqual(len(urls), 4)
        for url in urls:
            self.assertTrue(url.startswith("https://"), url)
            host = url.split("/", 3)[2].split("@")[-1].split(":")[0]
            self.assertIn(host, ALLOWED_HOSTS, url)

    def test_no_dangerous_schemes(self):
        lowered = self.text.lower()
        for scheme in ("javascript:", "data:", "vbscript:", "http://"):
            self.assertNotIn(scheme, lowered)

    def test_images_have_non_empty_alt_text(self):
        html_images = HTML_IMAGES.findall(self.text)
        self.assertGreaterEqual(len(html_images), 1)
        for image in html_images:
            alt = re.search(r'alt="([^"]+)"', image)
            self.assertIsNotNone(alt, image)
        markdown_images = MARKDOWN_IMAGES.findall(self.text)
        self.assertGreaterEqual(len(markdown_images), 1)
        for alt, _target in markdown_images:
            self.assertTrue(alt.strip())

    def test_badge_labels_match_visible_text(self):
        self.assertIn('alt="Open to remote roles and B2B contracts"', self.text)
        self.assertIn("![.NET / ASP.NET Core](", self.text)
        self.assertIn("![Unreal Engine 5](", self.text)
        self.assertIn(".NET%20%2F%20ASP.NET%20Core", self.text)
        self.assertNotIn(".NET%20/%20", self.text)

    def test_featured_project_links(self):
        for name in (
            "Review-Puls-Ai",
            "DevForge-Core-Public-Beta-",
            "BabelEast-",
            "StreetSpeed-WebGL-Unity",
        ):
            self.assertIn(f"https://github.com/KONNSTY/{name}", self.text)

    def test_no_secret_assignments(self):
        self.assertIsNone(SECRET_ASSIGNMENT.search(self.text))


if __name__ == "__main__":
    unittest.main()
