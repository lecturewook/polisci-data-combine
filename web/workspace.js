"use strict";

const repository = "https://github.com/lecturewook/polisci-data-combine";
const latestHTML = repository + "/releases/latest/download/PoliHub.html";
const sourceArchive = repository + "/releases/latest/download/PoliHub-source.zip";
const browserFiles = new Map();
const browserNotes = new Map();
let batchProgress = "";
let updates, indicators;

function nextMonthly(now = new Date()) {
  const korea = new Date(now.getTime() + 9 * 3600000);
  const first = Date.UTC(korea.getUTCFullYear(), korea.getUTCMonth(), 1, 0, 20);
  const next = now.getTime() < first ? first : Date.UTC(korea.getUTCFullYear(), korea.getUTCMonth() + 1, 1, 0, 20);
  return new Date(next + 9 * 3600000).toISOString().slice(0, 10) + " 09:20";
}

function updatePanel() {
  const last = updates.latest_collection, scheduled = updates.latest_schedule;
  const counts = last.coverage;
  const started = new Intl.DateTimeFormat("ko-KR", {timeZone:"Asia/Seoul", dateStyle:"long", timeStyle:"short"})
    .format(new Date(scheduled.started_at));
  return `<details class="updates"><summary>저널 수집 ${esc(last.date)} · 누적 ${last.total.toLocaleString("ko-KR")}건</summary>
    <p>이번 수집에서 신규 ${last.added.toLocaleString("ko-KR")}건, 기존 정보 보완 ${last.updated.toLocaleString("ko-KR")}건. 저널 ${counts.success || 0}종 성공 · ${counts.partial || 0}종 부분 성공 · ${counts.failed || 0}종 실패. ${link(last.run_url,"수집 실행 기록")}</p>
    <p>매월 1일 오전 9시 20분(서울) 예약 · 다음 예약 ${nextMonthly()}. 최근 예약 작업의 실제 시작은 ${esc(started)}입니다. GitHub의 대기 상황에 따라 시작 시간이 달라질 수 있습니다. ${link(scheduled.run_url,"최근 예약 실행")}</p>
    <p>저장한 HTML에는 내려받은 시점의 색인이 들어 있습니다. 매달 새 파일은 ${link(latestHTML,"최신 HTML 다운로드")}에서 받으세요.
    행정동 인구증감과 등록외국인 통계는 매달 공식 판본을 대조합니다. 그 밖의 조사 원자료는 기관별 공개 일정에 따릅니다.</p>
    ${btn("check-latest","이 파일의 최신 여부 확인","secondary")} <span id="update-check" role="status"></span></details>`;
}

async function checkLatest() {
  const target = $("#update-check");
  target.textContent = "GitHub의 공개 기록과 비교 중…";
  const base = "https://raw.githubusercontent.com/lecturewook/polisci-data-combine/main/catalog/";
  try {
    const responses = await Promise.all(["site-version","update-status.json"].map((path) =>
      fetch(base + path, {cache:"no-store", credentials:"omit", signal:AbortSignal.timeout(12000)})));
    if (responses.some((r) => !r.ok)) throw Error("조회 실패");
    const version = Number((await responses[0].text()).trim()), published = await responses[1].json();
    if (!Number.isInteger(version) || !published.latest_collection?.run_url) throw Error("기록 없음");
    const installed = window.POLIHUB_OFFLINE?.version;
    const changed = (installed && version !== installed) ||
      published.latest_collection.run_url !== updates.latest_collection.run_url ||
      JSON.stringify(published.series) !== JSON.stringify(updates.series);
    target.textContent = changed ? "저장소에 새 기록이 있습니다. 최신 HTML을 내려받으세요." :
      "현재 화면의 저널·월간 통계 기록이 저장소와 일치합니다.";
  } catch { target.textContent = "온라인 기록을 확인하지 못했습니다. 위 최신 다운로드나 GitHub 실행 기록을 이용하세요."; }
}

function seriesPeriod(dataset, fallback) {
  const receipt = updates?.series?.[dataset];
  const version = receipt?.versions.at(-1);
  if (!version) return fallback;
  return "제공 파일 기준 " + version.reference_date + " · 제공처 수정 " + version.modified +
    " · 판본 대조 " + receipt.checked + (receipt.error ? " (조회 실패, 마지막 확인판 표시)" : "");
}

