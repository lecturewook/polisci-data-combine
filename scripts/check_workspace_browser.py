"""독립 HTML에서 실제 ZIP을 받아 원파일·명세·외부 링크·오류 보존을 검사한다."""
import argparse
import hashlib
import io
import json
import shutil
import zipfile
from pathlib import Path

from playwright.sync_api import expect, sync_playwright

ROOT = Path(__file__).resolve().parents[1]
CAT = json.loads((ROOT / "catalog/catalog.json").read_text(encoding="utf-8"))
PIN = CAT["files"][CAT["releases"]["pop-candidates-release"]["files"][0]]


def saved_zip(page):
    with page.expect_download(timeout=110000) as download:
        page.get_by_role("button", name="일괄 수집·ZIP 받기").click()
    assert download.value.suggested_filename == "PoliHub-study.zip"
    return download.value.path().read_bytes()


def check(browser, target, mobile, fixture, output):
    context = browser.new_context(viewport={"width": 390 if mobile else 1260, "height": 850},
                                  is_mobile=mobile, has_touch=mobile)
    page = context.new_page()
    errors = []
    page.on("pageerror", lambda exc: errors.append(str(exc)))
    if fixture:
        context.route(PIN["url"], lambda route: route.fulfill(path=fixture,
                      content_type="text/csv", headers={"Access-Control-Allow-Origin":"*"}))
    page.goto(target + "#work")
    expect(page.get_by_role("button", name="일괄 수집·ZIP 받기")).to_be_disabled()
    page.get_by_role("button", name="한국 총선 후보자 자료로 시작").click()
    first = saved_zip(page)
    with zipfile.ZipFile(io.BytesIO(first)) as received:
        entry = json.loads(received.read("browser_files.json"))["items"]["pop-candidates"]
        data = received.read(entry["path"])
        assert len(data) == PIN["bytes"] and hashlib.sha256(data).hexdigest() == PIN["sha256"]
        assert entry["origin"] == "provider" and entry["official_url"] == PIN["url"]
        assert json.loads(received.read("study.json"))["datasets"][0]["version"] == entry["version"]
        assert received.testzip() is None
    if output and not mobile:
        output.write_bytes(first)
    view = page.locator(".browser-results")
    preview = view.locator("details").first
    preview.locator("summary").click()
    expect(preview).to_have_attribute("open", "")
    first_column = preview.locator('thead th[scope="col"]').first
    expect(first_column).to_be_visible()
    expect(first_column).to_have_text("candidacy_id")
    page.get_by_text("Codex CLI에 말로 부탁하기", exact=True).click()
    assert "studies/my/study.json" in page.get_by_label("복사할 Codex 요청문").input_value()
    page.locator("#engine").select_option("stata")
    assert "Stata" in page.get_by_label("복사할 Codex 요청문").input_value()
    page.locator("#engine").select_option("r")

    page.get_by_role("link", name="한국 조사·통계", exact=True).click()
    page.locator('[data-study="klips"] [data-action="pick"]').click()
    page.locator('[data-study="unhcr-population"] [data-action="pick"]').click()
    pin2 = CAT["files"]["unhcr-population-rda"]
    context.route(pin2["url"], lambda route: route.fulfill(status=503, headers={"Access-Control-Allow-Origin":"*"}))
    page.get_by_role("link", name="연구 작업공간", exact=True).click()
    with zipfile.ZipFile(io.BytesIO(saved_zip(page))) as archive:
        receipt = json.loads(archive.read("browser_files.json"))
        assert list(receipt["items"]) == ["pop-candidates"]
        assert {x["id"] for x in receipt["results"] if x["status"] == "대기"} == {"klips","unhcr-population"}
        assert any(x["source"] == pin2["url"] for x in receipt["results"])
    page.locator("#upload-details summary").click()
    page.locator("#upload-id").select_option("klips")
    page.locator("#upload-version").fill("시험 본인 파일")
    example = '개인,응답\r\n1,"예, 아니요"\r\n2,"첫줄\n다음줄"\r\n'.encode("utf-8-sig")
    page.locator("#upload").set_input_files({"name":"사용자.csv","mimeType":"text/csv","buffer":example})
    page.get_by_role("button", name="파일 등록", exact=True).click()
    expect(view).to_contain_text("내 파일 등록")
    with zipfile.ZipFile(io.BytesIO(saved_zip(page))) as archive:
        receipt = json.loads(archive.read("browser_files.json"))
        entry = receipt["items"]["klips"]
        assert archive.read(entry["path"]) == example
        assert entry["origin"] == "local"
        spec = json.loads(archive.read("study.json"))
        assert next(x for x in spec["datasets"] if x["id"]=="klips")["version"] == "시험 본인 파일"

    page.get_by_role("link", name="연구 지표", exact=True).click()
    expect(page.locator(".indicator-page .dir-card")).to_have_count(12)
    page.get_by_label("지표 분야").select_option("선거·대표성")
    expect(page.locator(".indicator-page .dir-card")).to_have_count(4)
    page.get_by_role("button", name=CAT["datasets"]["anes"]["name"], exact=True).click()
    expect(page.locator("#modal[open]")).to_contain_text(CAT["datasets"]["anes"]["name"])
    page.locator("#modal[open]").get_by_role("button", name="닫기").click()
    page.locator(".updates summary").click()
    expect(page.locator(".updates")).to_contain_text("09:20")
    assert page.get_by_role("link", name="최근 예약 실행").get_attribute("href").startswith("https://github.com/lecturewook/polisci-data-combine/actions/runs/")
    assert page.get_by_role("link", name="최신 HTML 다운로드", exact=False).first.get_attribute("href").endswith("/releases/latest/download/PoliHub.html")
    def next_month(now):
        return page.evaluate("(s) => nextMonthly(new Date(s))", now)
    assert next_month("2026-12-01T00:19:59Z") == "2026-12-01 09:20"
    assert next_month("2026-12-01T00:20:00Z") == "2027-01-01 09:20"
    context.route("https://raw.githubusercontent.com/lecturewook/polisci-data-combine/main/catalog/site-version",
                  lambda r: r.fulfill(body="999", headers={"Access-Control-Allow-Origin":"*"}))
    context.route("**/main/catalog/update-status.json", lambda r: r.fulfill(json={"latest_collection":{"run_url":"new"}, "series":{}},
                  headers={"Access-Control-Allow-Origin":"*"}))
    page.get_by_role("button", name="이 파일의 최신 여부 확인").click()
    expect(page.locator("#update-check")).to_contain_text("저장소에 새 기록")
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1")
    assert not errors, errors
    print(("모바일" if mobile else "데스크톱"), "Chrome · 후보자 CSV", len(data),
          "바이트 SHA-256 일치 · 부분 실패·수동 등록·ZIP·지표·월간 상태 확인", flush=True)
    context.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("html")
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--public-file", action="store_true", help="브라우저가 실제 GitHub 배포처에서 원자료를 받는다")
    mode.add_argument("--fixture", type=Path, help="기관 원파일의 고정 해시를 확인한 로컬 사본")
    parser.add_argument("--save-zip", type=Path)
    args = parser.parse_args()
    if args.fixture:
        args.fixture = args.fixture.resolve()
        assert hashlib.sha256(args.fixture.read_bytes()).hexdigest() == PIN["sha256"]
    target = args.html if args.html.startswith("http://127.0.0.1:") else Path(args.html).resolve().as_uri()
    with sync_playwright() as driver:
        chrome = driver.chromium.launch(executable_path=shutil.which("google-chrome") or shutil.which("chromium"),
                                        args=["--no-sandbox"])
        for mobile in (False, True):
            check(chrome, target, mobile, args.fixture, args.save_zip)
        chrome.close()
