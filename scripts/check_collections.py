"""PoliSciData 공개 목록의 원표제·링크를 읽고 저장된 색인과 대조한다."""

import argparse
import hashlib
import json
import re
from datetime import datetime
from pathlib import Path
from urllib.parse import parse_qs, urljoin, urlsplit
from urllib.request import Request, urlopen
from zoneinfo import ZoneInfo

from bs4 import BeautifulSoup
from polihub.journal_publisher import AGENT, Publisher

SOURCE = "https://www.poliscidata.com/pages/statisticalDataCollections.php"


def text_of(tag):
    return " ".join(tag.get_text().split())


def extract(html):
    soup = BeautifulSoup(html, "html.parser")
    records = []
    identifiers = set()
    for marker in soup.select('a[href*="linkChangeForm.php"]'):
        key = parse_qs(urlsplit(marker["href"]).query).get("ID_KEY", [""])[0]
        if not key.isdecimal():
            continue
        for parent in marker.parents:
            if len(parent.select('a[href*="linkChangeForm.php"]')) > 1:
                raise ValueError(f"{key} 항목의 제목과 안내를 분리할 수 없습니다")
            if parent.find(string=lambda s: s and s.strip().casefold() == "info"):
                break
        else:
            raise ValueError(f"{key} 항목의 범위를 식별할 수 없습니다")
        links = []
        for tag in parent.select("a[href]"):
            href = tag["href"].strip()
            url = urljoin(SOURCE, href)
            if not href or href.startswith("#") or urlsplit(url).scheme not in ("https", "http"):
                continue
            if "linkChangeForm.php" in url or not text_of(tag):
                continue
            links.append({"title": text_of(tag), "url": url})
        if not links or key in identifiers:
            raise ValueError(f"{key} 제목 누락 또는 출처 ID 중복")
        identifiers.add(key)
        records.append(dict(id=key, **links[0], links=links[1:]))
    if not records:
        raise ValueError("자료 목록을 찾지 못했습니다")
    return records


def fetch_source():
    host = Publisher(urlsplit(SOURCE).hostname)
    host.robots()
    if host.stop or not host.policy.can_fetch(SOURCE, AGENT):
        raise ValueError(host.stop or "목록 자동 조회가 허용되지 않습니다")
    with urlopen(Request(SOURCE, headers={"User-Agent": AGENT}), timeout=25) as resp:
        data = resp.read(4_000_001)
        if len(data) > 4_000_000 or resp.headers.get_content_type() != "text/html":
            raise ValueError("목록 HTML 응답을 확인할 수 없습니다")
        return data, data.decode(resp.headers.get_content_charset() or "utf-8")


def inventory():
    raw, html = fetch_source()
    return dict(
        source=SOURCE,
        checked=datetime.now(ZoneInfo("Asia/Seoul")).date().isoformat(),
        sha256=hashlib.sha256(raw).hexdigest(),
        records=extract(html),
    )


def compare(current, curated):
    original = {r["id"]: (r["title"], r["url"], r["links"]) for r in current}
    snapshot = {r["id"]: (r["title"], r["url"], r["links"]) for r in curated}
    if len(snapshot) != len(curated) or snapshot != original:
        differences = sorted(k for k in original.keys() | snapshot.keys() if original.get(k) != snapshot.get(k))
        raise ValueError("원문과 다른 항목 ID " + ", ".join(differences))
    return len(original)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--compare", type=Path)
    args = parser.parse_args()
    payload = inventory()
    args.out.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("원문 자료 목록", len(payload["records"]), "건")
    if args.compare:
        compare(payload["records"], json.loads(args.compare.read_text())["records"])
