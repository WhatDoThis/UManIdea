/* 단서 편지 혼자 모드(V7) 규칙 엔진 + 단서 유일성 검증기 + 시드 고정 생성기 (8팀 팀원 3, 2026-12-05)
 * - 화면 요소를 쓰지 않는 순수 함수 모듈. Node: require(), 브라우저: 전역 MixEngine
 * - 칸 번호 i = 행 * n + 열 (0부터). 문서 표기 (3,2) = 칸 번호 2 * n + 1
 * - 배치 = { R: 칸 번호, B: 칸 번호, Y: 칸 번호 } (색당 방울 1개, 한 칸 1방울)
 * - 판 = { n, clues, answer }  clues: 길이 n*n, 공개 칸은 색 글자('.' = 빈칸 단서), 가린 칸은 null
 * - 상태 = { chips, submits, solved, last }  (판 정보·정답을 담지 않음, JSON 직렬화 가능)
 */
(function (root, factory) {
  var api = factory();
  if (typeof module === 'object' && module && module.exports) module.exports = api;
  else root.MixEngine = api;
})(typeof globalThis !== 'undefined' ? globalThis : this, function () {
  'use strict';

  var COLORS = ['R', 'B', 'Y'];
  var BIT = { R: 1, B: 2, Y: 4 };
  // 혼합표: 성분 집합(비트) → 색 글자. 0 = 빈칸
  var MIX_BY_MASK = ['.', 'R', 'B', 'P', 'Y', 'O', 'G', 'K'];
  var MASK_OF = { '.': 0, R: 1, B: 2, P: 3, Y: 4, O: 5, G: 6, K: 7 };
  var MIX_TABLE = [
    { parts: [], out: '.' }, { parts: ['R'], out: 'R' }, { parts: ['B'], out: 'B' }, { parts: ['Y'], out: 'Y' },
    { parts: ['R', 'B'], out: 'P' }, { parts: ['R', 'Y'], out: 'O' }, { parts: ['B', 'Y'], out: 'G' },
    { parts: ['R', 'B', 'Y'], out: 'K' }
  ];
  // 색 외 기호: 화면·인쇄에서 색과 함께 적는 한글 표지
  var LABEL = { R: '빨', B: '파', Y: '노', P: '보', O: '주', G: '초', K: '검', '.': '빈', '?': '?' };
  var NAME = { R: '빨강', B: '파랑', Y: '노랑', P: '보라', O: '주황', G: '초록', K: '검정', '.': '빈칸' };
  var RULES = {
    n: 5,
    colors: COLORS,
    spread: '십자 1칸',
    submitCap: null, // 제출 횟수 상한 없음
    clueCells: { 20: 5, 30: 8, 40: 10 }, // 25칸 기준 단서 칸 수
    inference: ['덮기', '없음', '점유']
  };

  // ---------- 확산·혼합 ----------
  function mix(parts) {
    var m = 0;
    for (var i = 0; i < parts.length; i++) m |= BIT[parts[i]];
    return MIX_BY_MASK[m];
  }

  function cross(n, i) {
    var r = Math.floor(i / n), c = i % n, out = [i];
    if (r > 0) out.push(i - n);
    if (r < n - 1) out.push(i + n);
    if (c > 0) out.push(i - 1);
    if (c < n - 1) out.push(i + 1);
    return out;
  }

  function inBoard(n, i) { return typeof i === 'number' && i >= 0 && i < n * n && Math.floor(i) === i; }

  // 놓인 방울만 칠함 (덜 놓인 배치도 허용). 결과: 길이 n*n 색 글자 배열
  function paint(n, placement) {
    var mask = new Array(n * n).fill(0);
    for (var k = 0; k < COLORS.length; k++) {
      var col = COLORS[k], pos = placement[col];
      if (!inBoard(n, pos)) continue;
      var cs = cross(n, pos);
      for (var j = 0; j < cs.length; j++) mask[cs[j]] |= BIT[col];
    }
    return mask.map(function (m) { return MIX_BY_MASK[m]; });
  }

  function placementCount(n) { var t = n * n; return t * (t - 1) * (t - 2); }

  // ---------- 판 글자 표기 ----------
  function parseBoard(rows, answer) {
    var n = rows.length, clues = [];
    for (var r = 0; r < n; r++) {
      var cells = rows[r].trim().split(/\s+/);
      if (cells.length !== n) throw new Error('행 길이 오류: ' + rows[r]);
      for (var c = 0; c < n; c++) {
        if (cells[c] === '?') clues.push(null);
        else if (MASK_OF[cells[c]] !== undefined) clues.push(cells[c]);
        else throw new Error('알 수 없는 글자: ' + cells[c]);
      }
    }
    var p = { n: n, clues: clues };
    if (answer) p.answer = { R: answer.R, B: answer.B, Y: answer.Y };
    return p;
  }

  function formatGrid(n, grid) {
    var out = [];
    for (var r = 0; r < n; r++) out.push(grid.slice(r * n, r * n + n).join(' '));
    return out;
  }

  function formatPuzzle(p) {
    return formatGrid(p.n, p.clues.map(function (v) { return v === null ? '?' : v; }));
  }

  function rc(n, i) { return '(' + (Math.floor(i / n) + 1) + ',' + (i % n + 1) + ')'; }

  // ---------- 단서 유일성 검증기 ----------
  // 색 하나의 방울 후보 칸. cover: 그 색 성분이 있는 공개 칸을 전부 덮어야 함(덮기)
  //                        absent: 그 색 성분이 없는 공개 칸에 닿으면 안 됨(없음)
  function candidates(p, color, opts) {
    var useCover = !opts || opts.cover !== false;
    var useAbsent = !opts || opts.absent !== false;
    var bit = BIT[color], out = [], total = p.n * p.n;
    for (var x = 0; x < total; x++) {
      var cs = cross(p.n, x), ok = true;
      for (var i = 0; i < total && ok; i++) {
        var v = p.clues[i];
        if (v === null) continue;
        var has = (MASK_OF[v] & bit) !== 0;
        var covered = cs.indexOf(i) >= 0;
        if (has && !covered && useCover) ok = false;
        if (!has && covered && useAbsent) ok = false;
      }
      if (ok) out.push(x);
    }
    return out;
  }

  function combine(cr, cb, cy, limit) {
    var out = [];
    for (var a = 0; a < cr.length; a++) {
      for (var b = 0; b < cb.length; b++) {
        if (cb[b] === cr[a]) continue;
        for (var c = 0; c < cy.length; c++) {
          if (cy[c] === cr[a] || cy[c] === cb[b]) continue;
          out.push({ R: cr[a], B: cb[b], Y: cy[c] });
          if (limit && out.length >= limit) return out;
        }
      }
    }
    return out;
  }

  // 단서 칸과 모순 없는 배치 전부 (limit 을 주면 그 수에서 멈춤)
  function solutions(p, limit) {
    return combine(candidates(p, 'R'), candidates(p, 'B'), candidates(p, 'Y'), limit);
  }

  function countSolutions(p) {
    var cr = candidates(p, 'R'), cb = candidates(p, 'B'), cy = candidates(p, 'Y'), k = 0;
    for (var a = 0; a < cr.length; a++) {
      for (var b = 0; b < cb.length; b++) {
        if (cb[b] === cr[a]) continue;
        for (var c = 0; c < cy.length; c++) if (cy[c] !== cr[a] && cy[c] !== cb[b]) k++;
      }
    }
    return k;
  }

  function isUnique(p) { return solutions(p, 2).length === 1; }

  // 허용 추론(덮기 → 없음 → 점유)만으로 푸는 과정. levels: 색별로 마지막에 필요했던 추론(1 덮기, 2 없음, 3 점유, 0 못 정함)
  function solveTrace(p) {
    var cand = {}, levels = {}, steps = [], k, col;
    for (k = 0; k < COLORS.length; k++) {
      col = COLORS[k];
      var c1 = candidates(p, col, { cover: true, absent: false });
      var c2 = candidates(p, col, { cover: true, absent: true });
      steps.push({ rule: '덮기', color: col, left: c1.length });
      if (c2.length !== c1.length) steps.push({ rule: '없음', color: col, left: c2.length });
      cand[col] = c2;
      levels[col] = c1.length === 1 ? 1 : (c2.length === 1 ? 2 : 0);
    }
    var changed = true;
    while (changed) {
      changed = false;
      for (k = 0; k < COLORS.length; k++) {
        col = COLORS[k];
        if (cand[col].length !== 1) continue;
        for (var j = 0; j < COLORS.length; j++) {
          var other = COLORS[j];
          if (other === col) continue;
          var at = cand[other].indexOf(cand[col][0]);
          if (at < 0) continue;
          cand[other] = cand[other].filter(function (x) { return x !== cand[col][0]; });
          steps.push({ rule: '점유', color: other, left: cand[other].length });
          if (cand[other].length === 1 && levels[other] === 0) levels[other] = 3;
          changed = true;
        }
      }
    }
    var solved = COLORS.every(function (c) { return cand[c].length === 1; });
    return {
      solved: solved,
      levels: levels,
      level: solved ? Math.max(levels.R, levels.B, levels.Y) : 0,
      steps: steps,
      cands: cand,
      placement: solved ? { R: cand.R[0], B: cand.B[0], Y: cand.Y[0] } : null
    };
  }

  // 내 배치의 결과와 다른 공개 칸 (가린 칸은 보지 않음)
  function wrongCells(p, placement) {
    var g = paint(p.n, placement), out = [];
    for (var i = 0; i < p.clues.length; i++) if (p.clues[i] !== null && p.clues[i] !== g[i]) out.push(i);
    return out;
  }

  // ---------- 한 판의 상태와 행동 ----------
  function newGame() { return { chips: { R: null, B: null, Y: null }, submits: 0, solved: false, last: null }; }

  function copy(s) {
    return {
      chips: { R: s.chips.R, B: s.chips.B, Y: s.chips.Y },
      submits: s.submits,
      solved: s.solved,
      last: s.last ? { correct: s.last.correct, wrong: s.last.wrong.slice() } : null
    };
  }

  // 칩 놓기·옮기기 (같은 색을 다시 놓으면 옮기기)
  function place(p, s, color, i) {
    if (s.solved) return { ok: false, reason: '종료', state: s };
    if (COLORS.indexOf(color) < 0) return { ok: false, reason: '없는 색', state: s };
    if (!inBoard(p.n, i)) return { ok: false, reason: '판 밖', state: s };
    for (var k = 0; k < COLORS.length; k++) {
      if (COLORS[k] !== color && s.chips[COLORS[k]] === i) return { ok: false, reason: '점유', state: s };
    }
    var t = copy(s);
    t.chips[color] = i;
    t.last = null;
    return { ok: true, reason: null, state: t };
  }

  function remove(p, s, color) {
    if (s.solved) return { ok: false, reason: '종료', state: s };
    if (COLORS.indexOf(color) < 0 || s.chips[color] === null) return { ok: false, reason: '없는 칩', state: s };
    var t = copy(s);
    t.chips[color] = null;
    t.last = null;
    return { ok: true, reason: null, state: t };
  }

  function canSubmit(s) {
    return !s.solved && COLORS.every(function (c) { return s.chips[c] !== null; });
  }

  // 제출: 횟수 +1, 배치가 출제 배치와 같으면 성공. 오답이면 내 결과와 다른 공개 칸만 돌려줌
  function submit(p, s) {
    if (s.solved) return { ok: false, reason: '종료', state: s };
    if (!canSubmit(s)) return { ok: false, reason: '칩 부족', state: s };
    var t = copy(s);
    t.submits += 1;
    var correct = COLORS.every(function (c) { return t.chips[c] === p.answer[c]; });
    t.solved = correct;
    t.last = { correct: correct, wrong: wrongCells(p, t.chips) };
    return { ok: true, reason: null, state: t };
  }

  function score(s) { return s.solved ? s.submits : null; }

  // 성공 뒤에만 전체 무늬를 돌려줌
  function reveal(p, s) { return s.solved ? paint(p.n, p.answer) : null; }

  // ---------- 시드 고정 난수·생성기 ----------
  function rng(seed) {
    var a = seed >>> 0;
    return function () {
      a = (a + 0x6D2B79F5) >>> 0;
      var t = a;
      t = Math.imul(t ^ (t >>> 15), t | 1);
      t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
  }

  function pick(rnd, total, k) { // 0..total-1 에서 서로 다른 k개
    var arr = [], i;
    for (i = 0; i < total; i++) arr.push(i);
    for (i = 0; i < k; i++) {
      var j = i + Math.floor(rnd() * (total - i));
      var tmp = arr[i]; arr[i] = arr[j]; arr[j] = tmp;
    }
    return arr.slice(0, k);
  }

  function randomPlacement(rnd, n) {
    var c = pick(rnd, n * n, 3);
    return { R: c[0], B: c[1], Y: c[2] };
  }

  // 무작위 배치 1개 + 무작위 단서 k칸 (유일해 보장 없음)
  function randomPuzzle(rnd, n, k) {
    var answer = randomPlacement(rnd, n);
    var full = paint(n, answer);
    var open = pick(rnd, n * n, k);
    var clues = new Array(n * n).fill(null);
    for (var i = 0; i < open.length; i++) clues[open[i]] = full[open[i]];
    return { n: n, clues: clues, answer: answer };
  }

  // 유일해가 나올 때까지 (배치, 단서 칸)을 새로 뽑음
  function generate(opt) {
    var n = opt.n || 5, k = opt.k, max = opt.maxTries || 20000, rnd = rng(opt.seed);
    for (var t = 1; t <= max; t++) {
      var p = randomPuzzle(rnd, n, k);
      if (isUnique(p)) return { seed: opt.seed, n: n, k: k, tries: t, puzzle: p };
    }
    throw new Error('유일해 판을 찾지 못함: seed=' + opt.seed + ' k=' + k);
  }

  // 무작위 (배치, 단서 k칸) 표본에서 유일해 비율
  function yieldStats(seed, n, k, samples) {
    var rnd = rng(seed), unique = 0;
    for (var t = 0; t < samples; t++) if (isUnique(randomPuzzle(rnd, n, k))) unique++;
    return { seed: seed, n: n, k: k, samples: samples, unique: unique };
  }

  // ---------- 고정 판 묶음 (프로토타입과 E7a 가 같이 씀) ----------
  var PRACTICE_SPECS = [
    { id: '연습 1', ratio: 40, seed: 4101 },
    { id: '연습 2', ratio: 30, seed: 3101 },
    { id: '연습 3', ratio: 20, rows: ['? R ? ? ?', '? ? ? ? ?', '? R G ? ?', '? ? ? Y ?', '? ? Y ? ?'], answer: { R: 6, B: 7, Y: 17 } }
  ];
  // 진행 순서: 3판 묶음마다 세 비율이 한 번씩
  var E7A_SPECS = [
    { id: 'E7a 판 1', ratio: 40, seed: 7401 }, { id: 'E7a 판 2', ratio: 30, seed: 7301 }, { id: 'E7a 판 3', ratio: 20, seed: 7201 },
    { id: 'E7a 판 4', ratio: 30, seed: 7302 }, { id: 'E7a 판 5', ratio: 20, seed: 7202 }, { id: 'E7a 판 6', ratio: 40, seed: 7402 },
    { id: 'E7a 판 7', ratio: 20, seed: 7203 }, { id: 'E7a 판 8', ratio: 40, seed: 7403 }, { id: 'E7a 판 9', ratio: 30, seed: 7303 }
  ];

  function buildOne(spec) {
    var b = { id: spec.id, ratio: spec.ratio, seed: spec.seed === undefined ? null : spec.seed, tries: null };
    if (spec.rows) b.puzzle = parseBoard(spec.rows, spec.answer);
    else {
      var g = generate({ seed: spec.seed, n: RULES.n, k: RULES.clueCells[spec.ratio] });
      b.puzzle = g.puzzle;
      b.tries = g.tries;
    }
    return b;
  }

  function buildBoards() {
    return { practice: PRACTICE_SPECS.map(buildOne), e7a: E7A_SPECS.map(buildOne) };
  }

  // ---------- 봇 (사람 값이 아님) ----------
  function coverOnly(p) {
    var o = { cover: true, absent: false };
    return combine(candidates(p, 'R', o), candidates(p, 'B', o), candidates(p, 'Y', o));
  }

  function coverOnlyCount(p) { return coverOnly(p).length; }

  // 후보 M개를 겹치지 않게 무작위로 내면 평균 제출 횟수 = (M + 1) / 2
  function botExpected(p, kind) {
    var m = kind === 'random' ? placementCount(p.n) : (kind === 'cover' ? coverOnlyCount(p) : countSolutions(p));
    return (m + 1) / 2;
  }

  // random: 단서를 안 읽음 / cover: 덮기 추론만 씀 / consistent: 단서와 모순 없는 후보만 냄
  function simulateBot(p, kind, seed) {
    var rnd = rng(seed), pool;
    if (kind === 'random') {
      var e = { n: p.n, clues: new Array(p.n * p.n).fill(null) };
      pool = solutions(e);
    } else if (kind === 'cover') pool = coverOnly(p);
    else pool = solutions(p);
    var order = pick(rnd, pool.length, pool.length), s = newGame(p);
    for (var i = 0; i < order.length; i++) {
      var pl = pool[order[i]];
      s = newGame(p);
      s.submits = i;
      s = place(p, s, 'R', pl.R).state;
      s = place(p, s, 'B', pl.B).state;
      s = place(p, s, 'Y', pl.Y).state;
      s = submit(p, s).state;
      if (s.solved) return s.submits;
    }
    return null;
  }

  return {
    COLORS: COLORS, BIT: BIT, MIX_TABLE: MIX_TABLE, MASK_OF: MASK_OF, LABEL: LABEL, NAME: NAME, RULES: RULES,
    mix: mix, cross: cross, paint: paint, placementCount: placementCount,
    parseBoard: parseBoard, formatGrid: formatGrid, formatPuzzle: formatPuzzle, rc: rc,
    candidates: candidates, solutions: solutions, countSolutions: countSolutions, isUnique: isUnique,
    solveTrace: solveTrace, wrongCells: wrongCells,
    newGame: newGame, place: place, remove: remove, canSubmit: canSubmit, submit: submit, score: score, reveal: reveal,
    rng: rng, randomPlacement: randomPlacement, randomPuzzle: randomPuzzle, generate: generate, yieldStats: yieldStats,
    PRACTICE_SPECS: PRACTICE_SPECS, E7A_SPECS: E7A_SPECS, buildBoards: buildBoards,
    coverOnlyCount: coverOnlyCount, botExpected: botExpected, simulateBot: simulateBot
  };
});
