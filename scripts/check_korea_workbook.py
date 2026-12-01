"""행정안전부가 공개한 외국인주민 통계표의 판본과 표 구성을 확인한다."""

import hashlib
import io
import json
import time
from urllib.parse import urlsplit
from urllib.request import Request

from openpyxl import load_workbook
from polihub.journal_publisher import AGENT, Publisher

# 2025년 11월 1일 기준, 행정안전부 게시글 130568의 수정 통계표.
URL = "https://www.mois.go.kr/cmm/fms/FileDown.do?atchFileId=FILE_00150089LuQaKAY&fileSn=4"


def verify():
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
        if not sheets:
            raise ValueError("통계표 시트 누락")
        return {"url": URL, "bytes": len(data), "sha256": hashlib.sha256(data).hexdigest(), "sheets": sheets}
    finally:
        book.close()


if __name__ == "__main__":
    print(json.dumps(verify(), ensure_ascii=False))
