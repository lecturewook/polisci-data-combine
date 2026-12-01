"""Release에서 내려받은 독립 HTML을 데스크톱·모바일 Chrome에서 검사한다."""

import csv
import json
import re
import shutil
import sys
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

from playwright.sync_api import expect, sync_playwright


def check_korea(page):
    section = page.locator(".korea-directory")
    section.get_by_role("heading", name="한국 조사·통계").wait_for()
    cards = section.locator(".korea-card")
    total = cards.count()
    assert total >= 23

    def find(term):
        section.get_by_role("searchbox").fill(term)
        section.get_by_role("button", name="검색", exact=True).click()

    find("행정 패널")
    expect(cards).to_have_count(1)
    cards.get_by_role("button", name="공무원 패널조사", exact=True).click()
    modal = page.locator("#modal[open]")
    expect(modal).to_contain_text("1,500명")
    expect(modal).to_contain_text("패널 기초조사")
    assert "kor_codebook_20110198" in modal.get_by_role("link", name="제1차 코드북").get_attribute("href")
    modal.get_by_role("button", name="닫기").click()
    find("노동패널")
    expect(cards).to_have_count(1)
    expect(cards).to_contain_text("1–27차")
    find("이민자조사")
    expect(cards).to_have_count(1)
    expect(cards).to_contain_text("반복횡단면")
    assert "survId=1003792" in cards.get_by_role("link", name="제공처·신청 안내").get_attribute("href")
    section.get_by_role("link", name="조건 초기화").click()
    expect(cards).to_have_count(total)
    section.get_by_label("연구 분야").select_option("migration")
    section.get_by_label("조사 설계", exact=True).select_option("panel")
    expect(cards).to_have_count(1)
    expect(cards).to_contain_text("다문화청소년패널조사")
    section.get_by_role("link", name="조건 초기화").click()
    expect(cards).to_have_count(total)
    section.get_by_label("원자료 이용", exact=True).select_option("direct")
    for i in ("unhcr-population", "unhcr-asylum-applications", "mois-foreign-residents"):
        expect(section.locator(f'[data-study="{i}"]')).to_be_visible()
    workbook = section.locator('[data-study="mois-foreign-residents"]')
    workbook.get_by_role("button", name="원자료 다운로드").click()
    fallback = page.locator("#modal[open]").get_by_role("link", name="공식 배포파일 열기")
    assert fallback.get_attribute("href").startswith("https://www.mois.go.kr/cmm/fms/FileDown.do?")
    page.locator("#modal[open]").get_by_role("button", name="닫기").click()
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1")
    page.get_by_role("link", name="자료원 색인", exact=True).click()


def check_directory(page):
    index = page.locator(".directory")
    index.get_by_role("heading", name="정치학 자료원 색인").wait_for()
    total = int(re.search(r"(\d+)개 항목", index.locator("header").inner_text())[1])
    assert total > 300
    cards = index.locator(".dir-card")
    assert cards.count() == 20
    assert cards.first.get_by_role("link", name="@unitedstates Project, The").get_attribute("href") == "https://github.com/unitedstates"
    for fmt in ("CSV", "JSON"):
        with page.expect_download() as received:
            index.get_by_role("button", name="검색 결과 " + fmt).click()
        path = received.value.path()
        if fmt == "CSV":
            with path.open(encoding="utf-8-sig", newline="") as source:
                exported = list(csv.DictReader(source))
            assert exported[0]["원문 제목"] == "@unitedstates Project, The"
            assert exported[0]["한국어 설명"]
        else:
            exported = json.loads(path.read_text())["records"]
        assert len(exported) == total
    index.get_by_role("link", name="다음", exact=True).click()
    expect(index.locator(".dir-pager")).to_contain_text("21–40")
    index.get_by_role("link", name="이전", exact=True).click()
    expect(index.locator(".dir-pager")).to_contain_text("1–20")
    cards.first.get_by_role("button", name=re.compile("미국 연방의회 의원 명부")).click()
    modal = page.locator("#modal[open]")
    assert "CC0" in modal.inner_text()
    modal.get_by_role("button", name="닫기").click()
    index.get_by_label("연구 주제").select_option("evaluation")
    expect(index.locator(".dir-results-head h2")).not_to_contain_text(str(total))
    index.get_by_label("관심 지역").select_option("korea")
    expect(cards).to_have_count(1)
    expect(cards.first).to_contain_text("Oxford COVID-19 Gov't Response Tracker")
    expect(cards.first.get_by_role("button", name="원자료 다운로드")).to_be_visible()
    index.get_by_role("link", name="조건 초기화").click()
    expect(index.locator(".dir-results-head h2")).to_contain_text(str(total))
    box = index.get_by_role("searchbox", name="자료원 검색")
    box.fill("난민")
    box.press("Enter")
    expect(index.get_by_role("link", name="Refugee Resettlement Data")).to_be_visible()
    with page.expect_download() as received:
        index.get_by_role("button", name="검색 결과 JSON").click()
    records = json.loads(received.value.path().read_text())["records"]
    assert 0 < len(records) < total
    assert any(r["title"] == "Refugee Resettlement Data" for r in records)
    page.get_by_role("link", name="자료 탐색", exact=True).click()
    page.get_by_role("textbox", name="연구질문 또는 자료명").fill("Zenodo")
    page.locator("#search-form").get_by_role("button", name="검색", exact=True).click()
    page.get_by_role("link", name=re.compile("같은 검색어로 자료원 색인")).click()
    expect(cards).to_have_count(1)
    original = cards.first.get_by_role("link", name="Zenobo - Open Access Data Repository")
    assert "zenodo.org" in original.get_attribute("href")
    with page.expect_popup() as popup:
        original.click()
    popup.value.close()
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1")
    page.get_by_role("link", name="저널·방법론", exact=True).click()


