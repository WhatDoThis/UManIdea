'use strict';
// 덧칠 순서 규칙 엔진 테스트 (규칙·상태 전이). 실행: node --test docs/80_gameplay/prototypes/tests/
// 조항 번호는 docs/80_gameplay/members/01_overpaint-rules-prototype.md 2장·5장의 조항 번호(R1~R14)와 같음
const test = require('node:test');
const assert = require('node:assert/strict');
const path = require('node:path');
const E = require(path.join(__dirname, '..', 'engine', 'overpaint-engine.js'));

// 좌표는 문서 표기(1부터)로 적고 엔진 표기(0부터)로 바꿈
const D = (color, r, c) => ({ color, r: r - 1, c: c - 1 });
const at = (board, grid, r, c) => grid[(r - 1) * board.n + (c - 1)];

const EX6 = E.parseBoard([
  '. . G . . .',
  'O G G G . .',
  'O R G B B .',
  'O Y Y B . .',
  '. . P P P .',
  '. . . P . .',
]);
const RIGHT = [D('O', 3, 1), D('R', 3, 3), D('Y', 4, 3), D('P', 5, 4), D('B', 3, 4), D('G', 2, 3)];
const WRONG_POS = [D('O', 3, 1), D('R', 3, 2), D('Y', 4, 3), D('P', 5, 4), D('B', 3, 4), D('G', 2, 3)];
const WRONG_ORD = [D('O', 3, 1), D('R', 3, 3), D('Y', 4, 3), D('B', 3, 4), D('P', 5, 4), D('G', 2, 3)];
const FREE_ORD = [D('P', 5, 4), D('O', 3, 1), D('R', 3, 3), D('Y', 4, 3), D('B', 3, 4), D('G', 2, 3)];

function play(board, S, drops) {
  let st = E.newGame(board, S);
  for (const d of drops) {
    const res = E.drop(board, st, d.color, d.r, d.c);
    assert.equal(res.ok, true, '낙하 실패: ' + JSON.stringify(d) + ' ' + res.error);
    st = res.state;
  }
  return st;
}

// ---------- R1 확산 ----------
test('R1 십자 확산: 가운데 방울은 5칸', () => {
  const g = E.paint(3, [D('R', 2, 2)]);
  assert.deepEqual(g, [null, 'R', null, 'R', 'R', 'R', null, 'R', null]);
});

test('R1 판 밖 잘림: 모서리 3칸, 변 4칸', () => {
  assert.equal(E.paint(5, [D('R', 1, 1)]).filter(Boolean).length, 3);
  assert.equal(E.paint(5, [D('R', 1, 3)]).filter(Boolean).length, 4);
  assert.equal(E.paint(5, [D('R', 5, 5)]).filter(Boolean).length, 3);
  assert.equal(E.cross(5, 0, 0).length, 3);
  assert.equal(E.cross(5, 2, 2).length, 5);
});

// ---------- R2 덮임 ----------
test('R2 덮임 순서: 나중 잉크가 겹친 칸을 덮고 혼합은 없음', () => {
  const a = E.paint(3, [D('R', 2, 2), D('B', 2, 3)]);
  const b = E.paint(3, [D('B', 2, 3), D('R', 2, 2)]);
  assert.equal(a[4], 'B');
  assert.equal(a[5], 'B');
  assert.equal(b[4], 'R');
  assert.equal(b[5], 'R');
  for (const v of a.concat(b)) assert.ok(v === null || v === 'R' || v === 'B');
});

test('R2 6x6 예시 판: 정답 순서로 결과판 재현, (3,3)은 4층', () => {
  assert.deepEqual(E.paint(6, RIGHT), EX6.target);
  const layers = E.layerGrid(6, RIGHT);
  assert.equal(at(EX6, layers, 3, 3), 4);
  assert.equal(E.maxLayers(6, RIGHT), 4);
  assert.equal(EX6.target.filter(Boolean).length, 18);
});

