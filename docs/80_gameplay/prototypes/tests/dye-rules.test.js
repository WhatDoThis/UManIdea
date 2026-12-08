'use strict';
// C1 염색 주문소 엔진 규칙 테스트. 실행: node --test docs/80_gameplay/prototypes/tests/
const test = require('node:test');
const assert = require('node:assert/strict');
const path = require('node:path');

const E = require(path.join(__dirname, '..', 'engine', 'dye-engine.js'));
const { R, Y, B, O, P, G, K } = E.COLORS;
const C = E.CONFIG;

// 시험용 판: 모든 칸을 주어진 원색 배열로 덮어씀
function setGrid(s, rows) {
  s.grid = rows.map((row) => row.slice());
}
function fullAndValid(s) {
  for (let r = 0; r < C.SIZE; r++) for (let c = 0; c < C.SIZE; c++) {
    const v = s.grid[r][c];
    if (!(Number.isInteger(v) && v >= 1 && v <= 7)) return false;
  }
  return true;
}
function snapshot(s) { return JSON.stringify(s); }
const BASE_ROWS = [
  [R, Y, B, R, Y],
  [B, R, Y, B, R],
  [Y, B, R, Y, B],
  [R, Y, B, R, Y],
  [B, R, Y, B, R],
];

test('R01 혼합 진리표 전수: 2칸 49조합·3칸 343조합이 비트 합(OR)과 일치', () => {
  const all = [R, Y, B, O, P, G, K];
  let n = 0;
  for (const a of all) for (const b of all) { assert.equal(E.mix([a, b]), a | b); n++; }
  for (const a of all) for (const b of all) for (const c of all) { assert.equal(E.mix([a, b, c]), a | b | c); n++; }
  assert.equal(n, 49 + 343);
});

test('R02 혼합 진리표 이름 대조: 원색 3·2차색 3·3색 혼합 1, 같은 색끼리는 그 색', () => {
  assert.deepEqual([R, Y, B, O, P, G, K], [1, 2, 4, 3, 5, 6, 7]);
  assert.equal(E.mix([R, Y]), O);
  assert.equal(E.mix([R, B]), P);
  assert.equal(E.mix([Y, B]), G);
  assert.equal(E.mix([R, Y, B]), K);
  assert.equal(E.mix([R, R]), R);
  assert.equal(E.mix([Y, Y, Y]), Y);
  assert.equal(E.mix([R, R, Y]), O);
  assert.equal(E.mix([O, B]), K);
  assert.equal(E.mix([O, R]), O);
  assert.equal(E.mix([P, G]), K);
  assert.equal(E.mix([K, R]), K);
  assert.equal(Object.keys(E.COLOR_NAMES).length, 7);
});

test('R03 시작 상태: 5x5 원색만, 주문 3장, 900틱, 점수 0, 배수 1', () => {
  const s = E.createGame(12345);
  assert.equal(s.grid.length, 5);
  for (const row of s.grid) {
    assert.equal(row.length, 5);
    for (const v of row) assert.ok(v === R || v === Y || v === B);
  }
  assert.equal(s.queue.length, 3);
  assert.equal(s.tick, 0);
  assert.equal(C.TOTAL_TICKS, 900);
  assert.equal(C.TICKS_PER_SEC, 10);
  assert.equal(E.timeLeftTicks(s), 900);
  assert.equal(s.score, 0);
  assert.equal(s.mult, 1);
  assert.equal(s.over, false);
});

test('R04 긋기 유효성: 비인접(대각)·길이 1·길이 4·재방문·판 밖 거부, 거부 시 상태 불변', () => {
  const s = E.createGame(1);
  const before = snapshot(s);
  const bad = [
    [[[0, 0], [1, 1]], 'adjacent'],
    [[[0, 0], [0, 2]], 'adjacent'],
    [[[0, 0]], 'length'],
    [[[0, 0], [0, 1], [0, 2], [0, 3]], 'length'],
    [[[0, 0], [0, 1], [0, 0]], 'revisit'],
    [[[0, 4], [0, 5]], 'bounds'],
    [[[-1, 0], [0, 0]], 'bounds'],
  ];
  for (const [p, reason] of bad) {
    assert.deepEqual(E.validateStroke(s, p), { ok: false, reason });
    const res = E.applyStroke(s, p);
    assert.equal(res.ok, false);
    assert.equal(res.reason, reason);
    assert.equal(snapshot(s), before);
  }
  assert.equal(E.validateStroke(s, [[0, 0], [0, 1]]).ok, true);
  assert.equal(E.validateStroke(s, [[0, 0], [1, 0], [1, 1]]).ok, true);
});