def check(browser, url, mobile):
    context = browser.new_context(
        viewport={"width": 390 if mobile else 1260, "height": 844},
        is_mobile=mobile,
        has_touch=mobile,
    )
    page = context.new_page()
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    # Only the original document can be loaded. All UI assets and journal data must be embedded.
    context.route("https://**/*", lambda route: route.abort())
    page.goto(url)
    context.set_offline(True)
    check_korea(page)
    check_directory(page)
    page.get_by_role("heading", name="저널·방법론 색인").wait_for()
    legend = page.get_by_label("방법별 막대 범례")
    assert "초록색 위 막대 · 적용 확인" in legend.inner_text()
    assert "황토색 아래 막대 · 단서만 발견" in legend.inner_text()
    assert page.evaluate("""() => ['.applied', '.clue'].every((selector, i) =>
      getComputedStyle(document.querySelector('.jlegend ' + selector)).backgroundColor ===
      getComputedStyle(document.querySelectorAll('.jtracks i')[i]).backgroundColor)""")
    page.locator('[data-jfilter="abstract"]').select_option("yes")
    page.get_by_role("searchbox", name="논문 검색").fill("10.1086/730737")
    page.locator("#journal-search").get_by_role(
        "button", name="검색", exact=True
    ).click()
    page.locator("#jpapers .jlink").click()
    check_modal = page.locator("#modal[open]")
    assert (
        check_modal.get_by_role("link", name="공식 저널에서 초록 보기").get_attribute(
            "href"
        )
        == "https://www.journals.uchicago.edu/doi/10.1086/730737"
    )
    assert "XLM-RoBERTa" in check_modal.inner_text()
    scholar = urlsplit(
        check_modal.get_by_role(
            "link", name="Google Scholar에서 제목 검색"
        ).get_attribute("href")
    )
    assert (
        scholar.hostname == "scholar.google.com"
        and "BERT, RoBERTa, or DeBERTa?" in parse_qs(scholar.query)["q"][0]
    )
    check_modal.get_by_role("button", name="닫기").click()
    page.locator('[data-jfilter="abstract"]').select_option("unavailable")
    page.get_by_role("searchbox", name="논문 검색").fill("10.1017/s0305741025101768")
    page.locator("#journal-search").get_by_role(
        "button", name="검색", exact=True
    ).click()
    page.locator("#jpapers .jlink").click()
    assert (
        "출판사가 별도 초록을 제공하지 않는다고 표시했습니다."
        in check_modal.inner_text()
    )
    assert "편집자료 · 방법 집계 제외" in check_modal.inner_text()
    check_modal.get_by_role("button", name="닫기").click()
    page.locator('[data-jour="reset"]').click()
    page.locator('[data-jour="directory"]').click()
    registry = json.loads(
        (Path(__file__).resolve().parents[1] / "catalog/journals.json").read_text()
    )
    cards = page.locator("#jdir-list section > details")
    assert cards.count() == len(registry["journals"])
    page.locator("#jdir-q").fill("APSR")
    journal = page.locator("#jdir-list section > details").filter(
        has=page.locator("summary", has_text="American Political Science Review")
    )
    journal.locator(":scope > summary").click()
    table = journal.locator("table")
    table.locator(
        "thead th", has_text="방법 집계 대상의 초록 확인 / 대상 논문"
    ).wait_for(state="visible")
    assert "0003-0554" in journal.inner_text()
    assert any(
        re.search(r"\d+\s*/\s*[\d,]+\s*\([\d.]+%\)", value)
        for value in table.locator("tbody tr td:last-child").all_text_contents()
    )
    page.locator('#jdir-list [data-jour="journal"]').click()
    assert page.locator('[data-jfilter="journal"]').input_value() == "apsr"
    page.locator('[data-jour="reset"]').click()
    interests = page.get_by_label("관심사별 저널")
    interests.select_option("original")
    assert page.locator('[data-jfilter="journal"] option').count() == 52
    interests.select_option("v7")
    page.get_by_role("button", name="선택한 저널과 선정 근거 보기").click()
    assert cards.count() == len(
        [j for j in registry["journals"] if j.get("introduced") == 7]
    )
    page.locator("#jdir-q").fill("Journal of Population Economics")
    assert cards.count() == 1
    cards.locator(":scope > summary").click()
    assert "50종 중 7위" in cards.inner_text()
    assert (
        cards.get_by_role("link", name="선정 근거").get_attribute("href")
        == "https://glabor.org/general-rankings/"
    )
    interests.select_option("eastasia")
    options = page.locator('[data-jfilter="journal"] option')
    assert options.filter(has_text="Journal of East Asian Studies").count() == 1
    assert options.filter(has_text="American Political Science Review").count() == 0
    interests.select_option("korea")
    assert options.filter(has_text="The China Quarterly").count() == 0
    assert options.filter(has_text="한국인구학").count() == 1
    page.get_by_label("저널", exact=True).select_option("kpsr")
    page.get_by_role("searchbox", name="논문 검색").fill(
        "Revisiting the Ideological Foundations"
    )
    page.locator("#journal-search").get_by_role(
        "button", name="검색", exact=True
    ).click()
    page.locator("#jpapers .jlink").click()
    assert "교차지연 패널 모형" in check_modal.inner_text()
    assert "10.18854/kpsr.2026.60.3.003" in check_modal.inner_text()
    assert "ART003386437" in check_modal.get_by_role(
        "link", name="한국학술지인용색인(KCI)에서 초록 보기"
    ).get_attribute("href")
    check_modal.get_by_role("button", name="닫기").click()
    page.locator('[data-jour="reset"]').click()
    for method in ["exp", "surveyexp", "conjoint"]:
        page.locator(f'[data-jour="method"][data-value="{method}"]').click()
    page.locator('[data-jour="list"]').click()
    page.get_by_role("searchbox", name="논문 검색").fill("Eady")
    page.locator("#journal-search").get_by_role(
        "button", name="검색", exact=True
    ).click()
    page.locator("#jpapers").get_by_role(
        "button", name=re.compile("Gendered Perceptions")
    ).click()
    modal = page.locator("#modal[open]")
    assert "본문·코드 직접 확인" in modal.inner_text()
    assert "Average Marginal Component Effects" in modal.inner_text()
    origin = modal.get_by_role("link", name="논문 원문·출판사")
    assert urlsplit(origin.get_attribute("href")).hostname in {
        "doi.org",
        "www.cambridge.org",
        "cambridge.org",
        "dx.doi.org",
    }
    assert modal.locator('a[href*="B3UBXR" i]').count() >= 1
    with page.expect_popup() as popup:
        origin.click()
    popup.value.close()
    modal.get_by_role("button", name="닫기").click()
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1")
    page.get_by_role("link", name="자료 탐색", exact=True).click()
    page.get_by_role("heading", name="연구분야로 탐색").wait_for()
    assert not errors, errors
    context.close()


if __name__ == "__main__":
    source = sys.argv[1]
    url = (
        source
        if source.startswith("http://127.0.0.1:")
        else Path(source).resolve().as_uri()
    )
    with sync_playwright() as driver:
        browser = driver.chromium.launch(
            executable_path=shutil.which("google-chrome") or shutil.which("chromium"),
            args=["--no-sandbox"],
        )
        for mobile in (False, True):
            check(browser, url, mobile)
            print(
                f"{'모바일' if mobile else '데스크톱'} Chrome에서 한국 조사·통계 검색·설계·원자료와 설문지, 자료원 CSV/JSON, 저널·초록·범례·방법 그래프·원문 확인",
                flush=True,
            )
        browser.close()
