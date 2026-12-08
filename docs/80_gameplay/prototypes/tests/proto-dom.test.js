'use strict';
// 화면 코드 동작 테스트 (DOM 대역, 검수 2회차 Q1·Q4·Q8). 브라우저 없이 HTML 인라인 script 를 실행해 탭·버튼 결과를 검사
// 실행: node --test docs/80_gameplay/prototypes/tests/*.test.js
const test = require('node:test');
const assert = require('node:assert/strict');
const path = require('node:path');
const fs = require('node:fs');
const { loadHtml } = require('./_dom-double.js');
const OE = require('../engine/overpaint-engine.js');
const DE = require('../engine/dye-engine.js');

const OVER = path.join(__dirname, '..', 'overpaint-order.html');
const DYE = path.join(__dirname, '..', 'dye-orders.html');
const LV = OE.LEVELS.findIndex((x) => x.id === 'a1');   // 5×5 방울 3, 정답 B(1,4) Y(3,0) R(3,2) (0부터)
const chipEv = (color) => ({ target: { closest: () => ({ getAttribute: () => color }) } });

function openA1(opts) {
  const p = loadHtml(OVER, opts);
  p.el('level-items').click({ target: { closest: () => ({ getAttribute: () => String(LV) }) } });
  return p;
}
function dropAt(p, color, idx) { p.el('chips').click(chipEv(color)); p.tapCell(idx); }
const snap = (p) => p.win.__overpaint.snapshot();

test('D1 불일치 표시: 색 기호는 흐리지 않고(불투명) 불일치 표식은 모서리 배지 (Q8)', () => {
  const html = fs.readFileSync(OVER, 'utf8');
  assert.equal(/\.glyph\s*\{[^}]*opacity/.test(html), false, '.glyph 에 opacity 규칙 없음');
  assert.equal(/\.cell\.dim/.test(html), false, '옛 dim 규칙 제거');
  const mark = /\.mark\s*\{([^}]*)\}/.exec(html)[1];
  assert.match(mark, /right:\s*0/); assert.match(mark, /top:\s*0/);
  assert.ok(+/width:\s*(\d+)%/.exec(mark)[1] <= 40, '배지 폭 칸의 40% 이하');
  const p = openA1();
  dropAt(p, 'B', 0); dropAt(p, 'Y', 15); dropAt(p, 'R', 17);   // B 위치 오류
  assert.equal(snap(p).phase, OE.PHASE.MISMATCH);
  const board = p.el('my-board').innerHTML;
  const cells = board.split('<div class="cell').slice(1);
  const bad = cells.filter((c) => /class="mark"/.test(c));
  assert.ok(bad.length >= 1, '불일치 칸 있음');
  bad.forEach((c) => {
    assert.match(c, /^ mismatch/, '불일치 칸 클래스 = mismatch');
    if (/style="background/.test(c) && !/class="marker/.test(c)) assert.match(c, /<svg class="glyph"/, '색 있는 불일치 칸에 색 기호 그대로');
  });
});

test('D2 되감기 선택: 다른 방울 표식 탭 = 선택 전환, 방울 없는 칸 탭 = 취소, 같은 표식 재탭 = 확정 (Q4, 01 3.1)', () => {
  const p = openA1();
  dropAt(p, 'B', 0); dropAt(p, 'Y', 15); dropAt(p, 'R', 17);
  p.tapCell(0);    // B = 1번째 방울
  assert.match(p.el('feedback').innerHTML, /1번째 방울부터 3개가 칩으로 돌아옴/);
  p.tapCell(17);   // R = 3번째 방울 → 선택 전환
  assert.match(p.el('feedback').innerHTML, /3번째 방울부터 1개가 칩으로 돌아옴/);
  assert.equal(snap(p).state.drops.length, 3, '전환만으로는 되감기 안 됨');
  p.tapCell(24);   // 방울 없는 칸 → 취소
  assert.doesNotMatch(p.el('feedback').innerHTML, /칩으로 돌아옴/);
  p.tapCell(0); p.tapCell(0);   // 같은 표식 두 번 = 확정
  const s = snap(p).state;
  assert.equal(s.drops.length, 0); assert.equal(s.s, 2);
});

