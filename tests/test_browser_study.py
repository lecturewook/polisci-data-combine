"""브라우저 ZIP이 기존 로컬 수집·가져오기 경로에 들어가는지 확인한다."""
import tempfile
import unittest
from pathlib import Path

from polihub.acquisition import acquire, valid_local
from polihub.core import CAT, digest, read, study, write
from scripts.monthly_status import check_series


class BrowserStudyTests(unittest.TestCase):
    def test_bundle_reuses_original_and_rejects_changed_inputs(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            spec = study(["klips", "nastab"])
            version = "시험 배포판"
            spec["datasets"][0]["version"] = version
            source = root / "inputs/klips/source.csv"
            source.parent.mkdir(parents=True)
            source.write_bytes("응답,차수\n예,1\n".encode())
            entry = dict(path="inputs/klips/source.csv", version=version, release="klips-release",
                         bytes=source.stat().st_size, sha256=digest(source), encoding="utf-8", delimiter=",")
            receipt = {"schema_version":1, "items":{"klips":entry}}
            write(root / "browser_files.json", receipt)
            first = acquire(root, spec)
            self.assertEqual(first["klips"]["via"], "browser_zip")
            self.assertEqual(first["klips"]["rows"], 1)
            self.assertEqual(first["nastab"]["status"], "waiting")
            self.assertEqual(acquire(root, spec)["klips"]["via"], "study_reuse")
            for key, value in [("path", "../outside.csv"), ("sha256", "0" * 64), ("release", "nastab-release")]:
                bad = dict(entry)
                bad[key] = value
                write(root / "browser_files.json", {"items":{"klips":bad}})
                acquire(root, spec)
                record = read(root / "acquisition_manifest.json")
                self.assertTrue(valid_local(root, record["items"]["klips"]))
                self.assertEqual(next(x for x in reversed(record["history"]) if x["dataset"]=="klips")["status"],"failed")

            write(root / "browser_files.json", receipt)
            correction = root / "corrected.csv"
            correction.write_text("응답,차수\n수정본,1\n", encoding="utf-8")
            acquire(root, spec, ("klips",correction,version,None,"utf-8",","))
            reused = acquire(root, spec)["klips"]
            self.assertEqual(reused["sha256"], digest(correction))

    def test_indicator_sources_and_monthly_failures(self):
        indicators = read(Path(__file__).resolve().parents[1] / "catalog/indicators.json")["records"]
        self.assertEqual(len(indicators), len({i["name"] for i in indicators}))
        for indicator in indicators:
            self.assertTrue(indicator["url"].startswith("https://"))
            if "dataset" in indicator: self.assertIn(indicator["dataset"], CAT["datasets"])
        def version(period):
            return dict(identifier="1", **{"@type":"Dataset"}, alternateName="월자료_"+period, dateModified="2026-12-01")
        data = check_series({}, "1", "2026-12-02", lambda u:version("20261031"))
        data = check_series(data, "1", "2027-01-01", lambda u:version("20261130"))
        data = check_series(data, "1", "2027-01-01", lambda u:version("20261031"))
        self.assertEqual([v["reference_date"] for v in data["versions"]],["2026-10-31","2026-11-30"])
        retry = check_series(data, "1", "2027-02-01", lambda u:{"identifier":"other"})
        self.assertEqual(retry["versions"],data["versions"])
        self.assertEqual(retry["last_success"],"2027-01-01")
        self.assertEqual(retry["status"],"재확인 필요")
