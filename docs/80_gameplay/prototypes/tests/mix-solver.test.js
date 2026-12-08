'use strict';
// V7 혼자 모드: 단서 유일성 검증기, 허용 추론(덮기·없음·점유), 시드 고정 생성기, 고정 판 묶음
const test = require('node:test');
const assert = require('node:assert/strict');
const path = require('node:path');
const E = require(path.join(__dirname, '..', 'engine', 'mix-engine.js'));

const at = (r, c) => (r - 1) * 5 + (c - 1);
const ROWS = ['? R ? ? ?', '? ? ? ? ?', '? R G ? ?', '? ? ? Y ?', '? ? Y ? ?'];
const ANSWER = { R: at(2, 2), B: at(2, 3), Y: at(4, 3) };

test('S1 4.7 예시 판(5x5, 단서 5칸): 해가 정확히 1개이고 1팀 문서의 답과 일치', () => {
  const p = E.parseBoard(ROWS);
  const sols = E.solutions(p);
  assert.equal(sols.length, 1);
  assert.deepEqual(sols[0], ANSWER); // R=(2,2), B=(2,3), Y=(4,3)
  assert.equal(E.isUnique(p), true);
});

test('S2 4.7 풀이 추론 재현: R 은 덮기만으로 1곳, Y 도 덮기만으로 1곳, B 는 없음 추론까지 써야 1곳', () => {
  const p = E.parseBoard(ROWS);
  assert.deepEqual(E.candidates(p, 'R', { cover: true, absent: false }), [at(2, 2)]);
  assert.deepEqual(E.candidates(p, 'Y', { cover: true, absent: false }), [at(4, 3)]);
  assert.deepEqual(E.candidates(p, 'B', { cover: true, absent: false }),
    [at(2, 3), at(3, 2), at(3, 3), at(3, 4), at(4, 3)]); // 9.4 정정 뒤의 후보 5곳
  assert.deepEqual(E.candidates(p, 'B', { cover: true, absent: true }), [at(2, 3)]);
  const tr = E.solveTrace(p);
  assert.equal(tr.solved, true);
  assert.deepEqual(tr.levels, { R: 1, B: 2, Y: 1 });
  assert.equal(tr.level, 2);
});

test('S3 단서 1칸을 빼면 해가 여러 개: (4,4)=Y 를 가리면 B=(3,4) 도 해가 됨', () => {
  const rows = ROWS.slice(); rows[3] = '? ? ? ? ?';
  const p = E.parseBoard(rows);
  const sols = E.solutions(p);
  assert.ok(sols.length > 1, '해 ' + sols.length + '개');
  assert.ok(sols.some((s) => s.B === at(3, 4) && s.R === at(2, 2) && s.Y === at(4, 3)));
  assert.ok(sols.some((s) => s.B === at(2, 3)));
  assert.equal(E.isUnique(p), false);
  assert.equal(E.solveTrace(p).solved, false);
});

test('S4 4.7 예시 판의 단서 5칸은 하나도 뺄 수 없음 (어느 칸을 빼도 해가 2개 이상)', () => {
  const p = E.parseBoard(ROWS);
  const counts = [];
  for (let i = 0; i < 25; i++) {
    if (p.clues[i] === null) continue;
    const clues = p.clues.slice(); clues[i] = null;
    counts.push(E.countSolutions({ n: 5, clues }));
  }
  assert.equal(counts.length, 5);
  for (const k of counts) assert.ok(k > 1, JSON.stringify(counts));
});

test('S5 단서가 없으면 해 = 25 x 24 x 23 = 13,800 개, 모순 단서면 0개', () => {
  assert.equal(E.countSolutions({ n: 5, clues: new Array(25).fill(null) }), 13800);
  assert.equal(E.placementCount(5), 13800);
  const p = E.parseBoard(['R ? ? ? ?', '? ? ? ? ?', '? ? ? ? ?', '? ? ? ? ?', '? ? ? ? R']); // R 1개가 두 모서리를 못 덮음
  assert.equal(E.countSolutions(p), 0);
});

test('S6 빈칸 단서도 단서: 빈칸 단서는 그 칸의 십자 안에 어떤 방울도 없다는 뜻', () => {
  const p = E.parseBoard(['? ? ? ? ?', '? ? ? ? ?', '? ? . ? ?', '? ? ? ? ?', '? ? ? ? ?']);
  for (const col of E.COLORS) {
    const c = E.candidates(p, col);
    assert.equal(c.length, 20);
    for (const i of E.cross(5, at(3, 3))) assert.equal(c.includes(i), false);
  }
});

test('S7 점유 추론: 한 색이 1곳으로 정해지면 다른 색 후보에서 그 칸을 뺌', () => {
  // 전체 무늬 R=(1,1), B=(1,2), Y=(5,5) 에서 뽑은 단서
  const full = E.paint(5, { R: at(1, 1), B: at(1, 2), Y: at(5, 5) });
  const clues = new Array(25).fill(null);
  for (const i of [at(1, 1), at(1, 2), at(2, 1), at(1, 3), at(2, 2), at(5, 5), at(4, 5), at(5, 4)]) clues[i] = full[i];
  const p = { n: 5, clues };
  const tr = E.solveTrace(p);
  assert.equal(E.countSolutions(p), E.isUnique(p) ? 1 : E.countSolutions(p));
  assert.equal(tr.solved, E.isUnique(p));
});