// ---------- R3 낙하 조건 ----------
test('R3 낙하: 색당 1개, 한 칸에 방울 1개, 판 밖 불가', () => {
  let st = play(EX6, 3, [D('O', 3, 1)]);
  assert.equal(E.drop(EX6, st, 'O', 0, 0).ok, false, '같은 색 두 번');
  assert.equal(E.drop(EX6, st, 'R', 2, 0).ok, false, '방울이 있는 칸');
  assert.equal(E.drop(EX6, st, 'R', 6, 0).ok, false, '판 밖');
  assert.equal(E.drop(EX6, st, 'X', 0, 0).ok, false, '없는 색');
  // 방울이 없는 칸이면 물든 칸에도 놓을 수 있음
  assert.equal(E.drop(EX6, st, 'R', 1, 0).ok, true);
  // 원래 상태는 바뀌지 않음(순수 함수)
  assert.equal(st.drops.length, 1);
});

// ---------- R4 상태 전이표 전 행 ----------
test('R4 전이 "진행": n < K, s >= 1 → 낙하·되감기·포기 허용, 낙하는 n+1 이고 s 불변', () => {
  let st = E.newGame(EX6, 3);
  assert.equal(E.phase(EX6, st), E.PHASE.PROGRESS);
  assert.deepEqual(E.allowedActions(EX6, st), ['drop', 'giveup', 'hint']);
  st = E.drop(EX6, st, 'O', 2, 0).state;
  assert.equal(st.drops.length, 1);
  assert.equal(st.s, 3);
  assert.equal(E.phase(EX6, st), E.PHASE.PROGRESS);
  assert.deepEqual(E.allowedActions(EX6, st), ['drop', 'rewind', 'giveup', 'hint']);
});

test('R4 전이 "진행(여분 없음)": n < K, s = 0 → 낙하·포기만, 되감기 불가', () => {
  let st = play(EX6, 1, [D('O', 3, 1), D('R', 3, 2)]);
  st = E.rewind(EX6, st, 'R').state;
  assert.equal(st.s, 0);
  assert.equal(E.phase(EX6, st), E.PHASE.NOSPARE);
  assert.deepEqual(E.allowedActions(EX6, st), ['drop', 'giveup', 'hint']);
  assert.equal(E.rewind(EX6, st, 'O').ok, false);
  const next = E.drop(EX6, st, 'R', 2, 2).state;
  assert.equal(next.drops.length, 2);
  assert.equal(E.phase(EX6, next), E.PHASE.NOSPARE);
});

test('R4 전이 "판정": n = K 가 되는 낙하에서만 평가되고 그 전에는 실패·성공이 선언되지 않음', () => {
  let st = E.newGame(EX6, 0);
  for (let i = 0; i < WRONG_POS.length; i++) {
    const d = WRONG_POS[i];
    st = E.drop(EX6, st, d.color, d.r, d.c).state;
    if (i < WRONG_POS.length - 1) assert.equal(E.phase(EX6, st), E.PHASE.NOSPARE);
  }
  assert.equal(E.phase(EX6, st), E.PHASE.FAIL);
});

test('R4 전이 "불일치 표시": n = K, 불일치, s >= 1 → 되감기·포기만', () => {
  const st = play(EX6, 2, WRONG_POS);
  assert.equal(E.phase(EX6, st), E.PHASE.MISMATCH);
  assert.deepEqual(E.allowedActions(EX6, st), ['rewind', 'giveup']);
  assert.equal(E.useHint(EX6, st).ok, false, '불일치 표시에서는 힌트 불가');
  assert.equal(E.drop(EX6, st, 'R', 0, 0).ok, false);
  const back = E.rewind(EX6, st, 'R').state;
  assert.equal(back.s, 1);
  assert.equal(E.phase(EX6, back), E.PHASE.PROGRESS);
});

test('R4 전이 "불일치 표시 → 되감기로 s = 0 → 다음 판정 불일치면 실패"', () => {
  let st = play(EX6, 1, WRONG_POS);
  assert.equal(E.phase(EX6, st), E.PHASE.MISMATCH);
  st = E.rewind(EX6, st, 'G').state;
  assert.equal(E.phase(EX6, st), E.PHASE.NOSPARE);
  st = E.drop(EX6, st, 'G', 1, 2).state;
  assert.equal(E.phase(EX6, st), E.PHASE.FAIL);
});

