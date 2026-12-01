"""행정안전부가 공개한 외국인주민 통계표의 판본과 표 구성을 확인한다."""

import hashlib
import io
import json
import argparse
import time
from urllib.parse import urlsplit
from urllib.request import Request

from openpyxl import load_workbook
from polihub.journal_publisher import AGENT, Publisher

# 2025년 11월 1일 기준, 행정안전부 게시글 130568의 수정 통계표.
URL = "https://www.mois.go.kr/cmm/fms/FileDown.do?atchFileId=FILE_00150089LuQaKAY&fileSn=4"
SHEET = "1-3. 유형 및 지역별(읍면동)"


def verify(layout=False):
    host = Publisher(urlsplit(URL).hostname)
    host.robots()
    if host.stop or not host.policy.can_fetch(URL, AGENT):
        raise ValueError(host.stop or "공식 통계표 자동 열람 제한")
    time.sleep(max(0, host.interval - (time.monotonic() - host.last)))
    with host.opener.open(Request(URL, headers={"User-Agent": AGENT}), timeout=45) as resp:
        data = resp.read(20_000_001)
    if len(data) > 20_000_000:
        raise ValueError("예상한 공개 통계표 크기를 초과했습니다")
    book = load_workbook(io.BytesIO(data), read_only=True, data_only=True)
    try:
        sheets = {s.title: [s.max_row, s.max_column] for s in book.worksheets}
        sha = hashlib.sha256(data).hexdigest()
        if sha != "e3c47486d49e2ca7e622fa85eed9a62fa3e12c2bb865aa707de588afb8a0a15f":
            raise ValueError("행정안전부 수정본과 해시가 다릅니다. 게시된 판본을 대조하세요.")
        result = {"url": URL, "bytes": len(data), "sha256": sha, "sheets": sheets}
        if layout:
            for title in (SHEET, "1-1. 유형 및 지역별(시.도)"):
                rows = book[title].iter_rows(min_row=1, max_row=15, max_col=24, values_only=True)
                result[title] = [list(row) for row in rows]
        return result
    finally:
        book.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--layout", action="store_true", help="집계표 표두와 행정구역 배치도 표시")
    print(json.dumps(verify(parser.parse_args().layout), ensure_ascii=False, default=str))
