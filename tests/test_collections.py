"""원문 표제·보조 링크·한국어 색인의 무결성을 점검한다."""

import json
import unittest
from pathlib import Path

from scripts.check_collection_links import web_url
from scripts.check_collections import compare, extract

CATALOG = Path(__file__).resolve().parents[1] / "catalog"
ROW = """
<section>
<a href="https://source.example/data"><em>Original</em> Title</a>
<span>info</span> <a href="https://source.example/dictionary">Codebook</a>
<a href="/pages/linkChangeForm.php?ID_KEY={key}">.</a>
</section>"""


class CollectionTest(unittest.TestCase):
    def test_source_rows_with_shared_title_and_address(self):
        rows = extract(ROW.format(key=10) + ROW.format(key=20))
        self.assertEqual([r["id"] for r in rows], ["10", "20"])
        self.assertEqual([r["title"] for r in rows], ["Original Title"] * 2)
        self.assertEqual(rows[1]["links"], [{"title": "Codebook", "url": "https://source.example/dictionary"}])
        self.assertEqual(compare(rows, list(reversed(rows))), 2)
        with self.assertRaises(ValueError):
            compare(rows, [rows[0], dict(rows[1], title="번역한 제목")])
        with self.assertRaises(ValueError):
            compare(rows, [rows[0]])
        for change in (ROW.format(key=10), ROW.format(key=11).replace("info", "")):
            with self.assertRaises(ValueError):
                extract(ROW.format(key=10) + change)

    def test_all_annotations_and_references(self):
        catalog = json.loads((CATALOG / "catalog.json").read_text())
        directory = json.loads((CATALOG / "collections.json").read_text())
        rows = directory["records"]
        self.assertGreater(len(rows), 300)
        self.assertEqual(len(rows), len({r["id"] for r in rows}))
        urls = set()
        for r in rows:
            with self.subTest(source_id=r["id"]):
                self.assertTrue(r["id"].isdecimal() and r["title"].strip())
                self.assertRegex(r["description_ko"], "[가-힣]")
                self.assertTrue(r["topics"])
                self.assertTrue(set(r["topics"]) <= directory["topics"].keys())
                self.assertTrue(set(r.get("dataset_ids", [])) <= catalog["datasets"].keys())
                self.assertTrue(web_url(r["url"]))
                urls.add(r["url"])
                urls.update(a["url"] for a in r["links"])
                for a in [*r["links"], *r.get("resources", [])]:
                    self.assertTrue(a["title"].strip() and web_url(a["url"]))
        self.assertEqual(urls, set(directory["access"]["urls"]))
        self.assertEqual(len({r["description_ko"] for r in rows}), len(rows))
        self.assertIn("Zenobo - Open Access Data Repository", [r["title"] for r in rows])