test('D3 성공 뒤 "덧칠 다시 보기" = 내 낙하 순서 재생, 정답 열람 기록 안 남음 (Q4)', () => {
  const p = openA1();
  dropAt(p, 'Y', 15); dropAt(p, 'R', 17); dropAt(p, 'B', 9);   // 정답 예시(B→Y→R)와 다른 순서의 정답
  assert.equal(snap(p).phase, OE.PHASE.SUCCESS);
  assert.equal(p.el('btn-answer').textContent, '덧칠 다시 보기');
  p.el('btn-answer').click();
  p.flushTimers();
  assert.match(p.el('mine-title').innerHTML, /내 덧칠 재생<\/b> · 3 \/ 3/);
  const board = p.el('my-board').innerHTML;
  const order = board.split('<div class="cell').slice(1)
    .map((c) => [/data-i="(\d+)"/.exec(c), /class="marker[^"]*"[\s\S]*?<\/svg>(\d+)<\/span>/.exec(c)])
    .filter((x) => x[1]).map((x) => [+x[0][1], +x[1][1]]);
  assert.deepEqual(order.sort((a, b) => a[0] - b[0]), [[9, 3], [15, 1], [17, 2]], '표식 번호 = 내가 놓은 순서');
  const s = snap(p);
  assert.equal(s.state.answerViewed, false);
  assert.equal(s.results.a1, '1등급');
});

test('D4 실패 뒤 "정답 보기" = 풀이기 정답 재생 + 정답 열람 기록 (3.3, 변경 없음 확인)', () => {
  const p = loadHtml(OVER);
  const iU = OE.LEVELS.findIndex((x) => x.S === 1);   // 일 사양 S = 1
  p.el('level-items').click({ target: { closest: () => ({ getAttribute: () => String(iU) }) } });
  p.el('btn-giveup').click();
  p.el('feedback').click({ target: { id: 'btn-giveup-yes' } });
  assert.equal(snap(p).phase, OE.PHASE.FAIL);
  p.el('btn-answer').click();
  p.flushTimers();
  assert.match(p.el('mine-title').innerHTML, /정답 재생<\/b>/);
  assert.equal(snap(p).state.answerViewed, true);
});

test('D5 저장 기록: 판 목록 서명이 다르면 버리고 처음부터, 같으면 이어서 + "처음부터" 버튼, ?fresh=1 은 읽지 않음 (Q1)', () => {
  const old = JSON.stringify({ cur: 5, games: {}, results: { a1: '1등급' } });   // 버전 표시 없는 옛 기록
  let p = loadHtml(OVER, { storage: { 'overpaint-proto-v1': old } });
  assert.equal(p.el('level-no').textContent, '1 / ' + OE.LEVELS.length);
  assert.equal(p.el('resume-note').hidden, false);
  assert.match(p.el('resume-text').textContent, /판 목록이 달라/);

  const sig = OE.LEVELS.map((x) => x.id).join(',');
  const cur = JSON.stringify({ v: 2, sig, cur: 5, games: { [OE.LEVELS[5].id]: OE.newGame(OE.boardOf(OE.LEVELS[5]), OE.LEVELS[5].S) }, results: {} });
  p = loadHtml(OVER, { storage: { 'overpaint-proto-v1': cur } });
  assert.equal(p.el('level-no').textContent, '6 / ' + OE.LEVELS.length);
  assert.match(p.el('resume-text').textContent, /이어서/);
  p.el('btn-fresh-start').click();
  assert.equal(p.el('level-no').textContent, '1 / ' + OE.LEVELS.length);
  assert.equal(p.el('resume-note').hidden, true);

  p = loadHtml(OVER, { url: 'file:///o.html?fresh=1', storage: { 'overpaint-proto-v1': cur } });
  assert.equal(p.el('level-no').textContent, '1 / ' + OE.LEVELS.length);
  assert.match(p.el('resume-text').textContent, /fresh/);

  p = loadHtml(OVER);   // 기록 없음 = 안내 없음
  assert.equal(p.el('resume-note').hidden, true);
});

test('D6 C1 고정 시드: ?seeds= 목록 차례 = 같은 판, #seed= 도 같음, 기기 날짜 무관 (Q1)', () => {
  const p = loadHtml(DYE, { url: 'file:///d.html?seeds=e5-01,e5-02' });
  assert.deepEqual([...p.win.DyeProto.fixedSeeds], ['e5-01', 'e5-02']);
  assert.match(p.el('btn-start-daily').textContent, /고정 시드 판 시작 \(e5-01 외 1개\)/);
  p.el('btn-start-daily').click();
  const s1 = p.win.DyeProto.getState();
  const ref = DE.createGame('e5-01');
  assert.equal(s1.seed, ref.seed);
  assert.deepEqual(JSON.parse(JSON.stringify(s1.grid)), ref.grid);
  assert.match(p.el('seed-label').textContent, /고정 시드 e5-01 \(1\/2\)/);
  let t = 0;
  while (p.win.DyeProto.isRunning() && t < 200000) { t += 400; p.frame(t); }   // 무입력 → 대기줄 초과 종료
  assert.equal(p.win.DyeProto.isRunning(), false);
  assert.match(p.el('btn-again').textContent, /다음 판 \(고정 시드 e5-02\)/);
  p.el('btn-again').click();
  assert.equal(p.win.DyeProto.getState().seed, DE.createGame('e5-02').seed);
  const h = loadHtml(DYE, { url: 'file:///d.html#seed=e5-01' });
  h.el('btn-start-daily').click();
  assert.deepEqual(JSON.parse(JSON.stringify(h.win.DyeProto.getState().grid)), ref.grid);
  const n = loadHtml(DYE, { url: 'file:///d.html?seed=12345' });
  n.el('btn-start-daily').click();
  assert.equal(n.win.DyeProto.getState().seed, 12345);
});

test('D7 C1 시드 입력 칸: 입력값으로 시작, 빈 값은 거부 (Q1)', () => {
  const p = loadHtml(DYE);
  p.el('btn-seed-start').click();
  assert.equal(p.win.DyeProto.isRunning(), false);
  p.el('seed-input').value = ' e5-07 ';
  p.el('btn-seed-start').click();
  assert.equal(p.win.DyeProto.getState().seed, DE.createGame('e5-07').seed);
  assert.match(p.el('seed-label').textContent, /고정 시드 e5-07/);
});

test('D8 C1 시간 정지: 혼합표 열림 = 정지, 틀 사이 경과 500ms 상한, 탭 다시 보임 = 그 사이 시간 버림 (01 8장 정지 행)', () => {
  const p = loadHtml(DYE, { url: 'file:///d.html?seed=e5-01' });
  p.win.__now = 0;
  p.el('btn-start-daily').click();
  p.frame(10000);                       // 10초 멈춤 뒤 첫 틀 → 500ms 만 반영 = 5틱
  assert.equal(p.win.DyeProto.getState().tick, 5);
  p.el('btn-mixtable').click();         // 혼합표 열기 = 정지
  assert.equal(p.win.DyeProto.isPaused(), true);
  for (let t = 10400; t <= 30000; t += 400) p.frame(t);
  assert.equal(p.win.DyeProto.getState().tick, 5, '혼합표 열린 동안 틱 불변');
  p.el('btn-mixtable').click();         // 닫기 = 계속
  assert.equal(p.win.DyeProto.isPaused(), false);
  p.frame(30100);
  assert.equal(p.win.DyeProto.getState().tick, 6);
  p.win.__now = 90000;                  // 탭이 60초 숨겨졌다가 보임 (숨김 동안 그리기 틀 없음)
  (p.doc._h.visibilitychange || []).forEach((f) => f());
  p.frame(90100);
  assert.equal(p.win.DyeProto.getState().tick, 7, '숨김 시간은 버림');
});