function viewStateSpec() {
  const s = current() ? {...active.spec, question, engine} : makeSpec();
  return {...s, datasets: s.datasets.map((row) => {
    const staged = browserFiles.get(row.id);
    return staged ? {...row, version: staged.version} : row;
  })};
}

async function digestBlob(blob) {
  if (!crypto.subtle) throw Error("파일 해시 확인을 위해 내려받은 HTML 또는 localhost에서 여세요.");
  const sum = await crypto.subtle.digest("SHA-256", await blob.arrayBuffer());
  return Array.from(new Uint8Array(sum), (b) => b.toString(16).padStart(2, "0")).join("");
}

async function fetchPinned(f, url = f.url) {
  const response = await fetch(url, {credentials:"omit", signal:AbortSignal.timeout(90000)});
  if (!response.ok) throw Error("HTTP " + response.status);
  const blob = await response.blob();
  if (blob.size !== f.bytes) throw Error("공식 배포판의 파일 크기와 다릅니다.");
  if (await digestBlob(blob) !== f.sha256) throw Error("공식 배포판의 SHA-256과 다릅니다.");
  return blob;
}

// 인용된 줄바꿈과 이중 따옴표를 보존한다. 잘린 마지막 관측치는 미리보기에 넣지 않는다.
function previewRows(text, separator, complete) {
  const rows = [];
  let row = [], cell = "", quoted = false;
  for (let i = 0; i < text.length && rows.length < 5; i++) {
    const ch = text[i];
    if (ch === '"') {
      if (quoted && text[i + 1] === '"') { cell += '"'; i++; }
      else quoted = !quoted;
    } else if (!quoted && ch === separator) { row.push(cell); cell = ""; }
    else if (!quoted && (ch === "\n" || ch === "\r")) {
      if (ch === "\r" && text[i + 1] === "\n") i++;
      row.push(cell); rows.push(row); row = []; cell = "";
    } else cell += ch;
  }
  if (complete && rows.length < 5 && !quoted && (row.length || cell)) { row.push(cell); rows.push(row); }
  return rows;
}

async function inspectFile(blob, ext, encoding, delimiter) {
  if (!blob.size) throw Error("빈 파일입니다.");
  const chunk = await blob.slice(0, 131072).arrayBuffer();
  const ascii = new TextDecoder().decode(chunk.slice(0, 400)).trimStart();
  if (/^<(?:!doctype\s+html|html\b)/i.test(ascii)) throw Error("자료 파일 대신 웹페이지가 선택됐습니다.");
  if (!["csv", "tsv"].includes(ext)) return [];
  const labels = {"utf-8-sig":"utf-8", cp949:"euc-kr", latin1:"windows-1252"};
  const decoder = new TextDecoder(labels[encoding?.toLowerCase()] || encoding || "utf-8", {fatal:true});
  const complete = chunk.byteLength === blob.size;
  const rows = previewRows(decoder.decode(chunk,{stream:!complete}), delimiter || (ext === "tsv" ? "\t" : ","), complete);
  if (!rows.length || rows[0].length < 2) throw Error("표의 열을 읽지 못했습니다. 인코딩과 구분자를 확인하세요.");
  return rows.map((row) => row.slice(0, 8).map((cell) => cell.slice(0, 180)));
}

