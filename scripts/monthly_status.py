"""저널 실행 영수증과 한국 월간 공공통계 두 종의 공식 판본 기록."""
import argparse
import gzip
import json
import re
from collections import Counter
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

from polihub.journal_sources import fetch

ROOT = Path(__file__).resolve().parents[1] / "catalog"
SEOUL = timezone(timedelta(hours=9))
SERIES = {"resident-change": "3033254", "registered-foreigners": "15100018"}


def journal_record(state, event, url, started):
    run = state["runs"][-1]
    counts = Counter(j["status"] for j in state["coverage"].values())
    return {**{k: run[k] for k in ("date", "added", "updated", "total")}, "coverage": dict(counts),
            "event": event, "run_url": url, "started_at": started}


def check_series(prior, identifier, today, get=fetch):
    url = f"https://www.data.go.kr/catalog/{identifier}/fileData.json"
    result = {**prior, "source": url, "checked": today, "versions": list(prior.get("versions", []))}
    try:
        data = get(url)
        if str(data["identifier"]) != identifier or data["@type"] != "Dataset":
            raise ValueError("요청한 자료와 메타데이터 식별자가 다릅니다.")
        match = re.search(r"_(\d{8})$", data["alternateName"])
        if not match:
            raise ValueError("공식 판본명에서 기준일을 확인할 수 없습니다.")
        reference = datetime.strptime(match[1], "%Y%m%d").date().isoformat()
        row = {"reference_date": reference, "modified": date.fromisoformat(data["dateModified"]).isoformat(),
               "name": data["alternateName"]}
        if row not in result["versions"]:
            result["versions"].append(row)
        result["versions"].sort(key=lambda x: (x["reference_date"], x["modified"]))
        result.update(last_success=today, status="확인", error=None)
    except Exception as error:
        result.update(status="재확인 필요", error=str(error)[:220])
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--event", choices=("schedule", "workflow_dispatch", "push"))
    parser.add_argument("--run-url")
    parser.add_argument("--started-at")
    parser.add_argument("--check-series", action="store_true")
    args = parser.parse_args()
    path = ROOT / "update-status.json"
    record = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    if args.event:
        if not args.run_url or not args.started_at:
            parser.error("실행 링크와 실제 시작 시각이 필요합니다")
        with gzip.open(ROOT / "journal-index.json.gz", "rt", encoding="utf-8") as stream:
            entry = journal_record(json.load(stream), args.event, args.run_url, args.started_at)
        record["latest_collection"] = entry
        if args.event == "schedule":
            record["latest_schedule"] = entry
    if args.check_series:
        today = datetime.now(SEOUL).date().isoformat()
        series = record.setdefault("series", {})
        for dataset, number in SERIES.items():
            series[dataset] = check_series(series.get(dataset, {}), number, today)
            result = series[dataset]
            print(dataset, result["status"], result.get("error") or result["versions"][-1]["reference_date"])
    temp = path.with_suffix(".tmp")
    temp.write_text(json.dumps(record, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    temp.replace(path)


if __name__ == "__main__":
    main()