test('R05 긋기 결과: 혼합색 1칸이 마지막 칸 자리에 생기고 낙하 뒤 빈칸 0', () => {
  const s = E.createGame(7);
  setGrid(s, BASE_ROWS);
  // 가로 2칸: (4,0)=B + (4,1)=R -> 보라가 (4,1)
  let res = E.applyStroke(s, [[4, 0], [4, 1]]);
  assert.equal(res.ok, true);
  assert.equal(res.color, P);
  assert.deepEqual(res.at, [4, 1]);
  assert.equal(s.grid[4][1], P);
  assert.ok(fullAndValid(s));
  // 0열은 한 칸씩 내려옴: 예전 (3,0)=R 이 (4,0) 으로
  assert.equal(s.grid[4][0], R);
  assert.equal(s.grid[3][0], Y);
  assert.equal(s.grid[1][0], R);
  // 2~4열은 그대로
  for (let r = 0; r < 5; r++) for (let c = 2; c < 5; c++) assert.equal(s.grid[r][c], BASE_ROWS[r][c]);
  // 세로 3칸: 아래에서 위로 그으면 결과 칸은 낙하해 바닥 쪽으로 감
  setGrid(s, BASE_ROWS);
  res = E.applyStroke(s, [[4, 2], [3, 2], [2, 2]]); // Y+B+R = 검정, 마지막 칸 (2,2)
  assert.equal(res.color, K);
  assert.deepEqual(res.at, [4, 2]);
  assert.equal(s.grid[4][2], K);
  assert.equal(s.grid[3][2], Y); // 예전 (1,2)
  assert.equal(s.grid[2][2], B); // 예전 (0,2)
  assert.ok(fullAndValid(s));
  assert.equal(s.strokes, 2);
});

test('R06 납품 일치: 점수 += 기본점 x 배수, 배수 +1, 가장 오래된 같은 색 주문 제거', () => {
  const s = E.createGame(3);
  setGrid(s, BASE_ROWS);
  s.queue = [{ id: 1, color: G, born: 0 }, { id: 2, color: P, born: 0 }, { id: 3, color: P, born: 0 }];
  E.applyStroke(s, [[4, 0], [4, 1]]); // 보라 at (4,1)
  const res = E.deliver(s, 4, 1);
  assert.equal(res.ok, true);
  assert.equal(res.matched, true);
  assert.equal(res.orderId, 2);
  assert.equal(res.gain, C.BASE_SCORE[P] * 1);
  assert.equal(s.score, 100);
  assert.equal(s.mult, 2);
  assert.deepEqual(s.queue.map((o) => o.id), [1, 3]);
  assert.equal(s.delivered, 1);
  assert.ok(fullAndValid(s));
  // 두 번째 납품은 x2
  setGrid(s, BASE_ROWS);
  E.applyStroke(s, [[4, 0], [4, 1]]);
  const res2 = E.deliver(s, 4, 1);
  assert.equal(res2.gain, 200);
  assert.equal(s.score, 300);
  assert.equal(s.mult, 3);
});

test('R07 배수 상한 5, 검정 기본점 250', () => {
  const s = E.createGame(3);
  assert.equal(C.MAX_MULT, 5);
  assert.equal(C.BASE_SCORE[K], 250);
  for (let i = 0; i < 7; i++) {
    setGrid(s, BASE_ROWS);
    s.queue = [{ id: 100 + i, color: K, born: 0 }, { id: 900, color: G, born: 0 }];
    E.applyStroke(s, [[4, 2], [3, 2], [2, 2]]);
    const res = E.deliver(s, 4, 2);
    assert.equal(res.gain, 250 * Math.min(5, i + 1));
  }
  assert.equal(s.mult, 5);
});

test('R08 납품 불일치: 점수 불변, 배수 1 로 초기화, 칸 낭비 +1, 판은 가득', () => {
  const s = E.createGame(3);
  setGrid(s, BASE_ROWS);
  s.queue = [{ id: 1, color: G, born: 0 }];
  s.mult = 4;
  s.score = 700;
  E.applyStroke(s, [[4, 0], [4, 1]]); // 보라
  const res = E.deliver(s, 4, 1);
  assert.equal(res.ok, true);
  assert.equal(res.matched, false);
  assert.equal(s.score, 700);
  assert.equal(s.mult, 1);
  assert.equal(s.wasted, 1);
  assert.equal(s.queue.length, 1);
  assert.ok(fullAndValid(s));
  assert.notEqual(s.grid[4][1], P);
});

