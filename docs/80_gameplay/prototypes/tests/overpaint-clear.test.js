'use strict';
// 덧칠 클리어 순간 (메인 결정 D5, 05_verdict 3장 #2·#3·#7, 검수 3회차 Q3 시험용 버튼)
// 테스트 이름 접두어 CM (Clear Moment) = 구 C1~C11 (검수 4회차 수정 목록 #23: 컨셉명 C1 과 혼동 방지)
// 테스트 먼저 작성 → 구현. 실행: node --test docs/80_gameplay/prototypes/tests/*.test.js
const test = require('node:test');
const assert = require('node:assert/strict');
const path = require('node:path');
const fs = require('node:fs');
const { loadHtml } = require('./_dom-double.js');
const OE = require('../engine/overpaint-engine.js');

const OVER = path.join(__dirname, '..', 'overpaint-order.html');
const LV = OE.LEVELS.findIndex((x) => x.id === 'a1');   // 정답 Y(3,0) → R(3,2) → B(1,4) (0부터)
const chipEv = (color) => ({ target: { closest: () => ({ getAttribute: () => color }) } });

// Web Audio 대역: 만든 발진기의 주파수·시작 시각을 기록
function audioDouble() {
  const log = { ctx: 0, osc: [], gain: [] };
  function AC() {
    log.ctx++;
    this.currentTime = 0; this.state = 'running'; this.destination = {};
    this.resume = () => Promise.resolve();
    this.createOscillator = () => {
      const o = { type: '', frequency: { value: 0, setValueAtTime(v) { o.frequency.value = v; } },
        connect: () => {}, start: (t) => { o.t0 = t; }, stop: (t) => { o.t1 = t; } };
      log.osc.push(o);
      return o;
    };
    this.createGain = () => {
      const g = { peak: null, gain: { value: 1, setValueAtTime() {}, linearRampToValueAtTime(v) { g.peak = v; }, exponentialRampToValueAtTime() {} }, connect: () => {} };
      log.gain.push(g);   // 음량 최고값(peak) 기록 (검수 4회차 수정 목록 #10)
      return g;
    };
  }
  return { AC, log };
}
function openA1(opts) {
  const p = loadHtml(OVER, opts);
  p.el('level-items').click({ target: { closest: () => ({ getAttribute: () => String(LV) }) } });
  return p;
}
function dropAt(p, color, idx) { p.el('chips').click(chipEv(color)); p.tapCell(idx); }
const solveA1 = (p) => { dropAt(p, 'Y', 15); dropAt(p, 'R', 17); dropAt(p, 'B', 9); };

test('CM1 starsOf: 되감기 0번 = 별 3, 1번 = 별 2, 2번 이상 = 별 1, 성공 전 = null (05 3장 #3, 시간 기준 없음)', () => {
  const b = OE.boardOf(OE.LEVELS[LV]);
  const st = OE.newGame(b, 3);
  assert.equal(OE.starsOf(b, st), null);
  const win = { drops: [{ color: 'Y', r: 3, c: 0 }, { color: 'R', r: 3, c: 2 }, { color: 'B', r: 1, c: 4 }] };
  for (const [u, s] of [[0, 3], [1, 2], [2, 1], [3, 1]]) assert.equal(OE.starsOf(b, Object.assign({}, st, win, { u })), s, 'u=' + u);
});

test('CM2 ahaOf: 전 판 열쇠 방울 = 판의 색 1개, 칸 = 목표판의 그 색 보이는 칸, need ≥ 1 판은 규칙 "순서" (05 4.1 #4 aha_color·aha_cells)', () => {
  for (const lv of OE.LEVELS) {
    const b = OE.boardOf(lv);
    const a = OE.ahaOf(b);
    assert.ok(b.colors.includes(a.color), lv.id);
    const cells = b.target.map((v, i) => (v === a.color ? i : -1)).filter((i) => i >= 0);
    assert.deepEqual(a.cells.map(([r, c]) => r * b.n + c), cells, lv.id + ' 칸');
    if (lv.need >= 1) assert.equal(a.rule, OE.RULES.order, lv.id + ' need ' + lv.need);
    else assert.ok([OE.RULES.order, '마지막 확정'].includes(a.rule), lv.id);
  }
});

