"""한국 조사와 고정된 엑셀 표에서 연구 작업공간으로 이어지는 경로."""

import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from openpyxl import Workbook

from polihub.acquisition import acquire, valid_local
from polihub.core import CAT, digest, read, search, study
from polihub.validation import load_item


class KoreaDataTests(unittest.TestCase):
    def test_sources_and_survey_design(self):
        for term, expected in (("행정패널", "kipa-panel-2011"), ("노동패널", "klips"), ("이민자조사", "iscl")):
            self.assertEqual(search(term)[0]["id"], expected)
        datasets = [d for d in CAT["datasets"].values() if d.get("research_fields")]
        self.assertGreaterEqual(len(datasets), 23)
        for d in datasets:
            r = CAT["releases"][d["default_release"]]
            self.assertTrue(set(d["research_fields"]) <= CAT["korea_fields"].keys())
            self.assertIn("KR", d["project_regions"])
            self.assertIn(d["source_url"], r["evidence"])
            for doc in r["documentation"]:
                self.assertTrue(doc["title"] and doc["url"].startswith("https://"))
        self.assertEqual(CAT["datasets"]["kipa-panel-2011"]["design"], "panel_baseline")
        self.assertFalse(CAT["datasets"]["kipa-panel-2011"]["individual_panel"])
        self.assertEqual(CAT["datasets"]["iscl"]["design"], "cross")
        self.assertNotEqual(CAT["datasets"]["koweps-main"]["default_release"], CAT["datasets"]["koweps"]["default_release"])
        for i in ("unhcr-population", "unhcr-asylum-applications"):
            r = CAT["releases"][i + "-release"]
            self.assertEqual(r["country_key"], "coa_iso")
            self.assertIn("USA", r["countries"])
            self.assertIn("KOR", r["countries"])

    def test_workbook_keeps_original_and_only_extracts_catalogued_table(self):
        i = "mois-foreign-residents"
        spec = study([i])
        r = CAT["releases"][i + "-release"]
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            book = Workbook()
            sheet = book.active
            sheet.title = "조사표"
            sheet.append(["설명", "분류", "미사용"])
            sheet.append(["합계", 123, "제외"])
            sheet.append(["부분", "*", "제외"])
            book.create_sheet("별도 집계").append(["다른 단위"])
            file = root / "test.xlsx"
            book.save(file)
            opt = dict(CAT["files"][r["files"][0]], bytes=file.stat().st_size, sha256=digest(file),
                       rows=2, header=["region", "count"], worksheet={"title":"조사표","rows":[2,3],"columns":[1,2]})
            with patch.dict(CAT["files"], {opt["id"]: opt}):
                register = (i, file, r["version"], None, None, None)
                result = acquire(root, spec, register)[i]
                self.assertEqual(result["rows"], 2)
                rec = read(root / "acquisition_manifest.json")["items"][i]
                self.assertTrue(valid_local(root, rec))
                self.assertEqual((root / rec["raw"]).read_bytes(), file.read_bytes())
                frame, _, _, _ = load_item(root, spec, spec["datasets"][0], rec)
                self.assertEqual(frame["count"].tolist(), ["123", "*"])
                self.assertEqual(acquire(root, spec)[i]["via"], "study_reuse")
                file.write_bytes(b"not the pinned release")
                with self.assertRaisesRegex(ValueError, "SHA-256"):
                    acquire(root, spec, register)
                self.assertTrue(valid_local(root, read(root / "acquisition_manifest.json")["items"][i]))