test('R4 전이 "성공": 일치하면 종료, 허용 행동은 다음 판뿐', () => {
  const st = play(EX6, 3, RIGHT);
  assert.equal(E.phase(EX6, st), E.PHASE.SUCCESS);
  assert.deepEqual(E.allowedActions(EX6, st), ['next']);
  assert.equal(E.rewind(EX6, st, 'G').ok, false);
  assert.equal(E.giveUp(EX6, st).ok, false);
});

test('R4 전이 "실패": 종료, 허용 행동은 재도전·정답 보기', () => {
  const st = play(EX6, 0, WRONG_ORD);
  assert.equal(E.phase(EX6, st), E.PHASE.FAIL);
  assert.deepEqual(E.allowedActions(EX6, st), ['retry', 'answer']);
  assert.equal(E.drop(EX6, st, 'R', 0, 0).ok, false);
  assert.equal(E.rewind(EX6, st, 'G').ok, false);
});

test('R4 전이 "포기": 진행·진행(여분 없음)·불일치 표시 어디서든 실패로', () => {
  const a = E.giveUp(EX6, E.newGame(EX6, 3)).state;
  const b = E.giveUp(EX6, E.newGame(EX6, 0)).state;
  const c = E.giveUp(EX6, play(EX6, 2, WRONG_POS)).state;
  for (const st of [a, b, c]) assert.equal(E.phase(EX6, st), E.PHASE.FAIL);
});

// ---------- R5 실패 판정식 ----------
test('R5 실패 판정식: (n = K 이고 내 판 ≠ 목표판 이고 s = 0) 또는 포기', () => {
  const cases = [
    { st: play(EX6, 0, WRONG_POS), fail: true },   // n=K, 불일치, s=0
    { st: play(EX6, 1, WRONG_POS), fail: false },  // n=K, 불일치, s=1
    { st: play(EX6, 0, RIGHT), fail: false },      // n=K, 일치, s=0
    { st: play(EX6, 0, WRONG_POS.slice(0, 5)), fail: false }, // n<K, s=0
    { st: E.giveUp(EX6, play(EX6, 3, RIGHT.slice(0, 2))).state, fail: true }, // 포기
  ];
  for (const { st, fail } of cases) {
    const n = st.drops.length;
    const same = E.sameGrid(E.paint(EX6.n, st.drops), EX6.target);
    const formula = (n === EX6.K && !same && st.s === 0) || st.gaveUp;
    assert.equal(formula, fail);
    assert.equal(E.phase(EX6, st) === E.PHASE.FAIL, fail);
  }
});

// ---------- R6 되감기 ----------
test('R6 되감기: 고른 방울과 그 뒤 방울이 모두 칩으로 복귀, s-1', () => {
  const st = play(EX6, 3, RIGHT.slice(0, 5));
  assert.deepEqual(E.rewindPreview(st, 'Y'), ['Y', 'P', 'B']);
  const res = E.rewind(EX6, st, 'Y');
  assert.equal(res.ok, true);
  assert.deepEqual(res.state.drops.map((d) => d.color), ['O', 'R']);
  assert.equal(res.state.s, 2);
  assert.deepEqual(E.chipsLeft(EX6, res.state), ['B', 'G', 'P', 'Y']);
  // 돌아온 색은 다시 놓을 수 있고 낙하는 무료
  const again = E.drop(EX6, res.state, 'Y', 3, 2);
  assert.equal(again.ok, true);
  assert.equal(again.state.s, 2);
});

test('R6 되감기: s = 0 이면 불가, 놓지 않은 색은 불가, 마지막 방울만 되감아도 여분 1', () => {
  const st0 = play(EX6, 0, RIGHT.slice(0, 3));
  assert.equal(E.rewind(EX6, st0, 'Y').ok, false);
  const st = play(EX6, 2, RIGHT.slice(0, 3));
  assert.equal(E.rewind(EX6, st, 'G').ok, false);
  const one = E.rewind(EX6, st, 'Y').state;
  assert.equal(one.drops.length, 2);
  assert.equal(one.s, 1);
});

test('R6 낙하 뒤 무료 물리기 없음: 방울을 줄이는 행동은 되감기 하나뿐', () => {
  const st = play(EX6, 3, RIGHT.slice(0, 2));
  assert.deepEqual(E.allowedActions(EX6, st), ['drop', 'rewind', 'giveup', 'hint']);
  assert.equal(typeof E.undo, 'undefined');
});