test('CM3 clearMoment: 떨어진 순서 그대로, 열쇠 방울 번호, 음 높이 단조 상승, 전체 2초 이내', () => {
  const b = OE.boardOf(OE.LEVELS[LV]);
  let st = OE.newGame(b, 3);
  assert.equal(OE.clearMoment(b, st), null, '성공 전 null');
  for (const [c, r, k] of [['Y', 3, 0], ['R', 3, 2], ['B', 1, 4]]) st = OE.drop(b, st, c, r, k).state;
  const m = OE.clearMoment(b, st);
  assert.deepEqual(m.seq.map((d) => d.color), ['Y', 'R', 'B']);
  assert.equal(m.seq[m.key - 1].color, OE.ahaOf(b).color, '열쇠 번호 → 색');
  assert.equal(m.stars, 3);
  assert.equal(m.tones.length, 3);
  for (let i = 1; i < m.tones.length; i++) assert.ok(m.tones[i] > m.tones[i - 1], '상승 ' + i);
  assert.ok(m.stepMs * m.seq.length + m.toneMs <= 2000, '2초 이내');
});

test('CM4 화면: 성공 순간 재번짐 시작 → 단계마다 방울 1개씩, 끝나면 열쇠 방울 강조 + 별 3 문구', () => {
  const a = audioDouble();
  const p = openA1({ globals: { AudioContext: a.AC } });
  solveA1(p);
  assert.match(p.el('mine-title').innerHTML, /클리어/, '재번짐 제목');
  const n = p.flushTimers(50);
  assert.ok(n >= 3, '단계 타이머 3개 이상: ' + n);
  const board = p.el('my-board').innerHTML;
  assert.equal((board.match(/class="marker[^"]*\bkey\b/g) || []).length, 1, '열쇠 방울 표식 1개');
  const fb = p.el('feedback').innerHTML;
  assert.match(fb, /★★★/);
  assert.match(fb, /되감기 0번/);
  assert.match(fb, /열쇠 방울/);
  assert.equal(p.el('btn-next').hidden, false, '다음 판 버튼 표시');
});

test('CM5 화면: 상승음 = 방울 수만큼 발진기, 주파수 단조 상승, 시작 시각 오름차순 (Web Audio)', () => {
  const a = audioDouble();
  const p = openA1({ globals: { AudioContext: a.AC } });
  solveA1(p);
  p.flushTimers(50);
  assert.equal(a.log.ctx, 1, '오디오 문맥 1개');
  assert.equal(a.log.osc.length, 3);
  for (let i = 1; i < 3; i++) {
    assert.ok(a.log.osc[i].frequency.value > a.log.osc[i - 1].frequency.value, '주파수 ' + i);
    assert.ok(a.log.osc[i].t0 >= a.log.osc[i - 1].t0, '시각 ' + i);
  }
  // 열쇠 방울 음만 음량 2배 (01 3.5 순서 2): a1 = need 0 → 마지막 확정 색, 입력 순서 Y·R·B 에서의 번호
  const key = ['Y', 'R', 'B'].indexOf(OE.ahaOf(OE.boardOf(OE.LEVELS[LV])).color) + 1;
  assert.ok(key >= 1, '열쇠 방울 번호');
  assert.equal(a.log.gain.length, 3, '음마다 gain 1개');
  a.log.gain.forEach((g, i) => assert.equal(g.peak, i + 1 === key ? 0.2 : 0.1, 'gain ' + i));
});

test('CM6 화면: 되감기 1번 뒤 성공 = 별 2 (★★☆), 오디오 없는 환경에서도 오류 없음', () => {
  const p = openA1();   // AudioContext 없음
  dropAt(p, 'Y', 15); dropAt(p, 'R', 17); dropAt(p, 'B', 0);   // B 오답 → 불일치
  p.tapCell(0); p.tapCell(0);                                   // B 되감기 확정
  dropAt(p, 'B', 9);
  p.flushTimers(50);
  assert.equal(p.win.__overpaint.snapshot().phase, OE.PHASE.SUCCESS);
  assert.match(p.el('feedback').innerHTML, /★★☆/);
  assert.match(p.el('feedback').innerHTML, /되감기 1번/);
});

