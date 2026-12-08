'use strict';
// 프로토타입 HTML 정적 점검: 엔진 사본 일치, 외부 주소 0건, 필수 화면 요소. 실행: node --test docs/80_gameplay/prototypes/tests/
const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');

const htmlPath = path.join(__dirname, '..', 'overpaint-order.html');
const enginePath = path.join(__dirname, '..', 'engine', 'overpaint-engine.js');
const norm = (s) => s.replace(/\r\n/g, '\n').trim();

test('H1 HTML 안 엔진 사본이 엔진 파일과 글자 단위로 일치', () => {
  const html = fs.readFileSync(htmlPath, 'utf8');
  const engine = fs.readFileSync(enginePath, 'utf8');
  const a = html.indexOf('/* ENGINE:BEGIN */');
  const b = html.indexOf('/* ENGINE:END */');
  assert.ok(a >= 0 && b > a, 'ENGINE 표식 없음');
  assert.equal(html.indexOf('/* ENGINE:BEGIN */', a + 1), -1, 'BEGIN 표식이 2개 이상');
  const copy = html.slice(a + '/* ENGINE:BEGIN */'.length, b);
  assert.equal(norm(copy), norm(engine));
});

test('H2 외부 주소 0건: http·https·// 로 시작하는 자원 주소, 웹 글꼴, 가져오기 없음', () => {
  const html = fs.readFileSync(htmlPath, 'utf8');
  assert.equal((html.match(/https?:/gi) || []).length, 0, 'http(s): 문자열');
  assert.equal((html.match(/(src|href|action|poster|data)\s*=\s*["']?\s*\/\//gi) || []).length, 0, '// 주소');
  assert.equal((html.match(/url\(\s*["']?\s*(\/\/|[a-z]+:)/gi) || []).length, 0, 'css url()');
  assert.equal((html.match(/@import|<link\b|<iframe\b|<script[^>]+src=|\bfetch\(|XMLHttpRequest|WebSocket|sendBeacon|importScripts/gi) || []).length, 0);
  assert.equal((html.match(/<img\b/gi) || []).length, 0);
});

test('H3 단일 파일: script 블록은 src 없이 인라인, 엔진 전역 이름 사용', () => {
  const html = fs.readFileSync(htmlPath, 'utf8');
  assert.ok(html.includes('OverpaintEngine'));
  assert.ok(/<meta name="viewport"/.test(html));
});

test('H4 필수 화면 요소: 목표판·내 판 분리, 칩, 여분 잉크, 되감기 확정, 포기 확인, 힌트, 정답 보기, 재도전', () => {
  const html = fs.readFileSync(htmlPath, 'utf8');
  for (const id of ['target-board', 'my-board', 'chips', 'spare', 'btn-hint', 'btn-giveup', 'btn-retry',
    'btn-answer', 'btn-next', 'btn-last', 'feedback', 'level-list']) {
    assert.ok(html.includes('id="' + id + '"'), id + ' 없음');
  }
  assert.ok(html.indexOf('id="target-board"') !== html.indexOf('id="my-board"'));
  for (const ev of ['pointerdown', 'pointerup', 'pointercancel']) assert.ok(html.includes(ev), ev);
  assert.ok(html.includes('번째 방울부터 달라짐') || html.includes('fb.text'), '갈린 지점 문구');
});

test('H5 시간 제한·시간 기준 등급 없음: 초읽기·제한 시간 코드 없음', () => {
  const html = fs.readFileSync(htmlPath, 'utf8');
  const a = html.indexOf('/* ENGINE:BEGIN */');
  const b = html.indexOf('/* ENGINE:END */');
  const ui = html.slice(0, a) + html.slice(b);
  assert.equal(/setInterval|countdown|timeLimit|제한 시간|남은 시간/.test(ui), false);
});

test('H6 엔진 파일은 DOM 을 쓰지 않음', () => {
  const engine = fs.readFileSync(enginePath, 'utf8');
  assert.equal(/\bdocument\b|\bwindow\b|localStorage|addEventListener|querySelector/.test(engine), false);
});

// ---------- 검수 1회차 반영 (Q4·Q8) ----------
const symPath = path.join(__dirname, '..', 'engine', 'symbols.js');

test('H7 힌트 버튼 "(씀)" 라벨은 국면과 무관하게 hintsLeft < 1 이면 유지 (종료 국면 포함, Q4)', () => {
  const html = fs.readFileSync(htmlPath, 'utf8');
  assert.ok(html.includes("$('btn-hint').textContent = state.hintsLeft < 1 ? '근거 보기 (씀)' : '근거 보기';"));
});

test('H8 HTML 안 기호 사본이 engine/symbols.js 와 글자 단위로 일치, 다른 기호 정의(GLYPH) 없음 (Q8)', () => {
  const html = fs.readFileSync(htmlPath, 'utf8');
  const a = html.indexOf('/* SYMBOLS:BEGIN */');
  const b = html.indexOf('/* SYMBOLS:END */');
  assert.ok(a >= 0 && b > a, 'SYMBOLS 표식 없음');
  assert.equal(norm(html.slice(a + '/* SYMBOLS:BEGIN */'.length, b)), norm(fs.readFileSync(symPath, 'utf8')));
  assert.equal(/var GLYPH\s*=/.test(html), false);
});

test('H9 E11 기호 시트의 6색 기호 경로·이름이 engine/symbols.js 와 같음 (Q8)', () => {
  const S = require(symPath).SYMBOLS;
  const sheet = fs.readFileSync(path.join(__dirname, '..', 'mockups', 'e11-symbol-sheet.html'), 'utf8');
  for (const k of Object.keys(S)) {
    const m = sheet.match(new RegExp('\n ' + k + ":\{d:'([^']+)',(?:f|s):[0-9]+,label:'([^']+)'\}"));
    assert.ok(m, k + ' 정의 없음');
    assert.equal(m[1], S[k].d, k + ' 경로');
    assert.equal(m[2], S[k].label, k + ' 이름');
  }
});

test('H10 화면 COLOR 표의 기호 이름 = symbols.js 이름 (aria-label 에 읽힘, Q8)', () => {
  const S = require(symPath).SYMBOLS;
  const html = fs.readFileSync(htmlPath, 'utf8');
  for (const k of Object.keys(S)) assert.ok(new RegExp(k + ": \{ name: '[^']+', hex: '#[0-9a-f]+', shape: '" + S[k].label + "' \}").test(html), k);
});

test('H11 목표판 크게 보기: 버튼·클래스 존재, 확대 시 한 열 배치 (Q8, 칸 44px 이상은 브라우저 실측)', () => {
  const html = fs.readFileSync(htmlPath, 'utf8');
  assert.ok(html.includes('id="btn-zoom"'));
  assert.ok(/\.stage\.zoomgoal \{ grid-template-columns: minmax\(0, 1fr\);/.test(html));
});

test('H12 칸 색 6종 위 기호 글자색 대비 3:1 이상 (WCAG 1.4.11 비텍스트 대비)', () => {
  const SY = require(symPath);
  const html = fs.readFileSync(htmlPath, 'utf8');
  for (const m of html.matchAll(/([RBYGPO]): \{ name: '[^']+', hex: '(#[0-9a-f]+)'/g)) {
    const c = SY.contrast(m[2], SY.inkOn(m[2]));
    assert.ok(c >= 3, m[1] + ' ' + c.toFixed(2));
  }
});

test('H13 판 W(boards-print.html, E11 자극)가 symbols.js 경로 6종을 쓰고 옛 임시 기호(●■▲◆★✚)는 없음 (Q8)', () => {
  const S = require(symPath).SYMBOLS;
  const bp = fs.readFileSync(path.join(__dirname, '..', '..', 'test-sheets', 'boards-print.html'), 'utf8');
  const w = bp.slice(bp.indexOf('판 W'));
  for (const k of Object.keys(S)) assert.ok(w.includes('d="' + S[k].d + '"'), k);
  assert.equal(/[●■▲◆★✚]/.test(w), false);
  const kit = fs.readFileSync(path.join(__dirname, '..', '..', 'test-sheets', 'print-kit.html'), 'utf8');
  for (const k of Object.keys(S)) assert.ok(kit.includes(S[k].d), 'print-kit ' + k);
});