async function stageLocal(id, file, version, member, encoding, delimiter) {
  const r = release(ds(id)), pin = C.files[r.files[0]];
  if (!version) throw Error("제공처에 적힌 차수 또는 배포 버전을 입력하세요.");
  if (pin && version !== r.version) throw Error("이 자료에 지정된 공식 배포 버전은 " + r.version + "입니다.");
  const ext = file.name.split(".").at(-1).toLowerCase();
  if (!["csv","tsv","dta","sav","rdata","rda","rds","zip"].includes(ext) && !(ext === "xlsx" && pin?.worksheet))
    throw Error("지원하는 파일은 CSV·TSV·DTA·SAV·RData·RDS·ZIP 및 지정된 XLSX입니다.");
  if (file.size > 100 * 1024 * 1024) throw Error("100 MiB가 넘는 파일은 로컬 실행기에서 등록하세요.");
  const hash = await digestBlob(file);
  if (pin && (hash !== pin.sha256 || file.size !== pin.bytes || ext !== pin.name.split(".").at(-1).toLowerCase()))
    throw Error("선택한 파일의 크기·형식 또는 해시가 고정 배포판과 다릅니다.");
  const csvEncoding = pin?.encoding || encoding;
  const sep = pin?.delimiter || delimiter || (ext === "tsv" ? "\t" : ",");
  const preview = await inspectFile(file, ext, csvEncoding, sep);
  browserFiles.set(id, {blob:file, name:file.name, ext, version, sha256:hash,
    member:member || pin?.member || null, encoding:csvEncoding, delimiter:sep, preview, origin:"local"});
  browserNotes.delete(id);
}

async function addPinned(id) {
  const r = release(ds(id)), f = C.files[r.files[0]];
  if (!f || r.access !== "direct") {
    browserNotes.set(id, "기관 이용 절차를 거쳐 받은 파일을 ‘내 파일 가져오기’에 넣으세요.");
    return;
  }
  const blob = await fetchPinned(f);
  const ext = f.name.split(".").at(-1).toLowerCase();
  const preview = await inspectFile(blob, ext, f.encoding, f.delimiter);
  browserFiles.set(id, {blob, name:f.name, ext, version:r.version, sha256:f.sha256,
    member:f.member || null, encoding:f.encoding, delimiter:f.delimiter, preview, origin:"provider"});
  browserNotes.delete(id);
}

async function studyZip(spec) {
  const rows = {}, parts = [];
  const zip = new fflate.Zip((error, chunk) => { if (error) throw error; parts.push(chunk); });
  async function add(name, blob) {
    const file = new fflate.ZipPassThrough(name);
    zip.add(file);
    const reader = blob.stream().getReader();
    while (true) {
      const {done, value} = await reader.read();
      if (done) break;
      file.push(value);
    }
    file.push(new Uint8Array(0), true);
  }
  const receipt = [];
  for (const item of spec.datasets) {
    const id = item.id, f = browserFiles.get(id), d = ds(id), r = release(d);
    if (!f) {
      receipt.push({id, name:d.name, status:"대기", reason:browserNotes.get(id), source:C.files[r.files[0]]?.url || r.access_url || d.source_url}); continue;
    }
    const path = "inputs/" + id + "/source." + f.ext;
    const pinned = C.files[r.files[0]];
    rows[id] = {path, release:item.release, version:f.version, bytes:f.blob.size, sha256:f.sha256,
      origin:f.origin, original_name:f.name, encoding:f.encoding, delimiter:f.delimiter, member:f.member,
      official_url:pinned?.url || r.access_url || d.source_url};
    await add(path, f.blob);
    receipt.push({id, name:d.name, status:pinned ? "공식 배포판 해시 일치" : "사용자 파일 지문 기록", source:rows[id].official_url});
  }
  const json = (obj) => new Blob([JSON.stringify(obj,null,2) + "\n"]);
  await add("study.json", json(spec));
  await add("browser_files.json", json({schema_version:1, items:rows, results:receipt}));
  await add("먼저 읽어주세요.txt", new Blob(["inputs 폴더에 받은 원자료가 있습니다. CSV는 스프레드시트에서 열 수 있습니다.\n",
    "study.json은 연구명세, browser_files.json은 파일별 출처·해시와 대기 목록입니다.\n",
    "R·Stata로 열기: 최신 실행 도구를 받고 이 ZIP의 내용을 PoliHub/studies/my 폴더에 푸세요.\n",
    sourceArchive, "\n그다음 PoliHub 폴더에서 python run_study.py 를 실행하세요(Windows: py -3.12 run_study.py).\n"]));
  zip.end();
  return new Blob(parts, {type:"application/zip"});
}

