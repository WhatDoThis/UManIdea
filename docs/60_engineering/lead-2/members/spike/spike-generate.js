/* 스파이크 (a): overpaint-engine.js 로 판 생성 + 풀이 검증 소요 시간
 * - 실행: node spike-generate.js   (외부 라이브러리 0, 설치 0)
 * - 원본 엔진은 require 만 함 (docs/80_gameplay 수정 없음)
 * - 생성기 = Python tools/gen_core.py 의 무작위 걸러내기를 JS 로 최소 이식
 *   (칸 K개 무작위 + 순서 섞기 → 전 색 노출 → cover ≤ 85% → 유일해 + 무추측(verifyBoard) → 요일 조건)
 * - 미포함: 재발 방지 기준 B·C·D, 지표 m.*, 덧칠+ keystone·guess (JS 엔진에 없음) → 실제 출하 생성보다 가벼움
 * - 난수: mulberry32 (Python random 과 다른 수열 → 묶음 바이트 재현 대상 아님)
 */
'use strict';
var path = require('path');
var E = require(path.resolve(__dirname, '../../../../80_gameplay/prototypes/engine/overpaint-engine.js'));
var BUNDLE = path.resolve(__dirname, '../../../../80_gameplay/boards/daily_2027.json');

var COLORS = 'RBYGPO';
var COVER_CAP = 0.85;
var REPEAT = 3;
// 현행 요일 사양 (02_generator-and-difficulty.md 8장 = gen_core.py DAILY_SPECS)
var SPECS = {
  '월·화': { n: 5, k: 4, cond: function (v, d) { return v.need === 0; } },
  '수·목': { n: 6, k: 6, cond: function (v, d) { return v.need === 0; } },
  '금': { n: 5, k: 6, cond: function (v, d) { return v.need >= 1; } },
  '토': { n: 5, k: 6, cond: function (v, d) { return v.need >= 1 && d >= 4; } },
  '일': { n: 5, k: 6, cond: function (v, d) { return v.need >= 2; } },
  // 덧칠+ 월·화 안A (02 문서 12.1): 5×5·5, need ≥ 1. keystone·guess 는 JS 엔진에 없어 제외
  '덧칠+월·화(안A)': { n: 5, k: 5, cond: function (v, d) { return v.need >= 1; } }
};
var WEEK = ['일', '월·화', '월·화', '수·목', '수·목', '금', '토']; // getUTCDay 0=일

function mulberry32(a) {
  return function () {
    a |= 0; a = a + 0x6D2B79F5 | 0;
    var t = Math.imul(a ^ a >>> 15, 1 | a);
    t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t;
    return ((t ^ t >>> 14) >>> 0) / 4294967296;
  };
}

function randomDrops(n, k, rnd) {
  var cells = [];
  for (var i = 0; i < n * n; i++) cells.push(i);
  for (i = cells.length - 1; i > 0; i--) { var j = Math.floor(rnd() * (i + 1)); var t = cells[i]; cells[i] = cells[j]; cells[j] = t; }
  var drops = [];
  for (i = 0; i < k; i++) drops.push({ color: COLORS[i], r: Math.floor(cells[i] / n), c: cells[i] % n });
  for (i = drops.length - 1; i > 0; i--) { j = Math.floor(rnd() * (i + 1)); t = drops[i]; drops[i] = drops[j]; drops[j] = t; }
  return drops;
}

// 1판 생성. 반환 { board, tries }
function generate(spec, rnd) {
  var tries = 0;
  for (;;) {
    tries++;
    var drops = randomDrops(spec.n, spec.k, rnd);
    var target = E.paint(spec.n, drops);
    var seen = {}, covered = 0;
    target.forEach(function (v) { if (v !== null) { seen[v] = 1; covered++; } });
    if (Object.keys(seen).length < spec.k) continue;
    if (covered / (spec.n * spec.n) > COVER_CAP) continue;
    var board = { n: spec.n, K: spec.k, colors: COLORS.slice(0, spec.k).split(''), target: target };
    var v = E.verifyBoard(board);
    if (!v.pass) continue;
    if (!spec.cond(v, E.maxLayers(spec.n, drops))) continue;
    return { board: board, tries: tries };
  }
}

function median(a) { var s = a.slice().sort(function (x, y) { return x - y; }); return s[Math.floor(s.length / 2)]; }
function ms(t0) { return Number(process.hrtime.bigint() - t0) / 1e6; }
function f(x) { return x.toFixed(1); }