test('CM7 재번짐 중 판 이동·다시 보기 → 타이머 정리, 다음 판 버튼은 재번짐 중에도 표시', () => {
  const p = openA1();
  solveA1(p);
  assert.equal(p.el('btn-next').hidden, false, '재번짐 중에도 다음 판 누를 수 있음');
  p.el('btn-next').click();
  p.flushTimers(50);
  assert.notEqual(p.win.__overpaint.snapshot().level, 'a1');
  assert.doesNotMatch(p.el('mine-title').innerHTML, /클리어/);
});

test('CM8 360px: 다음 판 버튼 화면 고정 규칙 (759px 이하 position: fixed + 하단), 본문 하단 여백 확보 (05 3장 #7)', () => {
  const html = fs.readFileSync(OVER, 'utf8');
  const m = /@media \(max-width: 759px\) \{([\s\S]*?)\n  \}/.exec(html);
  assert.ok(m, '759px 이하 규칙 묶음');
  assert.match(m[1], /#btn-next\s*\{[^}]*position:\s*fixed/);
  assert.match(m[1], /#btn-next\s*\{[^}]*bottom:/);
  assert.match(m[1], /#app\.cleared\s*\{[^}]*padding-bottom/);
  const p = openA1();
  solveA1(p);
  assert.equal(p.doc.querySelector('#app').classList.contains('cleared') || p.el('app').classList.contains('cleared'), true, '성공 시 cleared 클래스');
});

test('CM9 시험용 초기화 버튼 2개: 기본 숨김, 주소 ?debug=1 일 때만 표시 (검수 3회차 Q3·Q10)', () => {
  const p = loadHtml(OVER);
  assert.equal(p.el('btn-reset').hidden, true);
  assert.equal(p.el('btn-reset-all').hidden, true);
  const q = loadHtml(OVER, { url: 'file:///proto.html?debug=1' });
  assert.equal(q.el('btn-reset').hidden, false);
  assert.equal(q.el('btn-reset-all').hidden, false);
});

test('CM10 움직임 줄이기 설정: 재번짐 단계 없이 곧바로 결과(열쇠 강조·별) 표시, 상승음은 유지 (검수 4회차 수정 목록 #8)', () => {
  const a = audioDouble();
  const p = loadHtml(OVER, { globals: { AudioContext: a.AC, matchMedia: (q) => ({ matches: /reduce/.test(q), addEventListener() {} }) } });
  p.el('level-items').click({ target: { closest: () => ({ getAttribute: () => String(LV) }) } });
  solveA1(p);
  assert.match(p.el('feedback').innerHTML, /★★★/);
  assert.equal((p.el('my-board').innerHTML.match(/\bkey\b/g) || []).length >= 1, true);
  assert.equal(a.log.osc.length, 3, '움직임 줄이기 = 소리 유지 (방울 수만큼 음)');
});

test('CM11 칸↔빈칸 경계 (검수 3회차 Q8): 색 칸에 잉크 외곽선, 잉크 대비 = 빈칸·6색 모두 3:1 이상 (색끼리 대비 부족 보완)', () => {
  const SY = require('../engine/symbols.js');
  const html = fs.readFileSync(OVER, 'utf8');
  const rule = /\.cell\[style\^="background"\]\s*\{([^}]*)\}/.exec(html);
  assert.ok(rule, '색 칸 외곽선 규칙');
  assert.match(rule[1], /outline:\s*2px solid var\(--ink\)/);
  const ink = /--ink:\s*(#[0-9a-f]{6})/.exec(html)[1];
  const blank = /--blank:\s*(#[0-9a-f]{6})/.exec(html)[1];
  assert.ok(SY.contrast(ink, blank) >= 3, '잉크 ↔ 빈칸');
  for (const m of html.matchAll(/([RBYGPO]): \{ name: '[^']+', hex: '(#[0-9a-f]+)'/g)) {
    assert.ok(SY.contrast(ink, m[2]) >= 3, m[1] + ' 잉크 대비 ' + SY.contrast(ink, m[2]).toFixed(2));
  }
});