async function collectInBrowser() {
  if (busy || !selected.size) return;
  const spec = viewStateSpec();
  busy = true;
  try {
    for (const [index, item] of spec.datasets.entries()) {
      batchProgress = (index + 1) + "/" + spec.datasets.length + " · " + ds(item.id).name;
      repaint();
      if (browserFiles.has(item.id)) continue;
      try { await addPinned(item.id); }
      catch (error) { browserNotes.set(item.id, "파일 수신·확인 실패 (" + error.message + "). 공식 파일을 직접 받아 등록하거나 다시 시도하세요."); }
    }
    downloadBlob("PoliHub-study.zip", await studyZip(spec));
  } finally {
    busy = false; batchProgress = ""; repaint();
  }
}

function browserResults() {
  const ids = [...selected].filter((id) => browserFiles.has(id) || browserNotes.has(id));
  if (!ids.length) return "";
  const received = ids.filter((id) => browserFiles.has(id)).length;
  return `<section class="surface browser-results"><h3>브라우저 수집 결과</h3><p>원자료 ${received}개 준비 · 대기 ${ids.length - received}개</p><ul>${ids.map((id) => {
    const f = browserFiles.get(id), d = ds(id), r = release(d), pin = C.files[r.files[0]];
    const url = pin?.url || r.access_url || d.source_url;
    const table = f?.preview.length ? '<details><summary>표 미리보기 · 최대 4행, 8열</summary><div class="table-wrap"><table class="data-table"><thead><tr>' +
      f.preview[0].map((cell) => '<th scope="col">' + esc(cell) + "</th>").join("") + "</tr></thead><tbody>" +
      f.preview.slice(1).map((row) => "<tr>" + row.map((cell) => "<td>" + esc(cell) + "</td>").join("") + "</tr>").join("") +
      "</tbody></table></div></details>" : "";
    return `<li><strong>${esc(d.name)}</strong> · ${f ? (pin ? "공식 파일 일치" : "내 파일 등록") + " · " + f.blob.size.toLocaleString("ko-KR") + "바이트" : esc(browserNotes.get(id))}
      ${link(url, pin ? "공식 원파일" : "기관 제공처")}${table}</li>`;
    }).join("")}</ul><p>ZIP의 <code>inputs</code>에는 받은 파일만 들어갑니다. 등록한 자료는 이 탭에만 머무므로 닫기 전에 ZIP을 저장하세요.</p></section>`;
}