test('R09 원색 칸 탭은 거부(납품 불가), 상태 불변', () => {
  const s = E.createGame(3);
  setGrid(s, BASE_ROWS);
  const before = snapshot(s);
  const res = E.deliver(s, 0, 0);
  assert.deepEqual(res, { ok: false, reason: 'primary' });
  assert.equal(snapshot(s), before);
  assert.equal(E.deliver(s, 9, 9).reason, 'bounds');
});

test('R10 대기줄 초과 종료: 아무것도 안 하면 6장째에서 overflow', () => {
  const s = E.createGame(42);
  E.tick(s, C.TOTAL_TICKS);
  assert.equal(s.over, true);
  assert.equal(s.overReason, 'overflow');
  assert.equal(s.queue.length, C.QUEUE_LIMIT + 1);
  assert.equal(C.QUEUE_LIMIT, 5);
  // 3장으로 시작하므로 3번째 정시 주문에서 끝남
  assert.equal(s.tick, E.orderInterval(0) + E.orderInterval(1) + E.orderInterval(2));
  assert.ok(s.tick < C.TOTAL_TICKS);
});

test('R11 90초 종료: 대기줄을 비우며 진행하면 900틱에 time, 종료 뒤 행동·틱 무효', () => {
  const s = E.createGame(42);
  while (!s.over) {
    s.queue = s.queue.slice(0, 1); // 시험용: 대기줄을 인위로 낮게 유지
    E.tick(s, 1);
  }
  assert.equal(s.overReason, 'time');
  assert.equal(s.tick, 900);
  assert.equal(E.timeLeftTicks(s), 0);
  const before = snapshot(s);
  assert.deepEqual(E.applyStroke(s, [[0, 0], [0, 1]]), { ok: false, reason: 'over' });
  assert.deepEqual(E.deliver(s, 0, 0), { ok: false, reason: 'over' });
  E.tick(s, 50);
  assert.equal(snapshot(s), before);
});

test('R12 같은 시드 = 같은 판·같은 주문 순서, 다른 시드 = 다른 판', () => {
  const a = E.createGame(20261205);
  const b = E.createGame(20261205);
  assert.equal(snapshot(a), snapshot(b));
  assert.deepEqual(E.orderSequence(20261205, 60), E.orderSequence(20261205, 60));
  let diff = 0;
  for (let seed = 1; seed <= 20; seed++) {
    if (JSON.stringify(E.createGame(seed).grid) !== JSON.stringify(E.createGame(seed + 1000).grid)) diff++;
  }
  assert.equal(diff, 20);
  assert.equal(E.seedFromString('20261205'), E.seedFromString('20261205'));
  assert.notEqual(E.seedFromString('20261205'), E.seedFromString('20261206'));
});

test('R13 주문 순서는 플레이와 무관: 행동이 달라도 k번째 주문 색은 orderSequence 와 같음', () => {
  const seed = 777;
  const seq = E.orderSequence(seed, 300);
  for (const mode of [0, 1]) {
    const s = E.createGame(seed);
    const seen = new Map();
    const note = () => { for (const o of s.queue) seen.set(o.id, o.color); };
    note();
    let i = 0;
    while (!s.over) {
      E.tick(s, 3);
      note();
      const strokes = E.listStrokes(s);
      const p = strokes[(i * (mode ? 7 : 13) + mode) % strokes.length];
      const res = E.applyStroke(s, p);
      if (res.ok && res.color !== R && res.color !== Y && res.color !== B) E.deliver(s, res.at[0], res.at[1]);
      note();
      i++;
    }
    assert.ok(seen.size >= 6);
    for (const [id, color] of seen) assert.equal(color, seq[id], 'order #' + id);
  }
});

test('R14 같은 시드 + 같은 행동 기록 = 같은 최종 상태 (재현)', () => {
  function run() {
    const s = E.createGame(555);
    let i = 0;
    while (!s.over) {
      E.tick(s, 5);
      const strokes = E.listStrokes(s);
      const res = E.applyStroke(s, strokes[(i * 31) % strokes.length]);
      if (res.ok && E.isMixed(res.color)) E.deliver(s, res.at[0], res.at[1]);
      i++;
    }
    return snapshot(s);
  }
  assert.equal(run(), run());
});

test('R15 풀 수 없는 상태 없음: 시드 60개 무작위 진행 중 가능한 긋기는 항상 268개, 판은 항상 가득', () => {
  let checks = 0;
  for (let seed = 1; seed <= 60; seed++) {
    const s = E.createGame(seed);
    let x = seed * 2654435761 >>> 0;
    while (!s.over) {
      const strokes = E.listStrokes(s);
      assert.equal(strokes.length, 268);
      assert.ok(fullAndValid(s));
      x = (Math.imul(x, 1664525) + 1013904223) >>> 0;
      const p = strokes[x % strokes.length];
      assert.equal(E.validateStroke(s, p).ok, true);
      const res = E.applyStroke(s, p);
      if (E.isMixed(res.color) && (x & 1)) E.deliver(s, res.at[0], res.at[1]);
      E.tick(s, 4);
      checks++;
    }
    assert.ok(fullAndValid(s));
  }
  assert.ok(checks > 1000);
});

