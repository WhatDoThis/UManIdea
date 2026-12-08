'use strict';
// C1 염색 주문소 봇 모의 플레이 (통계 출력 테스트). 봇은 사람이 아님: 숙련 폭의 기계 추정이지 재미 측정이 아님.
// 실행: node --test docs/80_gameplay/prototypes/tests/dye-sim.test.js
const test = require('node:test');
const assert = require('node:assert/strict');
const path = require('node:path');

const E = require(path.join(__dirname, '..', 'engine', 'dye-engine.js'));
const C = E.CONFIG;
const STROKES = E.listStrokes(E.createGame(1));
const SEED_FROM = 1;
const SEED_TO = 200;
const ACTION_TICKS = 8; // 봇 행동 간격 0.8초 (모든 봇 공통, 손 속도 차이를 없애고 판단 차이만 봄)

function lcg(seed) {
  let x = (seed * 2654435761) >>> 0;
  return () => { x = (Math.imul(x, 1664525) + 1013904223) >>> 0; return x / 4294967296; };
}
function mixedCells(s) {
  const out = [];
  for (let r = 0; r < C.SIZE; r++) for (let c = 0; c < C.SIZE; c++) if (E.isMixed(s.grid[r][c])) out.push([r, c]);
  return out;
}
function makeable(s) { // 한 번 그어 만들 수 있는 색 -> 최단 길이
  const m = {};
  for (const p of STROKES) {
    const col = E.strokeColor(s, p);
    if (!(col in m) || p.length < m[col]) m[col] = p.length;
  }
  return m;
}

// 봇 1: 무작위. 혼합색 칸이 있으면 절반 확률로 아무 칸이나 납품, 아니면 아무 긋기
function randomBot(s, rnd) {
  const cells = mixedCells(s);
  if (cells.length && rnd() < 0.5) return { type: 'deliver', at: cells[Math.floor(rnd() * cells.length)] };
  return { type: 'stroke', path: STROKES[Math.floor(rnd() * STROKES.length)] };
}

// 봇 2: 탐욕. 지금 납품 가능한 칸 -> 가장 오래된 주문 색을 만드는 긋기 -> 없으면 무작위 원색 긋기
function greedyBot(s, rnd) {
  const cells = mixedCells(s);
  for (const o of s.queue) {
    const hit = cells.find(([r, c]) => s.grid[r][c] === o.color);
    if (hit) return { type: 'deliver', at: hit };
  }
  for (const o of s.queue) {
    let best = null;
    for (const p of STROKES) {
      if (E.strokeColor(s, p) !== o.color) continue;
      if (!best || p.length < best.length) best = p;
      if (best.length === 2) break;
    }
    if (best) return { type: 'stroke', path: best };
  }
  return { type: 'stroke', path: STROKES[Math.floor(rnd() * STROKES.length)] };
}

// 봇 3: 1수 앞. 후보 행동을 사본에 적용한 뒤 "다음 한 수로 처리 가능한 주문"까지 값에 넣음
// 사본의 보충 난수는 고정 값으로 바꿔 실제 다음 물감을 엿보지 않음
function pendingNeeds(s) {
  const have = {};
  for (const [r, c] of mixedCells(s)) have[s.grid[r][c]] = (have[s.grid[r][c]] || 0) + 1;
  const needs = [];
  for (const o of s.queue) {
    if (have[o.color] > 0) have[o.color]--;
    else needs.push(o.color);
  }
  return needs;
}
function futureValue(s) {
  const m = makeable(s);
  let v = 0;
  let age = s.queue.length;
  for (const col of pendingNeeds(s)) {
    if (m[col]) v += C.BASE_SCORE[col] * (m[col] === 2 ? 1 : 0.8) * (1 + 0.1 * age);
    age--;
  }
  return v;
}
function lookaheadBot(s, rnd) {
  const cells = mixedCells(s);
  let best = null;
  let bestV = -Infinity;
  const consider = (action, v) => { if (v > bestV) { bestV = v; best = action; } };
  for (const o of s.queue) {
    const hit = cells.find(([r, c]) => s.grid[r][c] === o.color);
    if (!hit) continue;
    const t = E.clone(s); t.rngBoard = 12345;
    E.deliver(t, hit[0], hit[1]);
    consider({ type: 'deliver', at: hit }, C.BASE_SCORE[o.color] * s.mult + 0.3 * futureValue(t));
  }
  if (best) return best;
  const needs = pendingNeeds(s);
  const needSet = new Set(needs);
  let cands = STROKES.filter((p) => needSet.has(E.strokeColor(s, p)));
  const direct = cands.length > 0;
  if (!direct) cands = STROKES;
  for (const p of cands) {
    const col = E.strokeColor(s, p);
    const usesMixed = p.some(([r, c]) => E.isMixed(s.grid[r][c]));
    const t = E.clone(s); t.rngBoard = 12345;
    E.applyStroke(t, p);
    let v = 0.3 * futureValue(t);
    if (direct) v += 0.9 * C.BASE_SCORE[col] * s.mult * (1 + 0.1 * (s.queue.length - needs.indexOf(col)));
    else if (E.isMixed(col) && !usesMixed) v -= 60; // 주문에 없는 혼합색을 새로 만들면 감점
    if (p.length === 3) v -= 5;
    v += rnd() * 0.01;
    consider({ type: 'stroke', path: p }, v);
  }
  return best;
}

