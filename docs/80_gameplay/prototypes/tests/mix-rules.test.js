'use strict';
// V7 혼자 모드(단서 편지) 규칙 테스트: 혼합표, 확산, 배치, 제출 판정, 피드백, 제출 횟수
// 실행: node --test docs/80_gameplay/prototypes/tests/
const test = require('node:test');
const assert = require('node:assert/strict');
const path = require('node:path');
const E = require(path.join(__dirname, '..', 'engine', 'mix-engine.js'));

const at = (r, c) => (r - 1) * 5 + (c - 1); // 문서 표기 (행,열) 1부터 → 칸 번호

test('R1 혼합표 7색 + 빈칸 전수 (8가지 부분집합)', () => {
  const table = [
    [[], '.'], [['R'], 'R'], [['B'], 'B'], [['Y'], 'Y'],
    [['R', 'B'], 'P'], [['R', 'Y'], 'O'], [['B', 'Y'], 'G'], [['R', 'B', 'Y'], 'K']
  ];
  for (const [set, out] of table) assert.equal(E.mix(set), out, set.join('+'));
  assert.equal(E.MIX_TABLE.length, 8);
});

test('R2 혼합은 순서·중복과 무관 (집합 혼합)', () => {
  assert.equal(E.mix(['Y', 'R']), E.mix(['R', 'Y']));
  assert.equal(E.mix(['B', 'Y', 'R']), 'K');
  assert.equal(E.mix(['R', 'R']), 'R');
  const a = E.paint(5, { R: at(2, 2), B: at(2, 3), Y: at(4, 3) });
  const b = E.paint(5, { Y: at(4, 3), B: at(2, 3), R: at(2, 2) });
  assert.deepEqual(a, b);
});

test('R3 확산: 십자 1칸 = 중심 + 상하좌우, 가운데는 5칸', () => {
  assert.deepEqual(E.cross(5, at(3, 3)).sort((x, y) => x - y), [at(2, 3), at(3, 2), at(3, 3), at(3, 4), at(4, 3)]);
});

test('R4 확산: 판 밖은 잘림 (모서리 3칸, 변 4칸)', () => {
  assert.deepEqual(E.cross(5, at(1, 1)).sort((x, y) => x - y), [at(1, 1), at(1, 2), at(2, 1)]);
  assert.equal(E.cross(5, at(5, 5)).length, 3);
  assert.equal(E.cross(5, at(1, 3)).length, 4);
  assert.equal(E.cross(5, at(3, 5)).length, 4);
  // 가로로 줄이 넘어가지 않음: (2,5) 의 오른쪽은 (3,1) 이 아님
  assert.equal(E.cross(5, at(2, 5)).includes(at(3, 1)), false);
});

test('R5 4.7 예시 판의 전체 무늬가 1팀 문서와 일치', () => {
  const g = E.paint(5, { R: at(2, 2), B: at(2, 3), Y: at(4, 3) });
  assert.deepEqual(E.formatGrid(5, g), ['. R B . .', 'R P P B .', '. R G . .', '. Y Y Y .', '. . Y . .']);
});

test('R6 세 색이 겹치면 검정(K)', () => {
  const g = E.paint(5, { R: at(3, 2), B: at(3, 4), Y: at(2, 3) });
  assert.equal(g[at(3, 3)], 'K');
  assert.equal(g[at(2, 2)], 'O');
  assert.equal(g[at(2, 4)], 'G');
});

function examplePuzzle() {
  return E.parseBoard(['? R ? ? ?', '? ? ? ? ?', '? R G ? ?', '? ? ? Y ?', '? ? Y ? ?'],
    { R: at(2, 2), B: at(2, 3), Y: at(4, 3) });
}

test('R7 시작 상태: 칩 3개 미배치, 제출 0회, 제출 불가', () => {
  const s = E.newGame(examplePuzzle());
  assert.deepEqual(s.chips, { R: null, B: null, Y: null });
  assert.equal(s.submits, 0);
  assert.equal(s.solved, false);
  assert.equal(E.canSubmit(s), false);
});

test('R8 칩 놓기·옮기기·빼기: 색당 1개, 한 칸 1방울', () => {
  const p = examplePuzzle();
  let s = E.newGame(p);
  let r = E.place(p, s, 'R', at(1, 1)); assert.equal(r.ok, true); s = r.state;
  r = E.place(p, s, 'R', at(2, 2)); assert.equal(r.ok, true); s = r.state; // 옮기기
  assert.equal(s.chips.R, at(2, 2));
  r = E.place(p, s, 'B', at(2, 2)); assert.equal(r.ok, false); assert.equal(r.reason, '점유'); // 한 칸 1방울
  assert.equal(r.state.chips.B, null);
  r = E.place(p, s, 'B', 25); assert.equal(r.ok, false); assert.equal(r.reason, '판 밖');
  r = E.place(p, s, 'X', 0); assert.equal(r.ok, false);
  r = E.remove(p, s, 'R'); assert.equal(r.state.chips.R, null);
});