function specOfDate(d) { return WEEK[d.getUTCDay()]; }

console.log('# spike-generate (a) 판 생성·풀이 검증 시간');
console.log('node ' + process.version + ' | ' + process.platform + ' ' + process.arch + ' | 반복 ' + REPEAT + '회 중앙값');
console.log('');

// 1) 사양별 1판 생성 (시드 3개 = 반복 3회)
console.log('## 1. 사양별 1판 생성 (ms, 시도 수)');
Object.keys(SPECS).forEach(function (name) {
  var times = [], tries = [];
  for (var r = 0; r < REPEAT; r++) {
    var rnd = mulberry32(20270000 + r);
    var t0 = process.hrtime.bigint();
    var g = generate(SPECS[name], rnd);
    times.push(ms(t0)); tries.push(g.tries);
  }
  console.log(name + ': ' + times.map(f).join(' / ') + ' → 중앙값 ' + f(median(times)) + ' ms | 시도 ' + tries.join(' / '));
});
console.log('');

// 2) 1년분 365판 (2027-01-01 ~ 12-31, 요일 사양 배정)
console.log('## 2. 1년분 365판 생성 (2027 달력, 현행 요일 사양)');
var yearTimes = [], perSpec = {}, perBoard = {};
for (var r = 0; r < REPEAT; r++) {
  var rnd = mulberry32(20272027 + r), cnt = 0, spent = {};
  var t0 = process.hrtime.bigint();
  for (var d = new Date(Date.UTC(2027, 0, 1)); d.getUTCFullYear() === 2027; d.setUTCDate(d.getUTCDate() + 1)) {
    var s = specOfDate(d), t1 = process.hrtime.bigint();
    generate(SPECS[s], rnd); cnt++;
    var dt = ms(t1); spent[s] = (spent[s] || 0) + dt; (perBoard[s] = perBoard[s] || []).push(dt);
  }
  yearTimes.push(ms(t0));
  Object.keys(spent).forEach(function (k) { (perSpec[k] = perSpec[k] || []).push(spent[k]); });
  if (cnt !== 365) throw new Error('판 수 ' + cnt);
}
console.log('365판 합계: ' + yearTimes.map(f).join(' / ') + ' → 중앙값 ' + f(median(yearTimes)) + ' ms');
Object.keys(perSpec).forEach(function (k) { console.log('  ' + k + ' 소계 중앙값 ' + f(median(perSpec[k])) + ' ms'); });
console.log('1판 분포 (3회 합산, ms): 사양 | 판 수 | p50 | p95 | 최대');
Object.keys(perBoard).forEach(function (k) { var a = perBoard[k].slice().sort(function (x, y) { return x - y; }); console.log('  ' + k + ' | ' + a.length + ' | ' + f(a[Math.floor(a.length * 0.5)]) + ' | ' + f(a[Math.floor(a.length * 0.95)]) + ' | ' + f(a[a.length - 1])); });
console.log('');

// 3) 기존 묶음 daily_2027.json 365판 풀이 검증 (verifyBoard)
console.log('## 3. daily_2027.json 365판 풀이 검증 (verifyBoard, 실행 시 검증 비용)');
var bundle = require(BUNDLE).boards;
function toBoard(b) {
  var target = b.target.split('').map(function (ch) { return ch === '.' ? null : ch; });
  var cols = {}; target.forEach(function (v) { if (v) cols[v] = 1; });
  return { n: b.n, K: b.k, colors: Object.keys(cols), target: target };
}
var vTimes = [], passCnt = 0, one = [];
for (r = 0; r < REPEAT; r++) {
  passCnt = 0;
  t0 = process.hrtime.bigint();
  bundle.forEach(function (b) { if (E.verifyBoard(toBoard(b)).pass) passCnt++; });
  vTimes.push(ms(t0));
  t0 = process.hrtime.bigint();
  E.verifyBoard(toBoard(bundle[0])); E.ahaOf(toBoard(bundle[0]));
  one.push(ms(t0));
}
console.log('365판 검증: ' + vTimes.map(f).join(' / ') + ' → 중앙값 ' + f(median(vTimes)) + ' ms | 통과 ' + passCnt + ' / ' + bundle.length);
console.log('1판(' + bundle[0].id + ') verifyBoard + ahaOf: ' + one.map(function (x) { return x.toFixed(2); }).join(' / ') + ' → 중앙값 ' + median(one).toFixed(2) + ' ms');
