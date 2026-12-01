"""공개 수정 통계표를 실제 연구 폴더로 수집해 시도별 분석 표와 대조한다."""

import json
import tempfile
import time
from pathlib import Path
from urllib.parse import urlsplit

from openpyxl import load_workbook

from polihub.acquisition import acquire
from polihub.core import CAT, read, study
from polihub.journal_publisher import Publisher
from polihub.validation import load_item, validate

DATASET = "mois-foreign-residents"


def verify(root):
    spec = study([DATASET])
    item = spec["datasets"][0]
    release = CAT["releases"][item["release"]]
    file = CAT["files"][release["files"][0]]
    url = file["url"]
    host = Publisher(urlsplit(url).hostname)
    host.robots()
    if host.stop or not host.policy.can_fetch(url, "PoliHub/1.0"):
        raise ValueError(host.stop or "공식 통계표 자동 열람 제한")
    time.sleep(max(0, host.interval - (time.monotonic() - host.last)))
    result = acquire(root, spec)[DATASET]
    if result["status"] != "received":
        raise ValueError(result.get("reason", "파일 수신 실패"))
    rec = read(root / "acquisition_manifest.json")["items"][DATASET]
    frame, _, _, _ = load_item(root, spec, item, rec)
    book = load_workbook(root / rec["raw"], read_only=True, data_only=True)
    try:
        assert len(book.sheetnames) == 30
        assert len(frame) == file["rows"] == 18
        assert list(frame) == file["header"]
        national = frame.loc[frame.region == "전국"].squeeze()
        assert int(national.foreign_residents) == 2662967
        assert int(national.total_population) == 51817499
        assert frame.loc[frame.region != "전국", "foreign_residents"].astype(int).sum() == int(national.foreign_residents)
        assert validate(root, spec)["datasets"][DATASET]["status"] == "checked"
        return {"url": url, "sha256": rec["sha256"], "bytes": rec["bytes"], "sheets": len(book.sheetnames),
                "worksheet": file["worksheet"]["title"], "rows": len(frame), "columns": len(frame.columns),
                "regions": frame.region.tolist(), "national_foreign_residents": int(national.foreign_residents),
                "validation": "checked", "reuse": acquire(root, spec)[DATASET]["via"]}
    finally:
        book.close()


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as temp:
        print(json.dumps(verify(Path(temp)), ensure_ascii=False))