test('R9 칩이 3개 다 놓이기 전에는 제출 거부, 횟수 불변', () => {
  const p = examplePuzzle();
  let s = E.newGame(p);
  s = E.place(p, s, 'R', at(2, 2)).state;
  const r = E.submit(p, s);
  assert.equal(r.ok, false);
  assert.equal(r.state.submits, 0);
});

test('R10 오답 제출: 횟수 +1, 내 결과와 다른 공개 칸만 표시, 정답 위치는 반환하지 않음', () => {
  const p = examplePuzzle();
  let s = E.newGame(p);
  s = E.place(p, s, 'R', at(2, 2)).state;
  s = E.place(p, s, 'B', at(3, 4)).state; // (4,4) 가 G 가 되어 단서 Y 와 다름
  s = E.place(p, s, 'Y', at(4, 3)).state;
  const r = E.submit(p, s);
  assert.equal(r.ok, true);
  assert.equal(r.state.submits, 1);
  assert.equal(r.state.solved, false);
  assert.deepEqual(r.state.last.wrong, [at(4, 4)]);
  assert.equal(r.state.last.correct, false);
  assert.equal(JSON.stringify(r.state).includes('answer'), false);
  assert.equal(E.reveal(p, r.state), null); // 성공 전에는 전체 무늬 비공개
});

test('R11 피드백 칸은 공개 칸 안에서만 나옴 (가린 칸은 틀려도 표시 안 함)', () => {
  const p = examplePuzzle();
  let s = E.newGame(p);
  s = E.place(p, s, 'R', at(5, 5)).state;
  s = E.place(p, s, 'B', at(1, 5)).state;
  s = E.place(p, s, 'Y', at(1, 4)).state;
  const r = E.submit(p, s);
  const clueCells = [at(1, 2), at(3, 2), at(3, 3), at(4, 4), at(5, 3)];
  for (const i of r.state.last.wrong) assert.ok(clueCells.includes(i));
  assert.deepEqual(r.state.last.wrong, clueCells); // 5칸 전부 다름
});

test('R12 정답 제출: 성공, 점수 = 제출 횟수, 전체 무늬 공개, 이후 행동 거부', () => {
  const p = examplePuzzle();
  let s = E.newGame(p);
  s = E.place(p, s, 'R', at(2, 2)).state;
  s = E.place(p, s, 'B', at(3, 4)).state;
  s = E.place(p, s, 'Y', at(4, 3)).state;
  s = E.submit(p, s).state;
  s = E.place(p, s, 'B', at(2, 3)).state;
  assert.equal(s.last, null); // 칩을 옮기면 지난 피드백 표시 해제
  const r = E.submit(p, s);
  assert.equal(r.state.solved, true);
  assert.equal(r.state.submits, 2);
  assert.equal(E.score(r.state), 2);
  assert.deepEqual(r.state.last.wrong, []);
  assert.deepEqual(E.formatGrid(5, E.reveal(p, r.state)), ['. R B . .', 'R P P B .', '. R G . .', '. Y Y Y .', '. . Y . .']);
  assert.equal(E.place(p, r.state, 'R', 0).ok, false);
  assert.equal(E.submit(p, r.state).ok, false);
  assert.equal(E.submit(p, r.state).state.submits, 2);
});

test('R13 판정은 배치 일치: 놓는 순서가 달라도 같은 배치면 성공', () => {
  const p = examplePuzzle();
  let s = E.newGame(p);
  s = E.place(p, s, 'Y', at(4, 3)).state;
  s = E.place(p, s, 'B', at(2, 3)).state;
  s = E.place(p, s, 'R', at(2, 2)).state;
  const r = E.submit(p, s);
  assert.equal(r.state.solved, true);
  assert.equal(r.state.submits, 1);
});

test('R14 제출 횟수 상한 없음: 오답을 30번 내도 계속 제출 가능', () => {
  const p = examplePuzzle();
  let s = E.newGame(p);
  s = E.place(p, s, 'R', at(1, 1)).state;
  s = E.place(p, s, 'B', at(1, 2)).state;
  s = E.place(p, s, 'Y', at(1, 3)).state;
  for (let k = 0; k < 30; k++) { const r = E.submit(p, s); assert.equal(r.ok, true); s = r.state; }
  assert.equal(s.submits, 30);
  assert.equal(E.RULES.submitCap, null);
});

test('R15 다시 하기: 같은 판, 칩과 제출 횟수 초기화', () => {
  const p = examplePuzzle();
  let s = E.newGame(p);
  s = E.place(p, s, 'R', at(1, 1)).state;
  const t = E.newGame(p);
  assert.deepEqual(t.chips, { R: null, B: null, Y: null });
  assert.equal(t.submits, 0);
});

test('R16 상태 전이 함수는 입력 상태를 바꾸지 않음 (순수 함수)', () => {
  const p = examplePuzzle();
  const s = E.newGame(p);
  const snap = JSON.stringify(s);
  E.place(p, s, 'R', 3); E.submit(p, s); E.remove(p, s, 'R');
  assert.equal(JSON.stringify(s), snap);
});