function localGuide(engine) {
  const e = engine === "stata" ? "Stata" : "R";
  if (live) return `<aside class="surface runner-guide"><h3>로컬 실행기 연결됨</h3>
    <p>왼쪽에서 일괄 수집·가져오기를 누르면 선택한 파일을 이 컴퓨터로 받고 ${e}에서 엽니다. 등록이 필요한 자료는 아래에서 직접 받은 파일을 지정하세요.</p>
    <p>수집이 끝나면 로컬 실행 결과에서 한국어 보고서와 자료별 검증표를 열 수 있습니다. ${link(latestHTML,"단독 HTML 받기")}</p></aside>`;
  const prompt = "현재 폴더는 PoliHub입니다. studies/my/study.json과 함께 받은 inputs 폴더를 사용해 주세요. " +
    "이 연구의 " + e + " 설치 상태를 확인하고 python run_study.py로 수집·가져오기를 실행하세요. " +
    "항목별 성공과 신청 대기를 구분해 설명해 주세요. 연구명세에 분석계획이 없으면 자료 점검까지만 하세요.";
  return `<aside class="surface runner-guide"><h3>${e}로 자료 열기</h3>
    <p>CSV는 ZIP을 풀어 엑셀에서도 열 수 있습니다. ${e}용 파일과 점검 보고서가 필요하면 다음 순서로 진행하세요.</p>
    <ol><li>${link(sourceArchive,"PoliHub 실행 도구 ZIP")}을 받고 압축을 풉니다.</li>
    <li>화면에서 받은 <code>PoliHub-study.zip</code>을 실행 도구의 <code>PoliHub/studies/my</code> 폴더에 풉니다. 그 안에 <code>study.json</code>이 보이면 됩니다.</li>
    <li>Python 3.11–3.13과 ${e === "R" ? "R" : "사용권이 있는 Stata"}를 설치합니다. ${link("https://www.python.org/downloads/","Python")} · ${e === "R" ? link("https://cran.r-project.org/","R") : link("https://www.stata.com/install-guide/","Stata")}${e === "R" ? '<p>R을 처음 설치했다면 R 콘솔에 다음 한 줄을 입력하세요.</p><pre>install.packages(c("readr", "haven"))</pre>' : ""}</li></ol>
    <details><summary>명령 한 줄로 실행</summary><p><code>run_study.py</code>가 보이는 PoliHub 폴더에서 터미널을 엽니다. Windows는 탐색기 주소창에 <code>powershell</code>을 입력하고 Enter를 누릅니다. macOS는 Finder에서 해당 폴더의 서비스 메뉴 → ‘폴더에서 새로운 터미널 열기’를 사용합니다.</p>
    <p>Windows (Python 3.12)</p><pre>py -3.12 run_study.py</pre><p>macOS·Linux</p><pre>python3 run_study.py</pre>
    <p>첫 실행은 필요한 Python 패키지를 설치합니다. 결과는 <code>studies/my/outputs/report_ko.md</code>에 저장됩니다.</p></details>
    <details><summary>Codex CLI에 말로 부탁하기</summary><p>CLI는 터미널에서 여는 Codex입니다. ${link("https://developers.openai.com/codex/cli/","공식 설치 안내")}에서 운영체제를 골라 설치한 뒤, 위 PoliHub 폴더의 터미널에 아래 한 단어를 입력하세요.</p><pre>codex</pre><p>처음에는 화면의 로그인 절차를 따릅니다. Codex 입력창이 뜨면 이 문장을 붙여넣으세요.</p>
    <textarea readonly class="question-box" aria-label="복사할 Codex 요청문">${esc(prompt)}</textarea>
    ${btn("copy-prompt","요청문 복사","secondary")}</details></aside>`;
}

function indicatorPage() {
  const params = collectionState(), topic = params.get("field") || "";
  const fields = [...new Set(indicators.records.map((r) => r.field))];
  const rows = indicators.records.filter((r) => !topic || r.field === topic);
  $("#main").innerHTML = `<section class="directory indicator-page"><header class="dir-header"><h1>연구 지표</h1><p>인구, 선거, 소수집단, 정책을 연구할 때 사용할 수 있는 지표입니다. 원 제공처에서 정의와 관측값을 확인할 수 있습니다.</p></header>
    <label class="control">지표 분야<select id="indicator-field">${options(Object.fromEntries(fields.map((f) => [f,f])),topic)}</select></label>
    <div class="dir-results-head"><h2>지표 <span>${rows.length}개</span></h2></div><div class="dir-items">${rows.map((r) =>
      `<article class="dir-card"><h3>${esc(r.name)}</h3><small>${esc(r.original)}</small><p>${esc(r.definition)}</p><dl class="korea-facts"><dt>단위</dt><dd>${esc(r.unit)}</dd><dt>연구 예</dt><dd>${esc(r.use)}</dd></dl><p>${esc(r.caution)}</p>
      ${link(r.url,r.provider)}${r.dataset ? '<p>함께 볼 자료 · ' + btn("detail",esc(ds(r.dataset).name),"text-btn",'data-id="' + esc(r.dataset) + '"') + "</p>" : ""}</article>`).join("")}</div>
    <section class="surface"><h2>정책 효과를 보고 싶다면</h2><p>예를 들어 지역의 이민자 지원 조례와 고용률을 연구한다면 조례 시행일, 지원 대상, 지역·연도별 고용 자료를 함께 모으세요. ${link("https://www.law.go.kr/","국가법령정보센터")}</p>
    <p>행정구역이 바뀌면 전후의 지역 코드를 맞추고, 설문으로 비율을 계산할 때는 차수별 가중치를 확인하세요. 정책 시행 전 추세와 비교 지역을 정해야 관측된 변화를 정책 효과로 해석할 근거가 생깁니다.</p></section></section>`;
  $("#indicator-field").onchange = (e) => { location.hash = "indicators" + (e.target.value ? "?" + new URLSearchParams({field:e.target.value}) : ""); };
}
