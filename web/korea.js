"use strict";

function koreaMatches(params) {
  const words = norm(params.get("q") || "").trim().split(/\s+/).filter(Boolean);
  const topic = params.get("topic"), design = params.get("design"), access = params.get("access");
  const studies = koreaStudies();
  const matches = studies.filter((d) => {
    if (!d.research_fields || (topic && !d.research_fields.includes(topic))) return false;
    const r = release(d);
    if ((design && d.design !== design) || (access && r.access !== access)) return false;
    const terms = [d.name, ...d.aliases, ...d.topics, ...d.research_fields.map((key) => C.korea_fields[key]),
      d.summary, d.unit, d.population, d.producer, r.waves || ""].map(norm).join(" ").replace(/\s+/g, "");
    return words.every((word) => terms.includes(word));
  });
  const exact = matches.filter((d) => [d.name, ...d.aliases].some((s) =>
    norm(s).replace(/\s+/g, "") === words.join("")));
  return exact.length ? exact : matches;
}

function koreaStudies() {
  const first = C.korea_featured;
  return [...first.map(ds), ...Object.values(C.datasets).filter((d) =>
    d.research_fields && !first.includes(d.id))];
}

function koreaCard(d) {
  const r = release(d);
  const links = r.documentation.filter((doc) => doc.url !== d.source_url)
    .map((doc) => collectionUrl(doc.title, doc.url)).join(" ");
  return `<article class="dir-card korea-card" data-study="${esc(d.id)}">
    <div class="cardtop"><small class="dir-tags">${d.research_fields.map((k) => esc(C.korea_fields[k])).join(" · ")}</small>${pick(d)}</div>
    <h3>${btn("detail", esc(d.name), "text-btn", 'data-id="' + esc(d.id) + '"')}</h3>
    <p>${esc(d.summary)}</p>
    <dl class="korea-facts"><dt>조사 설계</dt><dd>${esc(C.designs[d.design])} · ${esc(d.unit)}</dd>
    <dt>대상</dt><dd>${esc(d.population)}</dd>
    <dt>시기·차수</dt><dd>${esc(seriesPeriod(d.id, r.waves || "차수별 제공 목록에서 확인"))}</dd></dl>
    <div class="korea-actions">${collectionUrl(r.access === "application" ? "제공처·신청 안내" : r.access_url ? "원자료 제공처" : "공식 제공처", r.access_url || d.source_url)}
    ${r.files.length ? actionLink(d) : ""}</div>
    <details><summary>원자료 이용·조사 문서</summary><p>${esc(r.access_note)}</p>
      ${links ? '<div class="korea-links">' + links + "</div>" : ""}
      <p class="muted">${esc(d.caution)}</p></details></article>`;
}

function koreaPage() {
  const params = collectionState();
  const all = koreaStudies();
  const rows = koreaMatches(params);
  const ids = [...new Set(all.map((d) => d.design))];
  const designs = Object.fromEntries(ids.map((k) => [k, C.designs[k]]));
  const access = { direct: "검증한 파일 다운로드", application: "등록·신청", review: "제공처에서 이용조건 확인" };
  $("#main").innerHTML = `<section class="directory korea-directory" aria-labelledby="korea-title">
    <header class="dir-header"><h1 id="korea-title">한국 조사·통계</h1>
    <p>노동, 재정, 공직, 이민 등 한국 연구에 쓸 수 있는 자료 ${all.length}종입니다. 자료명을 누르면 조사대상, 차수와 원자료 이용 방법을 볼 수 있습니다.</p></header>
    <form id="korea-form" class="dir-filter" role="search" aria-label="한국 자료 찾기">
      <label class="dir-query">자료명·키워드<input class="form-input" type="search" name="q" value="${esc(params.get("q") || "")}" placeholder="노동패널, 행정패널, 이민자조사"></label>
      ${directorySelect("topic", "연구 분야", C.korea_fields, params)}
      ${directorySelect("design", "조사 설계", designs, params)}
      ${directorySelect("access", "원자료 이용", access, params)}
      <button class="primary" type="submit">검색</button></form>
    <div class="dir-results-head"><h2>자료 <span>${rows.length}종</span></h2><a class="text-btn" href="#korea">조건 초기화</a></div>
    <div class="dir-items">${rows.length ? rows.map(koreaCard).join("") : '<p class="empty">일치하는 자료가 없습니다. 다른 자료명이나 분야를 선택하세요.</p>'}</div>
    <footer class="dir-note">제공처의 원자료·조사 문서를 열려면 인터넷 연결이 필요합니다. ${rows.length && rows.some((d) => release(d).files.length) ? "파일 다운로드는 공식 배포판의 크기와 SHA-256을 대조합니다." : ""}</footer></section>`;
  const form = $("#korea-form");
  function apply() {
    const next = new URLSearchParams();
    for (const [key, value] of new FormData(form)) if (value.trim()) next.set(key, value.trim());
    location.hash = "korea" + (next.size ? "?" + next : "");
  }
  form.onsubmit = (e) => { e.preventDefault(); apply(); };
  form.onchange = (e) => { if (e.target.tagName === "SELECT") apply(); };
}
