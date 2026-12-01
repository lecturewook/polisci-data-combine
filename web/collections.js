"use strict";

const directoryPageSize = 20;
const addressLabels = {
  ok: "응답 확인", redirect: "이동 응답", restricted: "접근 제한",
  robots: "자동 조회 제한", policy_unknown: "접근 정책 미확인",
  policy_wait: "대기시간으로 미조회", missing: "주소 없음", error: "응답 오류",
};

function collectionUrl(label, url) {
  if (!/^https?:\/\//i.test(url)) return esc(label);
  return `<a href="${esc(url)}" rel="noopener noreferrer" target="_blank">${esc(label)} ${icon("external")}</a>`;
}

function collectionState() {
  return new URLSearchParams(location.hash.split("?")[1] || "");
}

function collectionRoute(params) {
  const query = params.toString();
  return "#collections" + (query ? "?" + query : "");
}

function collectionMatches(params) {
  const words = norm(params.get("q") || "").trim().split(/\s+/).filter(Boolean);
  const topic = params.get("topic"), region = params.get("region"), access = params.get("access");
  return directory.records.filter((r) => {
    if ((topic && !r.topics.includes(topic)) || (region && !r.topics.includes(region))) return false;
    if (access === "file" && !r.dataset_ids?.some((id) => release(ds(id)).files.length)) return false;
    if (access === "related" && !r.dataset_ids?.length) return false;
    if (!words.length) return true;
    const text = norm([
      r.title, r.description_ko, new URL(r.url).hostname,
      ...r.topics.flatMap((id) => [directory.topics[id].label, ...directory.topics[id].aliases]),
      ...(r.resources || []).map((x) => x.title),
    ].join(" "));
    return words.every((w) => text.includes(w));
  });
}

function directoryTeaser(q) {
  const params = new URLSearchParams();
  if (q) params.set("q", q);
  const count = collectionMatches(params).length;
  return `<p class="dir-teaser"><a href="${esc(collectionRoute(params))}">${q ? "같은 검색어로 자료원 색인 보기" : "PoliSciData 자료원 색인 보기"} · ${count}개 ${icon("arrow")}</a></p>`;
}

function collectionStatus(url) {
  const receipt = directory.access.urls[url];
  if (!receipt) return "미점검";
  return (addressLabels[receipt.status] || "미확인") + (receipt.code ? " · HTTP " + receipt.code : "");
}

function collectionCard(r) {
  const tags = r.topics.map((id) => esc(directory.topics[id].label)).join(" · ");
  const related = (r.dataset_ids || []).map((id) => {
    const d = ds(id);
    return `<div class="dir-related">${btn("detail", esc(d.name), "text-btn", 'data-id="' + esc(id) + '"')}${release(d).files.length ? actionLink(d) : ""}</div>`;
  });
  const links = [
    ...r.links.map((item) => `<li>${collectionUrl(item.title, item.url)} <small>${esc(collectionStatus(item.url))}</small></li>`),
    ...(r.resources || []).map((item) => `<li>${collectionUrl(item.title, item.url)}</li>`),
  ];
  return `<article class="dir-card">
    <h3>${collectionUrl(r.title, r.url)}</h3>
    <p>${esc(r.description_ko)}</p>
    <small class="dir-tags">${tags}</small>
    <div class="dir-source"><span>${esc(new URL(r.url).hostname)}</span> · ${esc(collectionStatus(r.url))}</div>
    ${links.length ? '<ul class="dir-links">' + links.join("") + "</ul>" : ""}
    ${related.length ? '<div class="dir-related-list"><small>관련 PoliHub 배포판</small>' + related.join("") + "</div>" : ""}
  </article>`;
}

function directorySelect(name, label, choices, params) {
  return `<label><span id="dir-label-${name}">${label}</span><select name="${name}" aria-labelledby="dir-label-${name}">${options(choices, params.get(name) || "")}</select></label>`;
}

function directoryFilters(kind) {
  return Object.fromEntries(Object.entries(directory.topics)
    .filter(([, v]) => v.kind === kind).map(([k, v]) => [k, v.label]));
}

function collectionCsv(rows) {
  const cells = [["원문 ID", "원문 제목", "한국어 설명", "관심 주제·지역", "대표 URL", "주소 상태", "점검일", "원문 보조 URL", "추가 자료 URL", "관련 PoliHub 배포판"]];
  for (const r of rows) {
    cells.push([r.id, r.title, r.description_ko, r.topics.map((id) => directory.topics[id].label).join(" | "),
      r.url, collectionStatus(r.url), directory.access.checked, r.links.map((v) => v.url).join(" | "),
      (r.resources || []).map((v) => v.url).join(" | "), (r.dataset_ids || []).join(" | ")]);
  }
  const quote = (value) => {
    const safe = /^[\s]*[=+\-]|^[\s]*@[a-z\d_.]+\s*\(/i.test(value) ? "'" + value : value;
    return '"' + safe.replace(/"/g, '""') + '"';
  };
  const csv = cells.map((row) => row.map(quote).join(",")).join("\r\n");
  downloadBlob("PoliHub-자료원.csv", new Blob(["\uFEFF", csv, "\r\n"], { type: "text/csv;charset=utf-8" }));
}

function collectionPage() {
  const params = collectionState();
  const rows = collectionMatches(params);
  const last = Math.max(1, Math.ceil(rows.length / directoryPageSize));
  const page = Math.min(Math.max(1, parseInt(params.get("page"), 10) || 1), last);
  const start = (page - 1) * directoryPageSize;
  const total = directory.records.length;
  const urlCount = new Set(directory.records.map((r) => r.url)).size;
  const linkCount = directory.records.reduce((n, r) => n + r.links.length, 0);
  function turn(p, label) {
    if (p < 1 || p > last) return `<span aria-disabled="true">${label}</span>`;
    const next = new URLSearchParams(params);
    if (p === 1) next.delete("page"); else next.set("page", p);
    return `<a href="${esc(collectionRoute(next))}">${label}</a>`;
  }
  $("#main").innerHTML = `<section class="directory" aria-labelledby="dir-title">
    <header class="dir-header"><h1 id="dir-title">정치학 자료원 색인</h1>
    <p>${collectionUrl("PoliSciData 원문 목록", directory.source)}에 실린 <strong>${total}개 항목</strong>을 원문 제목과 한국어 설명으로 찾을 수 있습니다. 제목을 누르면 자료 제공처가 열립니다.</p>
    <p><a href="#korea">한국 조사·통계에서 노동패널·재정패널·이민자조사 찾기</a></p>
    <p class="dir-caption">대표 주소 ${urlCount}개 · 원문 보조 링크 ${linkCount}개 · 원문 대조 ${esc(directory.checked)}</p></header>
    <form id="dir-form" class="dir-filter" role="search" aria-label="자료원 찾기">
      <label class="dir-query">자료원 검색<input class="form-input" type="search" name="q" value="${esc(params.get("q") || "")}" placeholder="원문 제목, 한국어 설명, 연구 키워드"></label>
      ${directorySelect("topic", "연구 주제", directoryFilters("topic"), params)}
      ${directorySelect("region", "관심 지역", directoryFilters("region"), params)}
      ${directorySelect("access", "자료 연결", { related: "관련 PoliHub 배포판", file: "검증한 직접 다운로드" }, params)}
      <button class="primary" type="submit">검색</button></form>
    <div class="dir-results-head"><h2>자료원 <span>${rows.length}개</span></h2>
      <div><a class="text-btn" href="#collections">조건 초기화</a>
      <button type="button" class="secondary" id="dir-csv" ${rows.length ? "" : "disabled"}>${icon("download")}검색 결과 CSV</button>
      <button type="button" class="secondary" id="dir-export" ${rows.length ? "" : "disabled"}>${icon("download")}검색 결과 JSON</button></div></div>
    <div class="dir-items">${rows.length ? rows.slice(start, start + directoryPageSize).map(collectionCard).join("") : '<p class="empty">일치하는 자료원이 없습니다. 주제·지역 조건을 줄이거나 다른 검색어를 입력하세요.</p>'}</div>
    ${rows.length ? `<nav class="dir-pager" aria-label="자료원 목록 페이지">${turn(page - 1, "이전")}<span>${page} / ${last}쪽 · ${start + 1}–${Math.min(start + directoryPageSize, rows.length)}번째</span>${turn(page + 1, "다음")}</nav>` : ""}
    <footer class="dir-note">원목록 편집 · ${esc(directory.source_credit)}. 같은 주소가 여러 제목으로 실린 경우에도 각 항목을 보존했습니다. 주소 상태는 ${esc(directory.access.checked)} 최초 HTTP 응답 기준입니다. 이동 응답의 최종 목적지와 개별 파일 이용조건은 제공처에서 확인하세요. 외부 페이지와 원자료 다운로드에는 인터넷 연결이 필요합니다.</footer>
    </section>`;
  const form = $("#dir-form");
  function apply() {
    const filters = new URLSearchParams();
    for (const [key, value] of new FormData(form)) if (value.trim()) filters.set(key, value.trim());
    location.hash = collectionRoute(filters);
  }
  form.onsubmit = (e) => { e.preventDefault(); apply(); };
  form.onchange = (e) => { if (e.target.tagName === "SELECT") apply(); };
  $("#dir-csv").onclick = () => collectionCsv(rows);
  $("#dir-export").onclick = () => {
    const withStatus = (item) => ({ ...item, access: directory.access.urls[item.url] });
    const records = rows.map((r) => ({ ...withStatus(r), links: r.links.map(withStatus) }));
    downloadJSON("PoliHub-자료원.json", { source: directory.source, credit: directory.source_credit,
      checked: directory.checked, access_checked: directory.access.checked, topics: directory.topics, records });
  };
}
