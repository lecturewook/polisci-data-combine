# PoliHub · 정치학 비교연구 데이터 허브

**[최신 PoliHub HTML 다운로드](https://github.com/lecturewook/polisci-data-combine/releases/latest/download/PoliHub.html)** · [R·Stata 실행 도구 ZIP](https://github.com/lecturewook/polisci-data-combine/releases/latest/download/PoliHub-source.zip) · [최신 Release](https://github.com/lecturewook/polisci-data-combine/releases/latest) · [이전 버전 전체](https://github.com/lecturewook/polisci-data-combine/releases)

한국과 동아시아를 중심으로 선거, 정치태도, 의회, 행정, 정책, 민주주의 자료를 찾고 연구별로 수집하는 도구다. 화면과 Python CLI가 같은 카탈로그를 읽는다. 원자료 카탈로그는 2026년 12월 1일, PoliSciData 자료원 목록은 2026년 11월 30일에 확인했다. 69개 저널의 논문·방법론 색인에는 별도로 수집 기간과 갱신일을 표시한다.

## 처음 사용하기

1. 위의 **최신 PoliHub HTML**을 받아 브라우저로 연다. **연구 작업공간 → 한국 총선 후보자 자료로 시작**을 누른다. 다른 자료는 자료 탐색이나 한국 조사·통계에서 **선택**을 누르면 함께 모을 수 있다.
2. **일괄 수집·ZIP 받기**를 누른다. 연구질문은 비워도 된다. 제공처에서 받은 공개 파일의 크기와 SHA-256을 대조한 뒤 한 ZIP에 담는다. 창에서 CSV·TSV의 첫 행과 열을 미리 볼 수 있다.
3. 다운로드한 `PoliHub-study.zip`의 압축을 풀면 `inputs/자료ID/source.csv` 같은 원자료가 보인다. `study.json`은 선택한 자료와 연구 설정이고, `browser_files.json`에는 성공·대기, 버전·출처·파일 지문이 있다.
4. 등록·신청 자료는 제공기관에서 받은 뒤 작업공간의 **내 파일 가져오기**를 펼친다. 자료명과 실제 차수·파일을 선택해 **파일 등록 → 일괄 수집·ZIP 받기**를 누른다. 브라우저가 외부 파일 읽기를 제한하면 수집 결과에 표시된 **공식 원파일**을 받아 같은 방법으로 등록하면 된다. 입력한 파일은 해당 탭에서 처리하며 탭을 닫기 전에 ZIP을 저장한다.

### R 또는 Stata로 가져오기

실행 도구 ZIP을 풀면 `run_study.py`가 들어 있는 `PoliHub` 폴더가 생긴다. 그 안에 `studies/my`를 만들고 **연구 ZIP의 내용 전체**를 푼다. 파일 배치는 다음과 같다.

```text
PoliHub/
  run_study.py
  studies/my/
    study.json
    browser_files.json
    inputs/
```

Python 3.11–3.13과 선택한 통계 프로그램을 설치한다. R을 처음 설치했다면 R 콘솔에서 `install.packages(c("readr", "haven"))`을 한 번 실행한다. Stata는 사용권이 있는 설치본을 사용한다. [Python 다운로드](https://www.python.org/downloads/) · [R 다운로드](https://cran.r-project.org/)

`PoliHub` 폴더에서 터미널을 연다. Windows 탐색기는 폴더 주소창에 `powershell`을 입력하고 Enter를 누른다. macOS Finder에서는 폴더의 서비스 메뉴에서 ‘폴더에서 새로운 터미널 열기’를 선택한다. **아래에서 자신의 운영체제에 해당하는 한 줄**을 실행한다.

| 환경 | 입력할 명령 |
| --- | --- |
| Windows, Python 3.12 | `py -3.12 run_study.py` |
| macOS·Linux | `python3 run_study.py` |

첫 실행은 이 폴더 전용 Python 환경과 패키지를 준비한다. 프로그램은 ZIP 속 원파일의 해시를 다시 대조한 뒤 엔진으로 읽고 `studies/my/outputs/report_ko.md`에 자료별 결과를 남긴다. 연구질문이나 실행할 분석계획이 비어 있으면 수집·점검·가져오기까지 진행한다. 다른 연구 폴더는 `--spec 폴더/study.json`으로 지정한다. 로컬 웹 작업공간은 같은 명령 뒤에 `--serve`를 붙여 실행하고 브라우저에서 `http://127.0.0.1:8765/#work`를 연다. R이나 Stata를 별도 위치에 설치했다면 `POLIHUB_RSCRIPT` 또는 `POLIHUB_STATA`로 실행파일을 지정할 수 있다.

### Codex CLI로 부탁하기

Codex CLI는 터미널에 자연어로 작업을 부탁하는 도구다. 공식 설치 안내에서 운영체제를 선택해 설치하고, 위와 같은 `PoliHub` 폴더에서 `codex`를 입력한다. 첫 실행의 로그인 절차를 마친 뒤 아래 문장을 Codex 입력창에 붙여넣는다. 화면의 **Codex CLI에 말로 부탁하기 → 요청문 복사**를 누르면 선택한 통계 프로그램에 맞는 문장을 복사할 수 있다. [Codex CLI 공식 설치·첫 실행](https://developers.openai.com/codex/cli/)

> studies/my/study.json과 함께 받은 inputs 폴더를 사용해 주세요. R 설치 상태를 확인하고 python run_study.py로 수집·가져오기를 실행하세요. 성공한 자료와 신청 대기 자료를 구분하고, 한국어 보고서가 어디에 있는지 알려 주세요.

### 매달 최신판 받기

저널 누적 수집 예약은 서울 시간 매월 1일 09:20이다. 2026년 12월 예약 작업의 수집 러너는 12월 2일 01:05에 시작했다. 69개 저널에서 발행 기록 256건을 추가하고 2,345건을 보완해 누적 29,704건이 됐다. 예약 실행의 실제 지연 원인은 GitHub 로그에서 특정할 수 없다. [12월 예약 실행](https://github.com/lecturewook/polisci-data-combine/actions/runs/46687013367)

컴퓨터에 저장한 HTML과 실행별 Release 링크는 당시 판본을 보존한다. 맨 위의 **최신 HTML 다운로드** 주소는 버전 번호와 무관하게 가장 최근 배포 파일을 가리킨다. HTML 상단의 저널 수집일을 누르면 최근 예약 실행, 신규·보완 건수, 다음 예약 시각을 볼 수 있다. **이 파일의 최신 여부 확인**은 인터넷에 연결해 저장소 기록과 비교한다.

행정동별 주민등록 인구증감과 월별 등록외국인 현황도 월간 작업에서 제공처의 판본명·기준일·수정일을 대조한다. 새로 확인한 판본은 누적하고, 조회 실패 시 이전 확인판과 실패 상태를 함께 표시한다. 패널조사의 원파일·코드북은 기관의 공개 일정에 따라 검토한 배포판을 안내한다. [자동 수집 이력](catalog/update-status.json)

### 연구 지표

**연구 지표** 메뉴는 인구·이민, 선거·대표성, 고용·복지·정책의 지표 12개를 단위·분모·원 제공처와 함께 소개한다. 지역 외국인주민 비율과 유권자 투표율, 의회 대표성과 행정부 권력 접근처럼 서로 다른 모집단·개념을 구분할 수 있다. 정책평가에 함께 쓸 시행일·경계 변경·조사 가중치도 설명한다. [지표 원문과 출처](catalog/indicators.json)

## 자료를 찾고 연구로 가져오기

```bash
python -m polihub search "한국 총선 후보와 당선" --limit 3
python -m polihub show ert
python -m polihub variables 민주주의
python -m polihub access kgss
python -m polihub plan --ids pop-candidates ert kgss --spec studies/my/study.json
python -m polihub pipeline --spec studies/my/study.json --engine r
python -m polihub status --spec studies/my/study.json
```

`plan --question "연구질문" --spec studies/my/study.json`은 일치하는 개념과 자료명을 기준으로 최대 세 자료를 선택한다. 자료 선택 근거는 `search`에서 확인한다. 연구명세의 모집단·추정대상·모형은 연구자가 채운다. 연구질문이나 추정계획이 비어 있으면 파일 수집·가져오기·검증까지 진행한다. `examples/study.json`은 공개파일 여덟 개와 대기 사례 두 개가 들어 있는 수집 예시다. 각 연구는 개별 폴더에 둔다.

| CLI 명령 | 실행 내용 |
|---|---|
| `doctor [--spec …] [--context local\|remote\|cloud]` | OS, 엔진·패키지 버전, Stata 배치, 네트워크, 저장공간·쓰기와 인증 변수 존재 점검 |
| `acquire --spec …` | 배포판별 수집·SHA-256 검증·캐시·ZIP 해제·데이터 읽기 |
| `register --spec … --id … --version … --file …` | 이용권한이 있는 파일을 연구의 실제 배포판으로 등록 |
| `validate --spec …` | 변수·키·표본·가중치·국가·결합 점검, 변수사전과 비교 보고서 생성 |
| `prepare --spec … --engine r` | R 가져오기 실행 및 관측·열 수 대조. Stata는 `--engine stata` |
| `run --spec … --engine r` | 검증, 가져오기 및 사전 명세의 추정·민감도·원문 대조 |
| `pipeline --spec …` | 수집부터 실행까지 한 번에 처리 |
| `verify --spec …` | 실행 전 명세·현재 파일·결과표의 해시를 확인하고 원문 수치 재대조 |
| `status --spec …` | 자료별 수집·점검·엔진 상태, 모델 결과와 산출물 경로 조회 |

`--scripts-only`는 prepare·run·pipeline에서 엔진을 실행하지 않고 스크립트를 생성한다. CLI 출력은 JSON이다. 오류 종료코드 1은 요청·명세 오류, 2는 처리한 항목 중 실패 또는 차단을 뜻한다. 신청 대기와 엔진 부재는 JSON에서 각각 확인한다. 원자료 내용은 CLI 응답에 싣지 않는다.

## 접근조건과 파일 보관

- 공개 파일은 제작자 배포판의 버전·파일명·크기·SHA-256을 카탈로그와 대조한다. 출처가 공공기관이어도 민간 가공본이면 제작자와 원출처를 함께 표시한다. 다른 연구에서도 해시가 같은 파일을 재사용한다. 기본 캐시는 `.cache/polihub`이며 `POLIHUB_CACHE`로 위치를 지정할 수 있다.
- 등록·신청 자료는 기관에서 해당 배포판의 이용조건을 확인하고 내려받은 뒤 등록한다. CSV·TSV·DTA·SAV, 단일 표 RDS·RData와 해당 표를 담은 ZIP을 지원한다. 행정안전부 외국인주민 고정판 XLSX는 원본과 시도별 분석 표를 함께 보존한다. CES의 배포 형식 중 DTA와 RDS를 지원한다. ZIP 내부에 표가 여럿이면 `--member "경로/파일명"`을 지정한다. CSV 인코딩은 `--encoding cp949`처럼 지정할 수 있다. 스프레드시트·Feather·HWP의 자동 추출은 제공하지 않는다.
- R 자료의 Python 점검은 pyreadr가 읽을 수 있는 단일 데이터프레임을 사용한다. 로컬 R은 원본 객체의 속성과 factor 레벨을 보존한다. Stata용 변환은 R과 haven으로 별도 DTA를 만든다. 출처와 읽기 권한이 확인된 파일을 등록한다.
- Manifesto Project는 기관에서 발급한 키를 `MANIFESTO_API_KEY`로 설정하고 선택 항목의 `version`에 실제 MPDS 버전을 지정한다. CLI는 공식 클라이언트의 POST 규격을 사용한다. 응답 JSON 원본과 디코딩한 DTA를 분리해 보관한다. 이번 검증에서 인증 수집은 대기 상태였다.
- 원자료·인증정보를 소스 묶음과 웹사이트에 포함하지 않는다. 프로젝트의 `data/raw`는 해시별 원본을 보존한다. 변환파일은 `data/processed`에 저장한다. 네트워크 오류·로그인 HTML·파일형식 불일치·해시 불일치는 자료별 실패로 기록한다.
- 링크가 바뀌면 `python -m polihub check-links --id ert --log studies/link-review/history.json`으로 공식 페이지의 배포 후보와 검사 이력을 남긴다. 검토자는 새 파일의 형식·해시·버전과 변수 대응을 확인한 뒤 새 배포판으로 등록한다.

## 카탈로그와 검증 기록

- [기계 판독용 카탈로그](catalog/catalog.json)
- [공식 페이지·파일 접속 기록](catalog/sources.json)
- [연구명세와 결과 판정 방법](docs/STUDY.md)
- [실제 시험 결과 및 확인이 필요한 항목](docs/VALIDATION.md)
- [검증 결과 JSON](docs/readiness.json)

자료 탐색의 첫 화면에는 대표자료 7개가 나온다. 국가 필터는 자료 대상 지역을 사용한다. 국제조사의 프로젝트 범위와 개별 배포판 국가표는 따로 보관한다. 접근하지 못한 배포판의 기간·수록국·변수·표본 수는 미확인 상태다. 포털·조건부 패널 후보·선별 보류 자료는 이용 안내에서 확인한다.

기능 시험은 `python -m unittest discover -s tests -v`로 실행한다. 단독 HTML과 원자료 없는 소스 묶음은 `python scripts/package.py --out /원하는/폴더`로 만든다. 지도는 Natural Earth의 공용 도메인 1:110m 국가 경계로 그렸다. [Natural Earth 원본](https://github.com/nvkelso/natural-earth-vector/blob/master/geojson/ne_110m_admin_0_countries.geojson)

## 한국 조사·통계

v9에는 한국 조사·통계 23종이 있다. 기존 6종의 조사·배포 안내를 보완하고 17종을 추가했다. 전체 연구 자료는 61종, 크기와 SHA-256을 기록한 원파일은 13개다. 자료명·약칭·분야를 검색하고 조사 설계와 원자료 이용 방식으로 좁힐 수 있다. 데이터 이름을 누르면 조사대상, 확인한 차수, 원자료 신청처, 조사 문서가 열린다. [자료별 출처·배포판](catalog/catalog.json)

| 찾는 자료 | 확인한 내용 |
| --- | --- |
| 노동·재정 | 한국노동패널조사는 1998–2024년 1–27차 가구·개인 자료, 통합설문지와 코드북을 연결했다. 재정패널조사는 일반 자료실과 1–18차 학술대회용 베타판 제공 조건을 구분해 표시한다. 사업체패널조사의 추적 단위는 사업체다. |
| 행정·공직 | 2011년 공무원 패널조사 1차의 원자료 목록, 설문지와 코드북을 연결했다. 공식 통계 연혁에서 2012년과 2017년의 조사명 변경을 확인했다. 후속 조사와의 개인 식별키 연결은 미확인이다. 지방재정365에서는 지역·회계연도별 결산을 찾을 수 있다. |
| 이민·다문화 | 이민자체류실태및고용조사로는 이민자의 고용·체류 경험을, 국민다문화수용성조사로는 성인·청소년의 태도를 볼 수 있다. 전국다문화가족실태조사와 다문화청소년패널조사는 표집 대상과 추적 방식이 다르다. |
| 가족·교육·보건 | 한국복지패널 본조사와 복지인식 부가조사, 여성가족패널, 고령화연구패널, 청년패널2021, 한국교육고용패널Ⅱ, 한국아동·청소년패널 2018, 한국의료패널 2기를 제공한다. 차수별로 가구·개인·보호자 중 누가 응답했는지 확인할 수 있다. |

행정안전부 원본의 전국 외국인주민 수는 2,662,967명이고 17개 시도 합계와 일치했다. 독립 HTML을 GitHub Release에서 다시 내려받아 파일 일치와 데스크톱·모바일 Chrome의 오프라인 검색을 확인했다. [행정안전부 원자료 수집 및 집계 검증](https://github.com/lecturewook/polisci-data-combine/actions/runs/46556280318) · [HTML 배포·브라우저 검증](https://github.com/lecturewook/polisci-data-combine/actions/runs/46556280217)

한국 조사·통계의 **원자료 이용 → 검증한 파일 다운로드**에는 세 파일이 있다.

- **지방자치단체 외국인주민 현황**은 행정안전부의 2025년 11월 1일 기준 수정본이다. 엑셀 원본 30개 시트를 보존하고, 연구 작업공간에는 전국과 17개 시도의 10개 열을 별도 CSV로 만든다. 전국 합계에는 시도가 이미 포함돼 있다. [공식 통계표](https://www.mois.go.kr/frt/bbs/type001/commonSelectBoardArticle.do?bbsId=BBSMSTR_000000000014&nttId=130568)
- **Asylum Applications** 125,071행과 **Population figures** 145,098행은 UNHCR의 `refugees 2026.6.1` 배포판이다. 출신국은 `coo_iso`, 신청·비호국은 `coa_iso`다. 2026년은 상반기 자료다. 난민신청을 비교할 때 `app_pc`에서 사람·사건 단위를 확인한다. [UNHCR 원자료·코드북](https://populationstatistics.github.io/refugees/)
- 개별 패널 원자료는 제공기관의 동의·신청 절차를 거쳐 연구 폴더에 등록한다. 설문지·코드북 링크는 원자료와 별도로 제공한다. [공무원 패널조사](https://sky.kipa.re.kr/library/10220/contents/7139629) · [이민자체류실태및고용조사](https://mdis.mods.go.kr/ofrData/selectOfrDataDetail.do?itmDiv=&survId=1003792)

```bash
python -m polihub plan --ids mois-foreign-residents unhcr-asylum-applications unhcr-population --spec studies/migration/study.json
python -m polihub acquire --spec studies/migration/study.json
python -m polihub validate --spec studies/migration/study.json
python -m polihub prepare --engine r --spec studies/migration/study.json
```

## PoliSciData 자료원 색인

v8의 첫 화면에서 PoliSciData의 313개 항목을 원문 제목과 한국어 설명으로 찾을 수 있다. 원문에 실린 대표 주소는 309개이고 보조 링크는 31개다. 원문 ID가 다르면 같은 제목이나 같은 주소여도 각각 보존했다. 예를 들어 `Zenodo`로 검색하면 원문에 적힌 **Zenobo - Open Access Data Repository**가 열린다. [원문 목록](https://www.poliscidata.com/pages/statisticalDataCollections.php) · [제목·한국어 설명·주소 확인 기록](catalog/collections.json)

연구 주제와 관심 지역을 함께 고를 수 있다. **인구·가구·보건**, **이주·난민·시민권**, **선거·투표 행동**, **인종·민족·정치 대표성** 등의 필터가 있다. 검색 결과 전체를 CSV(Excel용 UTF-8)나 JSON으로 내보낼 수 있다. 제목은 원문에 실린 배포처를 열고, 자료가 연결된 항목에서는 코드북이나 연구 작업공간의 배포판으로 바로 이동한다.

원문에 실린 서로 다른 340개 주소에서 최초 HTTP 응답 또는 조회를 중단한 이유를 기록했다. 대표 주소 309개 중 정상 응답 224개, 이동 응답 17개, 접근 제한 29개, 자동 조회 제한 7개, 정책 미확인 27개, 대기시간으로 미조회 3개, 응답 오류 2개였다. 주소가 열려도 개별 마이크로데이터에 기관 등록이나 신청이 필요할 수 있다. 예테보리대의 두 원주소에는 별도로 확인한 QoG와 스웨덴 선거조사 배포 경로도 표시했다.

v8 당시 연구 작업공간에는 자료 44종과 고정 파일 10개가 있었다. v8에서 검증한 미국 연방의원 명부(539명)와 OxCGRT 국가별 정책 파일(185개 국가·지역, 2020~2022년 202,760행)은 **자료 연결 → 검증한 직접 다운로드**로 찾을 수 있다. 한국(KOR)과 미국(USA)은 각각 1,096일이다. [미국 의원 명부와 변수 설명](https://github.com/unitedstates/congress-legislators) · [옥스퍼드대 배포판과 코드북](https://github.com/OxCGRT/covid-policy-dataset)

```bash
python -m scripts.check_collections --compare catalog/collections.json --out /tmp/poliscidata.json
python -m scripts.check_collection_links /tmp/poliscidata.json --out /tmp/poliscidata-access.json
python -m polihub plan --ids us-roster oxcgrt-national --spec studies/policy/study.json
python -m polihub acquire --spec studies/policy/study.json
```

자료원 점검 명령에는 `requirements-journals.txt`의 패키지가 필요하다. GitHub Actions의 **PoliSciData 원문 자료 목록 대조**에서도 수동으로 대조할 수 있다. 원문에 추가되거나 수정된 항목은 ID를 확인해 한국어 설명과 함께 반영한다. 단독 HTML의 검색과 결과 내보내기는 오프라인에서 동작하며, 제공처·코드북 열람과 원자료 다운로드에는 인터넷 연결이 필요하다.

## 저널·방법론 색인

상단 **저널·방법론**에서 누적 저널 색인을 연다. 상단 메뉴에서 원자료 탐색과 연구 작업공간으로 이동할 수 있다. 저널 화면에서 출처별 응답, 분야별 저널 목록, 연도별 근거 확보율을 확인할 수 있다. 관심사별 저널에서 인구학·인구정책, 국제이주·난민, 인종·민족과 대표성, 선거·정당일체감, 인과추론·정책평가, 한국 전문 저널, 동아시아 지역연구, 미국, 정치학 종합 중 하나를 고르면 해당 저널의 발행 목록과 방법 그래프가 함께 바뀐다. v7에서 추가한 18종은 각 저널의 선정 이유와 근거 출처를 열 수 있다.

방법 그래프의 초록색 위 막대는 해당 방법의 적용을 확인한 논문을, 황토색 아래 막대는 방법명 단서만 찾은 논문을 센다. 논문을 선택하면 방법을 확인한 위치, 초록의 출처, Google Scholar에서 원제목을 검색하는 링크가 나온다. 저널별 확보 현황에서 연도별 초록 확인 편수와 분모를 볼 수 있다.

2026년 11월 20일 v7 검증본에는 69종의 고유 발행 기록 29,448건이 있다. 추가한 18종에서 6,988건을 수집했고, 그중 6,680편이 방법론 집계 대상이다. 전체 방법론 집계 대상 26,637편 중 24,240편(91.0%)에서 출처가 있는 초록을 확인했다. 69종 모두 Crossref가 보고한 건수를 마지막 페이지까지 수신했다. 출판사 전체 목차와의 대조를 마친 저널은 아직 없으며, 화면에서 실제 대조한 권호와 연도별 초록 확보율을 확인할 수 있다. [v7 수집·다운로드 검사 로그](https://github.com/lecturewook/polisci-data-combine/actions/runs/44642268512)

한국 전문 저널의 방법론 집계 대상은 『한국정치학회보』 124편, 『한국인구학』 86편, *Korea Observer* 126편이다. 세 저널 모두 2022~2026년 권호 발행연도별 논문 수가 확인일의 KCI 집계와 일치한다. *Korea Observer*의 55권 4호 목차 1건은 발행 목록에 별도로 보존했다. [Korea Observer 57권 3호](https://www.kci.go.kr/kciportal/po/search/poSereArtiList.kci?sereId=000783&volIsseId=VOL000200372) · [55권 4호 목차 서지](https://m.riss.kr/search/detail/DetailView.do?control_no=cf91561014fcdfceb7998d826d417196&p_mat_type=1a0202e37d52c72d)

첫 수집 기간은 2021년 11월 19일~2026년 11월 19일이다. v5 최초 검증본은 51종 모두 Crossref의 마지막 페이지까지 조회했고, 출처를 합친 고유 발행 기록 22,442건을 수록했다. 그중 서평·정정 등 1,798건을 제외한 20,644편을 방법 집계 대상으로 삼았다. OpenAlex 연도별 집계는 51종 모두 대조했고, 개별 레코드 조회는 저널당 첫 100건 이후 인증을 요구했다. [최초 수집 검증본](https://github.com/lecturewook/polisci-data-combine/releases/tag/polihub-v5-44434383132-1) · [수집·브라우저 검사 로그](https://github.com/lecturewook/polisci-data-combine/actions/runs/44434383132)

2026년 11월 19일 v6 검증본은 발행 기록 22,454건을 보존한다. 방법론 집계 대상 19,952편 중 18,221편(91.3%)에서 초록을 확인했다. v5에서 초록이 비어 있던 기존 논문 4,929편과 이후에 추가한 논문 7편에서 초록을 확보했다. v5의 집계 대상 중 발행 유형을 다시 확인한 편집자료·서평·정정 등 701건은 발행 목록에서 볼 수 있다. 미확인 1,731편 중 307편은 출판사가 별도 초록을 제공하지 않는다고 표시했다. [이 검증본 다운로드](https://github.com/lecturewook/polisci-data-combine/releases/download/polihub-v6-44513527044-1/PoliHub-v6.html) · [v6 수집·다운로드 검사 로그](https://github.com/lecturewook/polisci-data-combine/actions/runs/44513527044)

```bash
python -m polihub.journals
python scripts/package.py --out . --versioned-only
python scripts/journal_summary.py
```

[수집 범위·중복 처리·분류 근거](docs/JOURNALS.md) · [저널 설정](catalog/journals.json) · [방법 분류와 별칭](catalog/methods.json) · [월별 수집 워크플로](.github/workflows/journals.yml)
