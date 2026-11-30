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
        info = marker.find_previous(string=lambda value: value and value.strip().casefold() == "info")
        if info is None or info.find_next("a", href=re.compile(r"linkChangeForm\.php")) is not marker:
            raise ValueError(f"{key} 항목의 안내 표지 누락")

        def resource_link(tag):
            href = tag.get("href", "").strip()
            url = urljoin(SOURCE, href)
            if not href or href.startswith("#") or urlsplit(url).scheme not in ("https", "http"):
                return None
            title = text_of(tag)
            if not title or title.casefold() == "info" or "linkChangeForm.php" in url:
                return None
            return {"title": title, "url": url}

        primary = next(
            (v for a in info.find_all_previous("a", href=True) if (v := resource_link(a))),
            None,
        )
        if not primary or key in identifiers:
            raise ValueError(f"{key} 제목 누락 또는 출처 ID 중복")
        links = [primary]
        for anchor in info.find_all_next("a", href=True):
            if anchor is marker:
                break
            link = resource_link(anchor)
            if link:
                links.append(link)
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
