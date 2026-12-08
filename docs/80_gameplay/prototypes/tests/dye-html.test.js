'use strict';
// dye-orders.html 정적 점검: 엔진 사본 일치, 외부 주소 0건, 필수 화면 요소. 실행: node --test docs/80_gameplay/prototypes/tests/
const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');

const htmlPath = path.join(__dirname, '..', 'dye-orders.html');
const enginePath = path.join(__dirname, '..', 'engine', 'dye-engine.js');
const norm = (s) => s.replace(/\r\n/g, '\n').trim();
const read = () => fs.readFileSync(htmlPath, 'utf8');

test('H1 HTML 안 엔진 사본이 엔진 파일과 글자 단위로 일치', () => {
  const html = read();
  const engine = fs.readFileSync(enginePath, 'utf8');
  const a = html.indexOf('/* ENGINE:BEGIN */');
  const b = html.indexOf('/* ENGINE:END */');
  assert.ok(a >= 0 && b > a, 'ENGINE 표식 없음');
  assert.equal(html.indexOf('/* ENGINE:BEGIN */', a + 1), -1, 'BEGIN 표식이 2개 이상');
  assert.equal(norm(html.slice(a + '/* ENGINE:BEGIN */'.length, b)), norm(engine));
});

test('H2 외부 주소 0건: http·https·// 자원 주소, 웹 글꼴, 가져오기, 통신 호출 없음', () => {
  const html = read();
  assert.equal((html.match(/https?:/gi) || []).length, 0, 'http(s): 문자열');
  assert.equal((html.match(/(src|href|action|poster|data)\s*=\s*["']?\s*\/\//gi) || []).length, 0, '// 주소');
  assert.equal((html.match(/url\(\s*["']?\s*(\/\/|[a-z]+:)/gi) || []).length, 0, 'css url()');
  assert.equal((html.match(/@import|@font-face|<link\b|<iframe\b|<script[^>]+src=|\bfetch\(|XMLHttpRequest|WebSocket|sendBeacon|importScripts|EventSource/gi) || []).length, 0);
  assert.equal((html.match(/<img\b|<audio\b|<video\b/gi) || []).length, 0);
});

test('H3 단일 파일: 인라인 script, 전역 DyeEngine 사용, viewport 메타', () => {
  const html = read();
  assert.ok(html.includes('DyeEngine'));
  assert.ok(/<meta name="viewport"/.test(html));
  assert.ok(/<html lang="ko">/.test(html));
});

test('H4 필수 화면 요소: 판, 대기줄, 남은 시간, 점수, 배수, 혼합표, 종료 화면, 다시 하기 3종, 번짐 캔버스', () => {
  const html = read();
  for (const id of ['board', 'queue', 'time-bar', 'time-text', 'score', 'mult', 'preview', 'btn-mixtable', 'mixtable',
    'start-screen', 'btn-start-daily', 'btn-start-random', 'end-screen', 'end-score', 'end-reason',
    'btn-again', 'btn-same-seed', 'btn-daily', 'fx', 'seed-label', 'history']) {
    assert.ok(html.includes('id="' + id + '"'), id);
  }
});

test('H5 조작: 포인터 이벤트 4종으로 통일, 판에 touch-action none, 터치·마우스 전용 이벤트 미사용', () => {
  const html = read();
  for (const ev of ['pointerdown', 'pointermove', 'pointerup', 'pointercancel']) assert.ok(html.includes(ev), ev);
  assert.ok(/touch-action:\s*none/.test(html));
  assert.equal((html.match(/touchstart|touchmove|mousedown|mousemove/g) || []).length, 0);
});

test('H6 색 외 구분: 7색 전부에 기호와 이름이 정의됨', () => {
  const html = read();
  const m = html.match(/var SYMBOLS = \{([\s\S]*?)\};/);
  assert.ok(m, 'SYMBOLS 표 없음');
  for (const k of ['1:', '2:', '3:', '4:', '5:', '6:', '7:']) assert.ok(m[1].includes(k), k);
  assert.ok(html.includes('COLOR_NAMES'));
});

test('H7 엔진 밖 화면 코드는 규칙을 다시 구현하지 않음: 혼합·점수는 엔진 호출만', () => {
  const html = read();
  const ui = html.slice(html.indexOf('/* ENGINE:END */'));
  assert.ok(ui.includes('E.applyStroke('));
  assert.ok(ui.includes('E.deliver('));
  assert.ok(ui.includes('E.tick('));
  assert.ok(ui.includes('E.createGame('));
  assert.equal((ui.match(/BASE_SCORE\s*=|\.score\s*\+=|\.mult\s*=/g) || []).length, 0);
});