function situationKey(s) {
  const front = s.queue[0].color;
  const cells = mixedCells(s);
  let how;
  if (cells.some(([r, c]) => s.grid[r][c] === front)) how = 'ready';
  else { const m = makeable(s)[front]; how = m === 2 ? 'pair' : m === 3 ? 'triple' : 'none'; }
  const q = s.queue.length <= 2 ? 'q1-2' : s.queue.length <= 4 ? 'q3-4' : 'q5';
  return front + '/' + how + '/' + q;
}

function playGame(seed, bot, actionTicks, trace) {
  const s = E.createGame(seed);
  const rnd = lcg(seed);
  const orderKinds = new Set(s.queue.map((o) => o.color));
  while (true) {
    E.tick(s, actionTicks);
    for (const o of s.queue) orderKinds.add(o.color);
    if (s.over) break;
    if (trace) {
      const key = situationKey(s);
      trace.situations.add(key);
      trace.decisions++;
      if (!key.includes('/none/')) trace.frontDoable++;
    }
    const a = bot(s, rnd);
    if (a.type === 'deliver') E.deliver(s, a.at[0], a.at[1]);
    else {
      const res = E.applyStroke(s, a.path);
      assert.equal(res.ok, true);
      if (trace) trace.recipes.add(res.inputs.slice().sort().join('+') + '=' + res.color);
    }
    for (const o of s.queue) orderKinds.add(o.color);
  }
  return { score: s.score, reason: s.overReason, tick: s.tick, delivered: s.delivered, wasted: s.wasted, maxMult: s.maxMult, orderKinds: orderKinds.size };
}

function summarize(rows) {
  const scores = rows.map((r) => r.score).sort((a, b) => a - b);
  const n = scores.length;
  const mean = scores.reduce((a, b) => a + b, 0) / n;
  const median = n % 2 ? scores[(n - 1) / 2] : (scores[n / 2 - 1] + scores[n / 2]) / 2;
  const avg = (f) => rows.reduce((a, r) => a + f(r), 0) / n;
  return {
    n, mean, median, min: scores[0], max: scores[n - 1],
    time: rows.filter((r) => r.reason === 'time').length,
    overflow: rows.filter((r) => r.reason === 'overflow').length,
    delivered: avg((r) => r.delivered), wasted: avg((r) => r.wasted), maxMult: avg((r) => r.maxMult), endSec: avg((r) => r.tick) / 10,
  };
}
function runAll(bot, actionTicks) {
  const rows = [];
  for (let seed = SEED_FROM; seed <= SEED_TO; seed++) rows.push(playGame(seed, bot, actionTicks));
  return rows;
}
const f1 = (x) => x.toFixed(1);
const BOTS = [['무작위', randomBot], ['탐욕', greedyBot], ['1수 앞', lookaheadBot]];
const cache = {};
function stats(name, bot, ticks) {
  const key = name + '@' + ticks;
  if (!cache[key]) cache[key] = summarize(runAll(bot, ticks));
  return cache[key];
}

test('S1 봇 3종 x 시드 200개: 전 판이 time 또는 overflow 로 끝나고 점수 통계 출력', () => {
  const lines = ['[SIM-1] 봇 3종 x 시드 ' + SEED_FROM + '~' + SEED_TO + ', 행동 간격 ' + ACTION_TICKS + '틱(0.8초)',
    '| 봇 | 판 수 | 평균 | 중앙값 | 최저 | 최고 | 90초 종료 | 대기줄 초과 | 평균 종료 시각(초) | 평균 납품 | 평균 낭비 | 평균 최고 배수 |'];
  for (const [name, bot] of BOTS) {
    const st = stats(name, bot, ACTION_TICKS);
    assert.equal(st.time + st.overflow, st.n);
    assert.equal(st.n, SEED_TO - SEED_FROM + 1);
    lines.push('| ' + [name, st.n, f1(st.mean), f1(st.median), st.min, st.max, st.time, st.overflow, f1(st.endSec), f1(st.delivered), f1(st.wasted), f1(st.maxMult)].join(' | ') + ' |');
  }
  console.log(lines.join('\n'));
});