// ---------- R7 등급 ----------
test('R7 등급: u = 0 → 1등급, u = 1 → 2등급, u >= 2 → 3등급', () => {
  assert.equal(E.gradeOf(0), 1);
  assert.equal(E.gradeOf(1), 2);
  assert.equal(E.gradeOf(2), 3);
  assert.equal(E.gradeOf(3), 3);
  const g1 = play(EX6, 3, RIGHT);
  assert.equal(E.usedSpare(g1), 0);
  assert.equal(E.grade(EX6, g1).grade, 1);
  let st = play(EX6, 3, WRONG_POS);
  st = E.rewind(EX6, st, 'R').state;
  for (const d of RIGHT.slice(1)) st = E.drop(EX6, st, d.color, d.r, d.c).state;
  assert.equal(E.phase(EX6, st), E.PHASE.SUCCESS);
  assert.equal(E.usedSpare(st), 1);
  assert.equal(E.grade(EX6, st).grade, 2);
  let st3 = play(EX6, 3, RIGHT.slice(0, 3));
  st3 = E.rewind(EX6, st3, 'Y').state;
  st3 = E.drop(EX6, st3, 'Y', 3, 2).state;
  st3 = E.rewind(EX6, st3, 'Y').state;
  for (const d of RIGHT.slice(2)) st3 = E.drop(EX6, st3, d.color, d.r, d.c).state;
  assert.equal(E.usedSpare(st3), 2);
  assert.equal(E.grade(EX6, st3).grade, 3);
});

test('R7 등급: 성공이 아니면 등급 없음, 연습 판(여분 무제한)은 "연습"', () => {
  assert.equal(E.grade(EX6, play(EX6, 3, WRONG_POS)), null);
  const pr = play(EX6, null, RIGHT);
  assert.equal(pr.s, null);
  assert.equal(E.phase(EX6, pr), E.PHASE.SUCCESS);
  assert.deepEqual(E.grade(EX6, pr), { grade: null, label: '연습' });
});

test('R7 연습 판: 여분 무제한이라 되감기가 항상 되고 판정 불일치로는 실패하지 않음', () => {
  let st = play(EX6, null, WRONG_POS);
  for (let i = 0; i < 5; i++) {
    assert.equal(E.phase(EX6, st), E.PHASE.MISMATCH);
    st = E.rewind(EX6, st, 'G').state;
    assert.equal(st.s, null);
    st = E.drop(EX6, st, 'G', 1, 2).state;
  }
  assert.equal(E.usedSpare(st), 5);
});

// ---------- R8 재도전 ----------
test('R8 재도전: 내 판 비움, n = 0, s = S 초기화, 시도 번호 +1, 직전 시도 보존', () => {
  let st = play(EX6, 2, WRONG_POS);
  st = E.rewind(EX6, st, 'G').state;
  st = E.rewind(EX6, st, 'B').state;
  st = E.drop(EX6, st, 'B', 2, 3).state;
  st = E.drop(EX6, st, 'G', 1, 2).state;
  assert.equal(E.phase(EX6, st), E.PHASE.FAIL);
  assert.equal(E.retry(EX6, play(EX6, 2, RIGHT.slice(0, 2))).ok, false, '실패가 아니면 재도전 불가');
  const re = E.retry(EX6, st).state;
  assert.equal(re.drops.length, 0);
  assert.equal(re.s, 2);
  assert.equal(re.S, 2);
  assert.equal(re.attempt, 2);
  assert.equal(re.gaveUp, false);
  assert.equal(re.last.drops.length, 6);
  assert.equal(E.phase(EX6, re), E.PHASE.PROGRESS);
  // 재도전 성공은 등급 없이 "재도전 완료"
  let ok = re;
  for (const d of RIGHT) ok = E.drop(EX6, ok, d.color, d.r, d.c).state;
  assert.deepEqual(E.grade(EX6, ok), { grade: null, label: '재도전 완료' });
});

