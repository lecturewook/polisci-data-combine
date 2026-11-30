"""목록에 실린 HTTP 주소의 응답을 소량 읽어 확인한다. 원자료는 저장하지 않는다."""

import argparse
import json
import time
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from http.client import HTTPException
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import urljoin, urlsplit
from urllib.request import Request, build_opener, urlopen
from zoneinfo import ZoneInfo

from protego import Protego
from polihub.journal_publisher import AGENT, NoRedirect


def web_url(url):
    p = urlsplit(url)
    return p.scheme in ("http", "https") and bool(p.hostname) and not (p.username or p.password)


def inspect_host(pair):
    origin, urls = pair
    opener = build_opener(NoRedirect())
    interval, last = 0.5, 0
    reason = ""
    try:
        with urlopen(Request(origin + "/robots.txt", headers={"User-Agent": AGENT}), timeout=7) as r:
            policy_text = r.read(512_000).decode("utf-8", "replace")
            if "<html" in policy_text[:400].lower():
                reason = "policy_unknown"
    except HTTPError as exc:
        policy_text = ""
        if exc.code not in (404, 410):
            reason = "restricted" if exc.code in (401, 403, 429, 451) else "policy_unknown"
    except (OSError, HTTPException, ValueError):
        policy_text, reason = "", "policy_unknown"
    rules = Protego.parse(policy_text)
    rate = rules.request_rate(AGENT)
    interval = max(interval, rules.crawl_delay(AGENT) or 0, rate.seconds / rate.requests if rate and rate.requests else 0)
    if interval > 30:
        reason = "policy_wait"
    output = {}
    for url in urls:
        if reason or not rules.can_fetch(url, AGENT):
            output[url] = {"status": reason or "robots"}
            continue
        time.sleep(max(0, interval - (time.monotonic() - last)))
        last = time.monotonic()
        try:
            with opener.open(Request(url, headers={"User-Agent": AGENT}), timeout=8) as r:
                r.read(256)
                output[url] = {"status": "ok", "code": r.status}
        except HTTPError as exc:
            code = exc.code
            if code in (301, 302, 303, 307, 308) and exc.headers.get("Location"):
                dest = urljoin(url, exc.headers["Location"])
                output[url] = {"status": "redirect", "code": code}
                if web_url(dest):
                    output[url]["to"] = dest
            elif code in (401, 403, 429, 451):
                output[url] = {"status": "restricted", "code": code}
                if code == 429:
                    reason = "restricted"
            else:
                output[url] = {"status": "missing" if code in (404, 410) else "error", "code": code}
        except (OSError, HTTPException, ValueError):
            output[url] = {"status": "error"}
    return output


def check(records):
    urls = {u for r in records for u in [r["url"], *(x["url"] for x in r["links"])]}
    groups = defaultdict(list)
    for url in sorted(urls):
        if not web_url(url):
            raise ValueError("지원하지 않는 자료 링크")
        p = urlsplit(url)
        groups[f"{p.scheme}://{p.netloc}"].append(url)
    results = {}
    with ThreadPoolExecutor(max_workers=12) as pool:
        for batch in pool.map(inspect_host, groups.items()):
            results.update(batch)
    return {"checked": datetime.now(ZoneInfo("Asia/Seoul")).date().isoformat(), "urls": results}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inventory", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    opts = parser.parse_args()
    result = check(json.loads(opts.inventory.read_text())["records"])
    opts.out.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n")
