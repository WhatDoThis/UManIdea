'use strict';
// mix-solo.html 정적 점검: 엔진 사본 일치, 외부 주소 0건, 필수 화면 요소
const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');

const htmlPath = path.join(__dirname, '..', 'mix-solo.html');
const enginePath = path.join(__dirname, '..', 'engine', 'mix-engine.js');
const norm = (s) => s.replace(/\r\n/g, '\n').trim();
const read = () => fs.readFileSync(htmlPath, 'utf8');

test('M1 HTML 안 엔진 사본이 엔진 파일과 글자 단위로 일치', () => {
  const html = read();
  const engine = fs.readFileSync(enginePath, 'utf8');
  const a = html.indexOf('/* ENGINE:BEGIN */');
  const b = html.indexOf('/* ENGINE:END */');
  assert.ok(a >= 0 && b > a, 'ENGINE 표식 없음');
  assert.equal(html.indexOf('/* ENGINE:BEGIN */', a + 1), -1, 'BEGIN 표식이 2개 이상');
  assert.equal(norm(html.slice(a + '/* ENGINE:BEGIN */'.length, b)), norm(engine));
});

test('M2 외부 주소 0건: http·https·// 자원 주소, 웹 글꼴, 가져오기, 통신 호출 없음', () => {
  const html = read();
  assert.equal((html.match(/https?:/gi) || []).length, 0, 'http(s): 문자열');
  assert.equal((html.match(/(src|href|action|poster|data)\s*=\s*["']?\s*\/\//gi) || []).length, 0, '// 주소');
  assert.equal((html.match(/url\(/gi) || []).length, 0, 'css url()');
  assert.equal((html.match(/@import|@font-face|<link\b|<iframe\b|<script[^>]+src=|\bfetch\(|XMLHttpRequest|WebSocket|sendBeacon|importScripts|<img\b/gi) || []).length, 0);
});

test('M3 단일 파일: 엔진 전역 이름 사용, viewport 지정, 저장소 미사용', () => {
  const html = read();
  assert.ok(html.includes('MixEngine'));
  assert.ok(/<meta name="viewport"/.test(html));
  assert.equal(/localStorage|sessionStorage|indexedDB|document\.cookie/.test(html), false);
});

test('M4 필수 화면 요소: 단서 판, 미리보기 판(분리), 칩, 혼합표, 제출, 제출 횟수, 피드백, 다시 하기, 판 목록, 기록', () => {
  const html = read();
  for (const id of ['clue-board', 'preview-board', 'preview-toggle', 'chips', 'mix-table', 'btn-submit',
    'submit-count', 'feedback', 'btn-retry', 'btn-next', 'level-list', 'record-list']) {
    assert.ok(html.includes('id="' + id + '"'), id + ' 없음');
  }
  for (const ev of ['pointerdown', 'pointerup', 'pointercancel']) assert.ok(html.includes(ev), ev);
});

test('M5 판은 엔진의 고정 판 묶음에서만 가져옴 (HTML 에 판을 따로 적지 않음)', () => {
  const html = read();
  const b = html.indexOf('/* ENGINE:END */');
  const ui = html.slice(b);
  assert.ok(ui.includes('buildBoards()'));
  assert.equal(/generate\(|randomPuzzle\(/.test(ui), false);
});

test('M6 색 외 기호 병기: 7색 한글 표지와 가린 칸·빈칸 표지가 엔진에 있고 화면이 그것을 씀', () => {
  const E = require(enginePath);
  assert.deepEqual(Object.keys(E.LABEL).sort(), ['.', '?', 'B', 'G', 'K', 'O', 'P', 'R', 'Y'].sort());
  assert.equal(new Set(Object.values(E.LABEL)).size, 9);
  assert.ok(read().includes('E.LABEL'));
});

test('M7 시간 제한 없음: 초읽기·제한 시간 코드 없음', () => {
  const html = read();
  const ui = html.slice(0, html.indexOf('/* ENGINE:BEGIN */')) + html.slice(html.indexOf('/* ENGINE:END */'));
  assert.equal(/setInterval|countdown|timeLimit|제한 시간|남은 시간/.test(ui), false);
});

test('M8 엔진 파일은 DOM 을 쓰지 않음', () => {
  const engine = fs.readFileSync(enginePath, 'utf8');
  assert.equal(/\bdocument\b|\bwindow\b|localStorage|addEventListener|querySelector/.test(engine), false);
});

// 검수 1회차 Q1: 제출 버튼 활성·비활성 상태에서 글자색 ≠ 바탕색 (CSS 특이도 계산으로 정적 검사)
// 범위: id·class·태그·:disabled 로 된 단순 선택자와 자손 결합자만 계산. 상속·인라인 스타일은 해당 없음(제출 버튼에 style 속성 없음)
function cascadeFor(html, el, ancestors) {
  const css = html.slice(html.indexOf('<style>') + 7, html.indexOf('</style>')).replace(/\/\*[\s\S]*?\*\//g, '');
  const vars = {};
  for (const m of css.matchAll(/(--[\w-]+)\s*:\s*([^;]+);/g)) vars[m[1]] = m[2].trim();
  const parse = (c) => ({
    tag: (c.match(/^[a-z][\w-]*/i) || [null])[0],
    id: (c.match(/#([\w-]+)/) || [null, null])[1],
    cls: [...c.matchAll(/\.([\w-]+)/g)].map((x) => x[1]),
    pseudo: [...c.matchAll(/:([\w-]+)/g)].map((x) => x[1]),
  });
  const hit = (p, e) => (!p.tag || p.tag === e.tag) && (!p.id || p.id === e.id)
    && p.cls.every((k) => (e.cls || []).includes(k)) && p.pseudo.every((k) => (e.pseudo || []).includes(k));
  const decided = {};
  let order = 0;
  for (const m of css.matchAll(/([^{}]+)\{([^}]*)\}/g)) {
    order += 1;
    for (const sel of m[1].split(',').map((x) => x.trim()).filter(Boolean)) {
      if (sel.startsWith('@') || sel.startsWith(':root')) continue;
      const parts = sel.split(/\s+/).map(parse);
      if (!hit(parts[parts.length - 1], el)) continue;
      let ai = 0; let ok = true;
      for (let i = parts.length - 2; i >= 0; i--) {
        while (ai < ancestors.length && !hit(parts[i], ancestors[ai])) ai++;
        if (ai >= ancestors.length) { ok = false; break; }
        ai++;
      }
      if (!ok) continue;
      const spec = parts.reduce((a, p) => [a[0] + (p.id ? 1 : 0), a[1] + p.cls.length + p.pseudo.length, a[2] + (p.tag ? 1 : 0)], [0, 0, 0]);
      for (const d of m[2].split(';')) {
        const k = d.slice(0, d.indexOf(':')).trim(); const v = d.slice(d.indexOf(':') + 1).trim();
        if (!['color', 'background', 'background-color'].includes(k) || !v) continue;
        const key = k === 'color' ? 'color' : 'background';
        const cur = decided[key];
        const rank = (x) => [x.spec[0], x.spec[1], x.spec[2], x.order];
        const a = rank({ spec, order }); const b = cur ? rank(cur) : null;
        let better = !b;
        if (b) { for (let i = 0; i < 4; i++) { if (a[i] !== b[i]) { better = a[i] > b[i]; break; } if (i === 3) better = true; } }
        if (better) decided[key] = { v, spec, order, sel };
      }
    }
  }
  const res = (x) => (x ? x.v.replace(/var\((--[\w-]+)\)/g, (_, n) => vars[n] || n).toLowerCase() : null);
  return { color: res(decided.color), background: res(decided.background), from: decided };
}

test('M9 제출 버튼: 활성·비활성 모두 글자색 ≠ 바탕색, 활성 바탕 = 잉크색 (검수 1회차 Q1)', () => {
  const html = read();
  const anc = [{ tag: 'div', id: 'actions' }, { tag: 'div', id: 'main' }, { tag: 'div', id: 'app' }, { tag: 'body' }, { tag: 'html' }];
  const on = cascadeFor(html, { tag: 'button', id: 'btn-submit' }, anc);
  const off = cascadeFor(html, { tag: 'button', id: 'btn-submit', pseudo: ['disabled'] }, anc);
  assert.ok(on.color && on.background, '활성 color·background 결정 안 됨');
  assert.notEqual(on.color, on.background, '활성: ' + on.from.color.sel + ' / ' + on.from.background.sel);
  assert.equal(on.background, '#1f1c18', '활성 바탕이 --ink 아님: ' + on.from.background.sel);
  assert.notEqual(off.color, off.background, '비활성: ' + JSON.stringify(off));
});

test('M10 M9 검사가 결함을 실제로 잡음: 수정 전 선택자(#btn-submit)로 되돌린 사본은 실패', () => {
  const bad = read().replace('#actions #btn-submit {', '#btn-submit {');
  const anc = [{ tag: 'div', id: 'actions' }, { tag: 'div', id: 'main' }, { tag: 'div', id: 'app' }, { tag: 'body' }, { tag: 'html' }];
  const on = cascadeFor(bad, { tag: 'button', id: 'btn-submit' }, anc);
  assert.equal(on.color, on.background, '되돌린 사본에서 흰 바탕·흰 글자가 재현되어야 함');
});

// ---------- 메인 결정 D4 (2026-12-07): V7 폐기·C1 제외 표시 ----------
test('MX-D4 V7·C1 화면 상단에 폐기·제외 표시 (판정에 쓰지 않음 명시)', () => {
  const fs2 = require('node:fs');
  const p2 = require('node:path');
  const mix = fs2.readFileSync(p2.join(__dirname, '..', 'mix-solo.html'), 'utf8');
  const dye = fs2.readFileSync(p2.join(__dirname, '..', 'dye-orders.html'), 'utf8');
  assert.match(mix, /id="discard-banner"[^>]*>폐기 · V7[^<]*D4[^<]*판정에 쓰지 않음/);
  assert.match(dye, /id="discard-banner"[^>]*>제외 · C1[^<]*D4/);
});