test('R8 정답 보기: 실패에서만 가능, "정답 열람"으로 기록되고 이후 성공은 등급 없음', () => {
  assert.equal(E.viewAnswer(EX6, E.newGame(EX6, 3)).ok, false);
  const failed = play(EX6, 0, WRONG_POS);
  const seen = E.viewAnswer(EX6, failed).state;
  assert.equal(seen.answerViewed, true);
  let st = E.retry(EX6, seen).state;
  assert.equal(st.answerViewed, true);
  for (const d of RIGHT) st = E.drop(EX6, st, d.color, d.r, d.c).state;
  assert.deepEqual(E.grade(EX6, st), { grade: null, label: '정답 열람' });
});

test('R8 상태 직렬화: 낙하 순서 목록·s·시도 번호가 JSON 왕복 뒤 같음', () => {
  let st = play(EX6, 3, WRONG_POS);
  st = E.rewind(EX6, st, 'P').state;
  const back = JSON.parse(JSON.stringify(st));
  assert.deepEqual(back, st);
  assert.equal(E.phase(EX6, back), E.phase(EX6, st));
  for (const k of ['drops', 's', 'S', 'attempt']) assert.ok(k in back);
});

// ---------- R9 불일치 기호 ----------
test('R9 불일치 기호 3종: x(색 있음-빈칸), o(빈칸-색 있음), d=세모(다른 색)', () => {
  const target = ['R', null, 'B', 'G'];
  const mine = [null, 'R', 'Y', 'G'];
  const marks = E.mismatchMarks(2, target, mine);
  assert.deepEqual(marks, [
    { r: 0, c: 0, mark: 'o' },
    { r: 0, c: 1, mark: 'x' },
    { r: 1, c: 0, mark: 'd' },
  ]);
  assert.deepEqual(E.mismatchMarks(2, target, target), []);
  assert.deepEqual(E.MARKS, { x: '×', o: '○', d: '△' });
});

test('R9 불일치 기호는 n = K 판정 뒤에만: 진행 중에는 feedback 이 null', () => {
  assert.equal(E.feedback(EX6, play(EX6, 3, WRONG_POS.slice(0, 5))), null);
  assert.equal(E.feedback(EX6, play(EX6, 3, RIGHT)), null);
  const fb = E.feedback(EX6, play(EX6, 3, WRONG_POS));
  assert.equal(fb.marks.length, 1);
  assert.equal(fb.text, '2번째 방울부터 달라짐');
  // 실패(여분 0)에서도 기호와 갈린 지점은 보임
  assert.equal(E.feedback(EX6, play(EX6, 0, WRONG_POS)).index, 2);
  // 포기로 끝난 판은 n < K 일 수 있어 기호 없음
  assert.equal(E.feedback(EX6, E.giveUp(EX6, play(EX6, 3, RIGHT.slice(0, 2))).state), null);
});

// ---------- R10 갈린 지점 ----------
test('R10 갈린 지점 3건: 2번째 R / 5번째 P / 4번째 Y (1팀 검산과 일치)', () => {
  const a = E.diverge(6, EX6.target, WRONG_POS);
  assert.equal(a.index, 2);
  assert.equal(a.color, 'R');
  assert.deepEqual(a.marks, [{ r: 2, c: 0, mark: 'd' }]);
  const b = E.diverge(6, EX6.target, WRONG_ORD);
  assert.equal(b.index, 5);
  assert.equal(b.color, 'P');
  assert.deepEqual(b.marks, [{ r: 3, c: 3, mark: 'd' }]);
  const c = E.diverge(6, EX6.target, FREE_ORD);
  assert.equal(c.index, 4);
  assert.equal(c.color, 'Y');
  assert.deepEqual(c.marks, [{ r: 4, c: 2, mark: 'd' }]);
  const ok = E.diverge(6, EX6.target, RIGHT);
  assert.equal(ok.index, null);
  assert.deepEqual(ok.marks, []);
});

test('R10 갈린 지점 대안 정의(두 방울 중 먼저 것): 1 / 4 / 1 번째 → 맞게 놓인 1번째 O 를 가리킴', () => {
  assert.equal(E.divergeAlt(6, EX6.target, WRONG_POS).index, 1);
  assert.equal(E.divergeAlt(6, EX6.target, WRONG_POS).color, 'O');
  assert.equal(E.divergeAlt(6, EX6.target, WRONG_ORD).index, 4);
  assert.equal(E.divergeAlt(6, EX6.target, WRONG_ORD).color, 'B');
});