test('S2 숙련 폭: 탐욕 평균 > 무작위 평균 x 3, 1수 앞 / 탐욕 비는 출력만 (우열을 가정하지 않음)', () => {
  const r = stats('무작위', randomBot, ACTION_TICKS);
  const g = stats('탐욕', greedyBot, ACTION_TICKS);
  const l = stats('1수 앞', lookaheadBot, ACTION_TICKS);
  console.log(['[SIM-2] 봇 간 평균 점수 비',
    '| 비교 | 비 |',
    '| 탐욕 / 무작위 | ' + (g.mean / Math.max(1, r.mean)).toFixed(2) + ' |',
    '| 1수 앞 / 탐욕 | ' + (l.mean / g.mean).toFixed(2) + ' |',
    '| 1수 앞 / 무작위 | ' + (l.mean / Math.max(1, r.mean)).toFixed(2) + ' |'].join('\n'));
  assert.ok(g.mean > r.mean * 3);
  assert.ok(Number.isFinite(l.mean / g.mean));
});

test('S3 행동 간격 민감도: 5·8·12·16·20틱에서 탐욕·1수 앞 봇 통계 출력', () => {
  const lines = ['[SIM-3] 행동 간격별 (시드 ' + SEED_FROM + '~' + SEED_TO + ')',
    '| 봇 | 행동 간격(초) | 평균 | 중앙값 | 90초 종료 | 대기줄 초과 | 평균 종료 시각(초) | 평균 납품 |'];
  for (const ticks of [5, 8, 12, 16, 20]) {
    for (const [name, bot] of BOTS.slice(1)) {
      const st = stats(name, bot, ticks);
      lines.push('| ' + [name, (ticks / 10).toFixed(1), f1(st.mean), f1(st.median), st.time, st.overflow, f1(st.endSec), f1(st.delivered)].join(' | ') + ' |');
    }
  }
  console.log(lines.join('\n'));
  assert.ok(stats('탐욕', greedyBot, 5).mean > stats('탐욕', greedyBot, 16).mean);
});

test('S4 판 번호별 새 요소: 30판 연속(시드 1~30, 1수 앞 봇)에서 주문 종류·혼합 조합·상황 종류의 누적', () => {
  const recipesAll = new Set();
  const situAll = new Set();
  const lines = ['[SIM-4] 판 번호별 누적 (1수 앞 봇, 시드 1~30, 행동 간격 0.8초)',
    '| 판 | 이 판 주문 종류 | 이 판 혼합 조합 | 누적 혼합 조합 | 이 판 상황 종류 | 누적 상황 종류 | 새 상황 |'];
  let lastNewGame = 0;
  const newGames = [];
  let perGameSitu = 0;
  let decisions = 0;
  let frontDoable = 0;
  for (let g = 1; g <= 30; g++) {
    const trace = { recipes: new Set(), situations: new Set(), decisions: 0, frontDoable: 0 };
    const res = playGame(g, lookaheadBot, ACTION_TICKS, trace);
    let fresh = 0;
    for (const k of trace.situations) if (!situAll.has(k)) { situAll.add(k); fresh++; }
    for (const k of trace.recipes) recipesAll.add(k);
    if (fresh > 0) { lastNewGame = g; newGames.push(g + '(+' + fresh + ')'); }
    perGameSitu += trace.situations.size;
    decisions += trace.decisions;
    frontDoable += trace.frontDoable;
    lines.push('| ' + [g, res.orderKinds, trace.recipes.size, recipesAll.size, trace.situations.size, situAll.size, fresh].join(' | ') + ' |');
    assert.ok(res.orderKinds <= 4);
  }
  lines.push('[SIM-4] 새 상황이 나온 판: ' + newGames.join(', '));
  lines.push('[SIM-4] 상황 = (맨 앞 주문 색 4종) x (바로 납품 가능·2칸 긋기·3칸 긋기·한 수로 불가) x (대기줄 1~2·3~4·5장) = 이론 최대 48종');
  lines.push('[SIM-4] 판당 평균 상황 종류 ' + f1(perGameSitu / 30) + ', 30판 누적 ' + situAll.size + ', 새 상황이 마지막으로 나온 판 ' + lastNewGame);
  lines.push('[SIM-4] 맨 앞 주문을 한 수(긋기 1회 또는 납품 1회)로 처리할 수 있었던 결정 시점 비율 ' + (100 * frontDoable / decisions).toFixed(1) + '% (' + frontDoable + '/' + decisions + ')');
  console.log(lines.join('\n'));
  assert.ok(situAll.size <= 48);
});