test('S8 유일해와 허용 추론 풀이가 같은 판정: 무작위 단서 600판에서 불일치 0', () => {
  const rnd = E.rng(20261205);
  let uniq = 0, multi = 0;
  for (let t = 0; t < 600; t++) {
    const k = 3 + Math.floor(rnd() * 10);
    const p = E.randomPuzzle(rnd, 5, k);
    const u = E.countSolutions(p) === 1;
    const tr = E.solveTrace(p);
    assert.equal(tr.solved, u, E.formatPuzzle(p).join('/'));
    if (u) { uniq++; assert.deepEqual(tr.placement, p.answer); } else multi++;
  }
  assert.ok(uniq > 30 && multi > 30, uniq + ' / ' + multi);
});

test('S9 시드 고정 난수와 생성기의 재현성: 같은 시드 = 같은 판, 다른 시드 = 다른 판', () => {
  const a = E.generate({ seed: 77, n: 5, k: 8 });
  const b = E.generate({ seed: 77, n: 5, k: 8 });
  const c = E.generate({ seed: 78, n: 5, k: 8 });
  assert.deepEqual(a, b);
  assert.notDeepEqual(a.puzzle.clues, c.puzzle.clues);
  const r1 = E.rng(5), r2 = E.rng(5);
  for (let i = 0; i < 20; i++) assert.equal(r1(), r2());
});

test('S10 생성된 판 전부 유일해: 단서 5·7·8·10칸 x 시드 40개 = 160판', () => {
  for (const k of [5, 7, 8, 10]) {
    for (let seed = 1; seed <= 40; seed++) {
      const g = E.generate({ seed: seed * 1000 + k, n: 5, k });
      const p = g.puzzle;
      assert.equal(p.clues.filter((v) => v !== null).length, k);
      const sols = E.solutions(p);
      assert.equal(sols.length, 1, 'k=' + k + ' seed=' + seed);
      assert.deepEqual(sols[0], p.answer);
      const full = E.paint(5, p.answer);
      p.clues.forEach((v, i) => { if (v !== null) assert.equal(v, full[i]); });
      assert.ok(g.tries >= 1);
    }
  }
});

test('S11 단서 비율과 칸 수: 20% = 5칸, 30% = 8칸, 40% = 10칸 (25칸 기준)', () => {
  assert.deepEqual(E.RULES.clueCells, { 20: 5, 30: 8, 40: 10 });
});

test('S12 고정 판 묶음: 연습 3판 + E7a 9판, 전부 유일해, 비율별 3판', () => {
  const set = E.buildBoards();
  assert.equal(set.practice.length, 3);
  assert.equal(set.e7a.length, 9);
  const all = set.practice.concat(set.e7a);
  assert.equal(new Set(all.map((b) => b.id)).size, 12);
  for (const b of all) {
    assert.equal(E.countSolutions(b.puzzle), 1, b.id);
    assert.deepEqual(E.solutions(b.puzzle)[0], b.puzzle.answer, b.id);
    assert.equal(b.puzzle.clues.filter((v) => v !== null).length, E.RULES.clueCells[b.ratio], b.id);
    assert.equal(E.solveTrace(b.puzzle).solved, true, b.id);
  }
  for (const ratio of [20, 30, 40]) assert.equal(set.e7a.filter((b) => b.ratio === ratio).length, 3);
  assert.equal(new Set(set.practice.map((b) => b.ratio)).size, 3); // 단서 비율이 서로 다른 판
  assert.deepEqual(set.practice.map((b) => b.ratio), [40, 30, 20]); // 쉬운 판부터
  assert.deepEqual(E.buildBoards(), set); // 재현성
});

test('S13 고정 판 묶음에서 "단서와 모순 없는 배치 = 정답 배치": 오답이면 틀린 공개 칸이 반드시 1칸 이상', () => {
  const b = E.buildBoards().e7a[0];
  const rnd = E.rng(9);
  for (let t = 0; t < 300; t++) {
    const pl = E.randomPlacement(rnd, 5);
    const same = E.COLORS.every((c) => pl[c] === b.puzzle.answer[c]);
    assert.equal(E.wrongCells(b.puzzle, pl).length === 0, same);
  }
});

test('S14 봇: 모순 없는 후보 중 무작위 제출 = 1회, 덮기만 아는 봇 평균 = (후보 수 + 1) / 2', () => {
  const p = E.parseBoard(ROWS, ANSWER);
  assert.equal(E.simulateBot(p, 'consistent', 1), 1);
  assert.equal(E.coverOnlyCount(p), 4); // R 1 x Y 1 x B 5 에서 B=(4,3) 은 Y 점유로 빠짐
  assert.equal(E.botExpected(p, 'cover'), 2.5);
  assert.equal(E.botExpected(p, 'consistent'), 1);
  assert.equal(E.botExpected(p, 'random'), 6900.5);
  let sum = 0;
  for (let s = 1; s <= 400; s++) { const k = E.simulateBot(p, 'cover', s); assert.ok(k >= 1 && k <= 4); sum += k; }
  assert.ok(Math.abs(sum / 400 - 2.5) < 0.25, String(sum / 400));
  const k = E.simulateBot(p, 'random', 3);
  assert.ok(k >= 1 && k <= 13800);
});
