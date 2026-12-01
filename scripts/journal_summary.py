"""GitHub 실행 요약 및 Release 본문."""

import json
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from polihub.journals import CATALOG, INDEX, read_index
from polihub.journal_records import counted

state = read_index(INDEX)
run = state["runs"][-1]
counts = Counter(j["status"] for j in state["coverage"].values())
directory = json.loads((CATALOG / "collections.json").read_text())
records = directory["records"]
catalog = json.loads((CATALOG / "catalog.json").read_text())
korea_studies = [d for d in catalog["datasets"].values() if d.get("research_fields")]
file_count = sum(bool(catalog["releases"][d["default_release"]]["files"]) for d in korea_studies)
print(
    "[최신 HTML 다운로드](https://github.com/lecturewook/polisci-data-combine/releases/latest/download/PoliHub.html)"
    " · [R·Stata 실행 도구 ZIP](https://github.com/lecturewook/polisci-data-combine/releases/latest/download/PoliHub-source.zip)\n"
    "\n연구 작업공간에서 자료를 선택해 **일괄 수집·ZIP 받기**를 누르세요. "
    "연구 지표 메뉴에서 지표의 단위·분모와 원 제공처를 확인할 수 있습니다.\n"
)
print(
    f"한국 조사·통계 {len(korea_studies)}종 · 연구 분야 {len(catalog['korea_fields'])}개 · "
    f"크기와 해시를 확인한 원파일 {file_count}개 · 카탈로그 기준일 {catalog['as_of']}.\n"
)
print(
    f"PoliSciData 자료원 {len(records):,}개 · 대표 주소 {len({r['url'] for r in records}):,}개 · "
    f"원문 대조 {directory['checked']}. 원문 제목과 한국어 설명을 검색하고 CSV·JSON으로 내보낼 수 있습니다.\n"
)
print(
    f"저널 최초 수집 {state['start']} ~ {state['initial_end']} · 저널 최종 수집 {run['date']} (한국 시간)\n"
)
print(
    f"누적 발행 기록 {run['total']:,}건 · 신규 {run['added']:,} · 기존 보완 {run['updated']:,} · 중복 수신 {run['duplicates']:,}\n"
)
print(
    f"저널 수집 성공 {counts['success']}종 · 부분 성공 {counts['partial']}종 · 실패 {counts['failed']}종"
)
complete = sum(c["sources"]["Crossref"]["complete"] for c in state["coverage"].values())
print(
    f"\nCrossref 마지막 페이지와 수신 합계 확인 {complete}/{len(state['coverage'])}종"
)
if run["primary_incomplete"]:
    print("\n추가 확인이 필요한 저널 " + ", ".join(run["primary_incomplete"]))
rows = [a for a in state["articles"].values() if counted(a)]
eligible = sum(a.get("kind") != "notice" for a in rows)
print(f"\n방법론 집계 대상 {eligible:,}편 · 서평·정정 등 {len(rows) - eligible:,}건")
registry = json.loads((CATALOG / "journals.json").read_text())
new_ids = {j["id"] for j in registry["journals"] if j.get("introduced") == 7}
added_journals = [a for a in rows if a["journal"] in new_ids]
if added_journals:
    research = sum(a.get("kind") != "notice" for a in added_journals)
    print(
        f"\nv7에서 추가한 {len(new_ids)}종의 누적 발행 기록 {len(added_journals):,}건 · 방법 집계 대상 {research:,}편"
    )
print(
    f"\n같은 논문으로 연결한 원기록 {run.get('linked', 0)}건 · 기간 밖 원기록 {run.get('outside', 0)}건"
)
audit = run.get("package_audit", {})
if audit.get("matched"):
    print(
        f"\nHarvard Dataverse 서지에서 이번에 대조한 재현 패키지 {audit['matched']:,}건"
    )
if audit.get("error"):
    print("\nHarvard Dataverse 서지 확인 실패 · " + audit["error"])
abstracts = run.get("abstract_audit") or {}
if abstracts:
    monthly = sum(
        (entry.get("abstract_audit") or {}).get("after", 0)
        - (entry.get("abstract_audit") or {}).get("before", 0)
        for entry in state["runs"]
        if entry["date"][:7] == run["date"][:7]
    )
    print(
        f"\n방법 집계 대상 {abstracts['eligible']:,}편 중 초록 확인 {abstracts['after']:,}편 · "
        f"이번 실행에서 처음 확인 {abstracts['gained']:,}편 · 이달 보완 실행 후 확인 편수의 순증 {monthly:,}편"
    )
    if "reclassified" in abstracts:
        print(
            f"\n기존 발행 기록 중 방법 분모에서 제외한 서평·편집자료 등 {abstracts['reclassified']:,}건 · "
            f"초록 근거를 재검토해 미확인으로 전환한 논문 {abstracts.get('unconfirmed_after_review', 0):,}편"
        )
print(
    "\n출판사 목차 대조 범위와 저널·연도별 분모는 HTML의 저널별 확보 현황에서 확인할 수 있습니다."
)
