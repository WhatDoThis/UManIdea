'use strict';
// 덧칠 순서 풀이기·힌트·판 목록 테스트. 실행: node --test docs/80_gameplay/prototypes/tests/
const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const E = require(path.join(__dirname, '..', 'engine', 'overpaint-engine.js'));

const D = (color, r, c) => ({ color, r: r - 1, c: c - 1 });
const EX6 = E.parseBoard([
  '. . G . . .',
  'O G G G . .',
  'O R G B B .',
  'O Y Y B . .',
  '. . P P P .',
  '. . . P . .',
]);
const RIGHT = [D('O', 3, 1), D('R', 3, 3), D('Y', 4, 3), D('P', 5, 4), D('B', 3, 4), D('G', 2, 3)];

// 1팀 고정 판 26개를 보존 출력 파일에서 그대로 읽음 (docs/10_idea 는 읽기만)
function loadFixedBoards() {
  const file = path.join(__dirname, '..', '..', '..', '10_idea', 'tools', 'experiment_boards_output.txt');
  const lines = fs.readFileSync(file, 'utf8').split(/\r?\n/);
  const out = [];
  let group = null;
  for (let i = 0; i < lines.length; i++) {
    const head = lines[i].match(/^====== (.+?) \| (\d)x\d 방울 (\d) \| 시드 (\d+)/);
    if (head) { group = { name: head[1], n: +head[2], k: +head[3], seed: +head[4] }; continue; }
    const m = lines[i].match(/^\s+판 #(\d+) \| 순서 추론 필요 색 (\d+) \| 최대 층 (\d+) \| 덮인 칸 (\d+)\/(\d+)/);
    if (!m || !group) continue;
    const rows = lines.slice(i + 1, i + 1 + group.n).map((s) => s.trim());
    const ansLine = lines[i + 1 + group.n];
    const answer = [...ansLine.matchAll(/([A-Z])\((\d),(\d)\)/g)].map((a) => D(a[1], +a[2], +a[3]));
    out.push({ group: group.name, n: group.n, k: group.k, no: +m[1], need: +m[2], layers: +m[3],
      covered: +m[4], rows, answer });
  }
  return out;
}
const FIXED = loadFixedBoards();

// ---------- S1 후보 단계 ----------
test('S1 예시 판 R 후보: 모양 5 → 빈칸 3 → 점유 2 → 순서 1', () => {
  const st = E.candidateStages(6, EX6.target);
  assert.deepEqual(st.R, { shape: 5, blank: 3, occupy: 2, order: 1 });
  assert.deepEqual(st.Y, { shape: 2, blank: 1, occupy: 1, order: 1 });
  for (const c of ['B', 'G', 'O', 'P']) assert.deepEqual(st[c], { shape: 1, blank: 1, occupy: 1, order: 1 });
});

test('S1 예시 판: 빈칸에 닿지 않는 자리 7곳(방울 6개) → 빈칸 규칙만으로는 확정 안 됨', () => {
  let free = 0;
  for (let r = 0; r < 6; r++) for (let c = 0; c < 6; c++) if (E.blankOk(6, EX6.target, r, c)) free++;
  assert.equal(free, 7);
});

// ---------- S2 유일성 전수 탐색 ----------
test('S2 위치 유일성 전수 탐색: 예시 판은 위치 조합 1개, 순서 1개', () => {
  const all = E.solveAll(6, EX6.target, 10);
  assert.equal(all.positions, 1);
  assert.equal(all.orders, 1);
  assert.deepEqual(all.combos[0], { B: [2, 3], G: [1, 2], O: [2, 0], P: [4, 3], R: [2, 2], Y: [3, 2] });
});

test('S2 유일하지 않은 판(불통과 예 1): 위치 조합이 2개 이상이면 출제 불가', () => {
  // 한 칸만 색인 판: 십자가 빈칸에 닿지 않는 자리가 없어 해 0
  const none = E.parseBoard(['R .', '. .']);
  assert.equal(E.solveAll(2, none.target, 5).positions, 0);
  assert.equal(E.verifyBoard(none).pass, false);
  // 탐색으로 찾은 고정 판(01 문서 4.3): 목표판을 만드는 위치 조합이 2개 이상
  const multi = E.parseBoard(E.FIXTURES.notUnique.rows);
  const v = E.verifyBoard(multi);
  assert.ok(v.positions >= 2, '위치 조합 수 ' + v.positions);
  assert.equal(v.unique, false);
  assert.equal(v.pass, false);
});

test('S2 자유로운 쌍: 서로 닿지 않는 두 방울은 순서가 둘 다 정답(위치는 유일, 순서 해 2)', () => {
  const b = E.parseBoard(['. R . . .', 'R R R . .', '. R . B .', '. . B B B', '. . . B .']);
  const all = E.solveAll(5, b.target, 5);
  assert.equal(all.positions, 1);
  assert.equal(all.orders, 2);
  const v = E.verifyBoard(b);
  assert.equal(v.unique, true);
  assert.equal(v.pass, true);
  // 두 순서 모두 결과판 일치로 성공 판정
  for (const seq of [[D('R', 2, 2), D('B', 4, 4)], [D('B', 4, 4), D('R', 2, 2)]]) {
    let st = E.newGame(b, 1);
    for (const d of seq) st = E.drop(b, st, d.color, d.r, d.c).state;
    assert.equal(E.phase(b, st), E.PHASE.SUCCESS);
  }
});

// ---------- S3 순서 추론 필요 색 수 ----------
test('S3 순서 추론 필요 색 수: 예시 판 1, 5x5 예시 판(m02 4.2) 0', () => {
  assert.equal(E.needOrderCount(6, EX6.target), 1);
  const ex5 = E.parseBoard(['. R B . .', 'R B Y B .', '. Y Y Y .', '. . Y . .', '. . . . .']);
  assert.equal(E.needOrderCount(5, ex5.target), 0);
  assert.deepEqual(E.solveAll(5, ex5.target, 10).positions, 1);
  assert.equal(E.candidateStages(5, ex5.target).R.shape, 2);
});

test('S3 순서가 드러나는 쌍: 예시 판은 겹치는 쌍 9개 전부', () => {
  const p = E.revealedPairs(6, RIGHT);
  assert.equal(p.shown.length, 9);
  assert.equal(p.hidden.length, 0);
});

// ---------- S4 깊이 1 귀류 ----------
test('S4 풀이 기록: 가정은 후보 1개씩, 최대 깊이 1, 예시 판 R 의 확정 단계는 순서 규칙', () => {
  const t = E.solveTrace(6, EX6.target);
  assert.equal(t.solved, true);
  assert.equal(t.maxDepth, 1);
  const rSteps = t.steps.filter((s) => s.color === 'R');
  assert.deepEqual(rSteps.map((s) => s.rule), ['모양', '빈칸', '빈칸', '점유', '순서']);
  assert.deepEqual(rSteps.map((s) => s.left), [5, 4, 3, 2, 1]);
  const last = rSteps[rSteps.length - 1];
  assert.deepEqual(last.removed, [2, 1]);   // R=(3,2) 가정
  assert.deepEqual(last.cell, [2, 0]);      // (3,1) 이 O 로 보임 → 모순
  // 후보 소거 횟수 6회 (B 1 은 모양 단계 안이라 기록은 Y 1 + R 4 = 5, 03 4장 산정의 B 1회는 모양 필터)
  assert.equal(t.steps.filter((s) => s.rule !== '모양').length, 5);
});

test('S4 깊이 1 까지만: 순서 규칙으로 지운 후보는 전부 "그 시점에 이미 확정된 사실 + 가정 1개"만으로 모순 (26판 + 프로토타입 판)', () => {
  const boards = FIXED.map((b) => E.parseBoard(b.rows)).concat(E.LEVELS.map(E.boardOf));
  let orderSteps = 0;
  for (const b of boards) {
    const t = E.solveTrace(b.n, b.target);
    assert.equal(t.maxDepth, 1);
    // 기록을 처음부터 다시 따라가며 각 순서 단계 직전의 확정 사실만 모음
    const cand = {};
    for (const c of b.colors) cand[c] = E.shapeCands(b.n, b.target, c);
    for (const s of t.steps) {
      if (s.rule === '순서') {
        orderSteps++;
        const fixed = {};
        for (const c of b.colors) if (cand[c].length === 1) fixed[c] = cand[c][0];
        assert.equal(s.color in fixed, false, '가정 대상은 미확정 색');
        const rel = E.fixedRelations(b.n, b.target, fixed);
        const cell = E.contradiction(b.n, b.target, s.color, s.removed, fixed, rel);
        assert.ok(cell, '확정 사실만으로는 모순이 아닌데 지움');
      }
      if (s.removed) cand[s.color] = cand[s.color].filter((p) => !(p[0] === s.removed[0] && p[1] === s.removed[1]));
    }
  }
  assert.ok(orderSteps >= 20, '순서 단계 수 ' + orderSteps);
});

test('S4 불통과 예 2 (유일하지만 깊이 1 로 안 풀리는 판): 탐색에서 0건이라 고정 판 없음 → 있으면 "불통과"로 판정되는지 확인', () => {
  const hard = E.FIXTURES.uniqueButNotNoGuess;
  if (!hard) return; // 무작위 63,000판에서 0건 (01 문서 4.3). 예시가 생기면 아래 단언이 적용됨
  const b = E.parseBoard(hard.rows);
  const v = E.verifyBoard(b);
  assert.equal(v.unique, true);
  assert.equal(v.noGuess, false);
  assert.equal(v.pass, false);
});

test('S4 풀이 기록의 최종 후보 = level_b 이식본의 최종 후보 (26판 + 예시 판)', () => {
  const boards = FIXED.map((b) => E.parseBoard(b.rows)).concat([EX6]);
  for (const b of boards) {
    const t = E.solveTrace(b.n, b.target);
    const lb = E.levelB(b.n, b.target);
    for (const c of b.colors) {
      assert.deepEqual(t.cands[c].map(String).sort(), lb[c].map(String).sort());
    }
  }
});

// ---------- S5 1팀 고정 판 26개 대조 ----------
test('S5 고정 판 26개: 파일에서 26판을 읽음', () => {
  assert.equal(FIXED.length, 26);
});

test('S5 고정 판 26개: 유일성·순서 추론 필요 색 수·최대 층·덮인 칸 수가 파일 값과 전부 일치', () => {
  let mismatch = 0;
  const rowsOut = [];
  for (const f of FIXED) {
    const b = E.parseBoard(f.rows);
    const all = E.solveAll(b.n, b.target, 2);
    const need = E.needOrderCount(b.n, b.target);
    const layers = E.maxLayers(b.n, f.answer);
    const covered = b.target.filter(Boolean).length;
    const repaint = E.sameGrid(E.paint(b.n, f.answer), b.target);
    const noGuess = E.verifyBoard(b).noGuess;
    const ok = all.positions === 1 && need === f.need && layers === f.layers && covered === f.covered
      && repaint && noGuess && b.K === f.k;
    if (!ok) mismatch++;
    rowsOut.push(`${f.group} #${f.no}: 유일 ${all.positions === 1} need ${need}/${f.need} 층 ${layers}/${f.layers}`);
  }
  assert.equal(mismatch, 0, rowsOut.join('\n'));
});

test('S5 고정 판 26개: 풀이기가 낸 정답 순서가 목표판을 재현하고 위치가 파일 정답과 같음', () => {
  for (const f of FIXED) {
    const b = E.parseBoard(f.rows);
    const ans = E.answerOf(b);
    assert.equal(ans.length, b.K);
    assert.equal(E.sameGrid(E.paint(b.n, ans), b.target), true);
    const pos = (list) => list.map((d) => d.color + d.r + d.c).sort();
    assert.deepEqual(pos(ans), pos(f.answer));
  }
});

// ---------- S6 힌트 ----------
test('S6 힌트: 칸 1개와 규칙 이름만 반환', () => {
  const h = E.hint(EX6, E.newGame(EX6, 3));
  assert.deepEqual(Object.keys(h).sort(), ['cell', 'rule']);
  assert.equal(h.cell.length, 2);
  assert.ok(Object.values(E.RULES).includes(h.rule));
});

test('S6 힌트: 정답 좌표 전체를 노출하지 않음 (좌표 1개, 색 이름·낙하 순서 없음)', () => {
  const answerKey = RIGHT.map((d) => d.color + ':' + d.r + ',' + d.c);
  let st = E.newGame(EX6, 3);
  for (let i = 0; i <= RIGHT.length - 1; i++) {
    const h = E.hint(EX6, st);
    const text = JSON.stringify(h);
    assert.equal((text.match(/\d+/g) || []).length, 2, '숫자는 칸 좌표 2개뿐: ' + text);
    assert.equal(/[RBYGPO]/.test(text), false, '색 이름 없음: ' + text);
    for (const k of answerKey) assert.equal(text.includes(k), false);
    st = E.drop(EX6, st, RIGHT[i].color, RIGHT[i].r, RIGHT[i].c).state;
  }
});

test('S6 힌트: 풀이기의 다음 추론 단계에서 나옴 (아직 놓지 않은 색 중 풀이 순서가 가장 앞인 색의 확정 단계)', () => {
  const t = E.solveTrace(6, EX6.target);
  let st = E.newGame(EX6, 3);
  const first = t.fixOrder[0];
  const step = t.steps.filter((s) => s.color === first).pop();
  assert.deepEqual(E.hint(EX6, st), { cell: step.cell, rule: step.rule });
  // R 만 남기면 힌트는 순서 규칙과 (3,1) 칸
  for (const d of RIGHT.filter((x) => x.color !== 'R' && x.color !== 'G' && x.color !== 'B' && x.color !== 'Y' && x.color !== 'P')) {
    st = E.drop(EX6, st, d.color, d.r, d.c).state;
  }
  const onlyR = { ...st, drops: RIGHT.filter((x) => x.color !== 'R') };
  assert.deepEqual(E.hint(EX6, onlyR), { cell: [2, 0], rule: '순서' });
});

test('S6 힌트 사용: s·n 불변, 힌트 사용으로 기록, 시도당 1회, 성공해도 "힌트 사용" 표기', () => {
  let st = E.newGame(EX6, 3);
  const res = E.useHint(EX6, st);
  assert.equal(res.ok, true);
  assert.deepEqual(Object.keys(res.hint).sort(), ['cell', 'rule']);
  assert.equal(res.state.s, 3);
  assert.equal(res.state.drops.length, 0);
  assert.equal(res.state.hintUsed, true);
  assert.equal(E.useHint(EX6, res.state).ok, false);
  st = res.state;
  for (const d of RIGHT) st = E.drop(EX6, st, d.color, d.r, d.c).state;
  const g = E.grade(EX6, st);
  assert.equal(g.grade, 1);
  assert.equal(g.hint, true);
});

// ---------- S7 프로토타입 판 목록 ----------
test('S7 프로토타입 판: 8개 이상, 전부 유일해 + 무추측 풀이기 통과 + 기재한 값과 일치', () => {
  assert.ok(E.LEVELS.length >= 8, '판 수 ' + E.LEVELS.length);
  const ids = new Set();
  for (const lv of E.LEVELS) {
    ids.add(lv.id);
    const b = E.boardOf(lv);
    const v = E.verifyBoard(b);
    assert.equal(v.unique, true, lv.id + ' 유일');
    assert.equal(v.noGuess, true, lv.id + ' 무추측');
    assert.equal(v.pass, true, lv.id);
    assert.equal(v.need, lv.need, lv.id + ' 순서 추론 필요 색 수');
    assert.equal(b.K, lv.k, lv.id + ' K');
    assert.equal(b.n, lv.n, lv.id + ' 격자');
    const ans = lv.answer.map((a) => ({ color: a[0], r: a[1] - 1, c: a[2] - 1 }));
    assert.equal(E.sameGrid(E.paint(b.n, ans), b.target), true, lv.id + ' 정답 재현');
    assert.equal(E.maxLayers(b.n, ans), lv.layers, lv.id + ' 최대 층');
    assert.ok(lv.S === null || (Number.isInteger(lv.S) && lv.S >= 1 && lv.S <= 3));
    assert.ok(E.hint(b, E.newGame(b, lv.S)), lv.id + ' 힌트');
  }
  assert.equal(ids.size, E.LEVELS.length);
});

test('S7 프로토타입 판: 난이도 단계(연습 2 → 5x5 방울 3·4 → 6x6 방울 6 → 금 2판 이상 → 토 → 일)', () => {
  const L = E.LEVELS;
  assert.equal(L[0].n, 3); assert.equal(L[0].k, 1); assert.equal(L[0].S, null);
  assert.equal(L[1].k, 2); assert.equal(L[1].S, null);
  const fri = L.filter((x) => x.spec === '금');
  assert.ok(fri.length >= 2);
  for (const x of fri) { assert.equal(x.n, 5); assert.equal(x.k, 6); assert.equal(x.need, 1); assert.equal(x.S, 2); }
  const sat = L.filter((x) => x.spec === '토');
  assert.ok(sat.length >= 1);
  for (const x of sat) { assert.ok(x.need >= 1); assert.ok(x.layers >= 4); assert.equal(x.S, 2); }
  const sun = L.filter((x) => x.spec === '일');
  assert.ok(sun.length >= 1);
  for (const x of sun) { assert.ok(x.need >= 2); assert.equal(x.S, 1); }
  // 1팀 고정 판에서 온 판은 파일의 판과 모양이 같음
  for (const lv of L.filter((x) => x.source.startsWith('1팀'))) {
    const hit = FIXED.find((f) => f.rows.join('|') === lv.rows.join('|'));
    assert.ok(hit || lv.source.includes('4장'), lv.id + ' 출처 판 없음');
  }
});

test('S7 프로토타입 판: 정답 순서대로 놓으면 전 판이 1회 판정으로 성공', () => {
  for (const lv of E.LEVELS) {
    const b = E.boardOf(lv);
    let st = E.newGame(b, lv.S);
    for (const d of E.answerOf(b)) st = E.drop(b, st, d.color, d.r, d.c).state;
    assert.equal(E.phase(b, st), E.PHASE.SUCCESS, lv.id);
  }
});