// ---------- R11 막힘 0 (전수) ----------
function explore(board, S, maxAttempt) {
  const seen = new Set();
  const stack = [E.newGame(board, S)];
  const stat = { states: 0, terminal: 0, byPhase: {} };
  while (stack.length) {
    const st = stack.pop();
    const key = JSON.stringify([st.drops, st.s, st.gaveUp, st.attempt, st.hintsLeft, st.answerViewed]);
    if (seen.has(key)) continue;
    seen.add(key);
    stat.states++;
    const ph = E.phase(board, st);
    stat.byPhase[ph] = (stat.byPhase[ph] || 0) + 1;
    const allowed = E.allowedActions(board, st);
    const n = st.drops.length;
    const same = E.sameGrid(E.paint(board.n, st.drops), board.target);
    // 실패 판정식이 도달 가능한 모든 상태에서 성립
    assert.equal(ph === E.PHASE.FAIL, (n === board.K && !same && st.s === 0) || st.gaveUp, key);
    assert.equal(ph === E.PHASE.SUCCESS, n === board.K && same && !st.gaveUp, key);
    assert.ok(allowed.length >= 1, '허용 행동 0: ' + key);
    const terminal = ph === E.PHASE.SUCCESS || ph === E.PHASE.FAIL;
    if (terminal) stat.terminal++;
    else assert.ok(allowed.includes('drop') || allowed.includes('rewind'), '포기 말고는 길이 없는 상태: ' + key);
    // 허용 목록과 실제 실행 결과가 일치
    const used = new Set(st.drops.map((d) => d.color));
    let dropOk = 0;
    for (const color of board.colors) {
      for (let r = 0; r < board.n; r++) for (let c = 0; c < board.n; c++) {
        const res = E.drop(board, st, color, r, c);
        if (res.ok) { dropOk++; stack.push(res.state); }
      }
    }
    assert.equal(dropOk > 0, allowed.includes('drop'), 'drop 불일치 ' + key);
    let rewOk = 0;
    for (const color of used) {
      const res = E.rewind(board, st, color);
      if (res.ok) { rewOk++; stack.push(res.state); }
    }
    assert.equal(rewOk > 0, allowed.includes('rewind'), 'rewind 불일치 ' + key);
    const gu = E.giveUp(board, st);
    assert.equal(gu.ok, allowed.includes('giveup'));
    if (gu.ok) stack.push(gu.state);
    const hi = E.useHint(board, st);
    assert.equal(hi.ok, allowed.includes('hint'));
    if (hi.ok) {
      assert.equal(hi.state.s, st.s);
      assert.equal(hi.state.drops.length, n);
      stack.push(hi.state);
    }
    const re = E.retry(board, st);
    assert.equal(re.ok, allowed.includes('retry'));
    if (re.ok && st.attempt < maxAttempt) stack.push(re.state);
    assert.equal(E.viewAnswer(board, st).ok, allowed.includes('answer'));
  }
  return stat;
}

test('R11 막힘 0: 3x3 방울 2 판의 도달 가능한 전 상태(S = 0·1·2·무제한)에서 허용 행동 1개 이상', () => {
  const board = E.parseBoard(['. R B', 'R B B', '. R B']);
  let total = 0;
  for (const S of [0, 1, 2, null]) {
    const stat = explore(board, S, 2);
    total += stat.states;
    assert.ok(stat.terminal > 0);
  }
  assert.ok(total > 1000, '탐색 상태 수 ' + total);
});

test('R11 막힘 0: 4x4 방울 3 판(S = 1)의 도달 가능한 전 상태', () => {
  const board = E.parseBoard(['. R . .', 'R R B .', 'G B B B', 'G G B .']);
  assert.equal(E.verifyBoard(board).unique, true);
  const stat = explore(board, 1, 1);
  assert.ok(stat.states > 20000, '탐색 상태 수 ' + stat.states);
  for (const ph of [E.PHASE.PROGRESS, E.PHASE.NOSPARE, E.PHASE.MISMATCH, E.PHASE.SUCCESS, E.PHASE.FAIL]) {
    assert.ok(stat.byPhase[ph] > 0, '도달하지 못한 상태: ' + ph);
  }
});