test('R16 난이도 상승: 주문 간격은 줄기만 하고 하한에서 멈춤, 검정 주문은 6번째 주문부터', () => {
  let prev = Infinity;
  for (let n = 0; n < 80; n++) {
    const v = E.orderInterval(n);
    assert.ok(v <= prev);
    assert.ok(v >= C.ORDER_INTERVAL_MIN);
    prev = v;
  }
  assert.equal(E.orderInterval(0), C.ORDER_INTERVAL_START);
  assert.equal(E.orderInterval(79), C.ORDER_INTERVAL_MIN);
  let lateK = 0;
  for (let seed = 1; seed <= 200; seed++) {
    const seq = E.orderSequence(seed, 40);
    for (let k = 0; k < C.BLACK_FROM_ORDER; k++) assert.notEqual(seq[k], K);
    for (const col of seq) assert.ok(col === O || col === P || col === G || col === K);
    if (seq.slice(C.BLACK_FROM_ORDER).includes(K)) lateK++;
  }
  assert.ok(lateK >= 190);
});

test('R17 대기줄이 비면 즉시 다음 주문 1장', () => {
  const s = E.createGame(9);
  setGrid(s, BASE_ROWS);
  s.queue = [{ id: 2, color: P, born: 0 }];
  s.nextOrderId = 3;
  E.applyStroke(s, [[4, 0], [4, 1]]);
  const res = E.deliver(s, 4, 1);
  assert.equal(res.matched, true);
  assert.equal(s.queue.length, 1);
  assert.equal(s.queue[0].id, 3);
  assert.equal(s.queue[0].color, E.orderSequence(9, 4)[3]);
});

test('R18 상태는 순수 자료: JSON 왕복 뒤 계속 진행 가능, clone 은 원본과 독립', () => {
  const s = E.createGame(31);
  E.tick(s, 30);
  const t = JSON.parse(JSON.stringify(s));
  const u = E.clone(s);
  E.applyStroke(u, [[0, 0], [0, 1]]);
  assert.notEqual(snapshot(u), snapshot(s));
  assert.equal(snapshot(t), snapshot(s));
  E.applyStroke(s, [[0, 0], [0, 1]]);
  E.applyStroke(t, [[0, 0], [0, 1]]);
  E.tick(s, 100); E.tick(t, 100);
  assert.equal(snapshot(t), snapshot(s));
});

test('R19 엔진은 DOM·실시간 시계·내장 난수에 의존하지 않음 (원문 점검)', () => {
  const src = require('node:fs').readFileSync(path.join(__dirname, '..', 'engine', 'dye-engine.js'), 'utf8');
  for (const word of ['document', 'window', 'Date', 'performance', 'Math.random', 'setTimeout', 'setInterval', 'requestAnimationFrame']) {
    assert.equal(src.includes(word), false, word);
  }
});

test('R20 다시 하기: 같은 시드로 새로 만들면 처음 상태와 같음', () => {
  const s = E.createGame(88);
  const first = snapshot(s);
  E.tick(s, 200);
  assert.equal(snapshot(E.createGame(88)), first);
  assert.equal(E.createGame(88).seed, 88);
});

test('R21 정시 주문 도착 틱 = Σ_{j=0..k} max(14, 45 − j) (k = 정시 주문 번호 0부터, 01 8장 식, 검수 2회차 Q3)', () => {
  const s = E.createGame(31);
  const arrive = [];
  let seen = s.timedOrders;
  s.queue = [];                       // 대기줄 비움 → overflow 없이 끝까지 진행 (즉시 보충은 납품 때만 생김)
  while (!s.over && s.tick < C.TOTAL_TICKS) {
    E.tick(s, 1);
    if (s.timedOrders !== seen) { arrive.push(s.tick); seen = s.timedOrders; s.queue = []; }
  }
  const expect = [];
  let acc = 0;
  for (let k = 0; acc + Math.max(14, 45 - k) <= C.TOTAL_TICKS; k++) { acc += Math.max(14, 45 - k); expect.push(acc); }
  assert.deepEqual(arrive, expect.filter((t) => t <= C.TOTAL_TICKS));
  assert.deepEqual(arrive.slice(0, 3), [45, 89, 132]);   // 4.5초, 8.9초, 13.2초
});
