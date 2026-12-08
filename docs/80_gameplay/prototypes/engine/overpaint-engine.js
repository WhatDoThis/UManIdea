/* 덧칠 순서 규칙 엔진 + 무추측 풀이기 (8팀 팀원 1, 2026-12-05)
 * - 화면 요소를 쓰지 않는 순수 함수 모듈. Node: require(), 브라우저: 전역 OverpaintEngine
 * - 좌표는 0부터 (r = 행, c = 열). 문서 표기 (3,1) = { r: 2, c: 0 }
 * - 판 = { n, K, colors, target }  target: 길이 n*n 배열, 값은 색 글자 또는 null
 * - 상태 = { S, s, u, drops, attempt, gaveUp, hintsLeft, hintUsed, answerViewed, last } (JSON 직렬화 가능)
 *   S·s 가 null 이면 여분 무제한(연습 판)
 * - 풀이기는 1팀 참조 구현(docs/10_idea/tools/board_check.py 의 solve_all·level_a·level_b)을 옮긴 것
 */
(function (root, factory) {
  var api = factory();
  if (typeof module === 'object' && module && module.exports) module.exports = api;
  else root.OverpaintEngine = api;
})(typeof globalThis !== 'undefined' ? globalThis : this, function () {
  'use strict';

  var RULES = { shape: '모양', blank: '빈칸', occupy: '점유', order: '순서' };
  var RULE_TEXT = {
    '모양': '방울의 십자는 그 색의 보이는 칸을 전부 덮어야 함',
    '빈칸': '십자가 빈칸에 닿는 자리는 불가',
    '점유': '다른 방울이 확정된 칸은 불가',
    '순서': '내 십자 안에 다른 색이 보이면 그 색이 나보다 나중'
  };
  var PHASE = {
    PROGRESS: '진행',
    NOSPARE: '진행(여분 없음)',
    MISMATCH: '불일치 표시',
    SUCCESS: '성공',
    FAIL: '실패'
  };
  var MARKS = { x: '×', o: '○', d: '△' };
  var DIRS = [[0, 0], [-1, 0], [1, 0], [0, -1], [0, 1]];

  // ---------- 판과 칠하기 ----------
  function cross(n, r, c) {
    var out = [];
    for (var i = 0; i < DIRS.length; i++) {
      var rr = r + DIRS[i][0], cc = c + DIRS[i][1];
      if (rr >= 0 && rr < n && cc >= 0 && cc < n) out.push([rr, cc]);
    }
    return out;
  }

  function crossIdx(n, r, c) {
    return cross(n, r, c).map(function (p) { return p[0] * n + p[1]; });
  }

  function paint(n, drops) {
    var g = new Array(n * n).fill(null);
    for (var i = 0; i < drops.length; i++) {
      var ids = crossIdx(n, drops[i].r, drops[i].c);
      for (var j = 0; j < ids.length; j++) g[ids[j]] = drops[i].color;
    }
    return g;
  }

  function layerGrid(n, drops) {
    var g = new Array(n * n).fill(0);
    for (var i = 0; i < drops.length; i++) {
      var ids = crossIdx(n, drops[i].r, drops[i].c);
      for (var j = 0; j < ids.length; j++) g[ids[j]]++;
    }
    return g;
  }

  function maxLayers(n, drops) {
    return Math.max.apply(null, layerGrid(n, drops).concat([0]));
  }

  function sameGrid(a, b) {
    if (a.length !== b.length) return false;
    for (var i = 0; i < a.length; i++) if (a[i] !== b[i]) return false;
    return true;
  }

  function colorsOf(target) {
    var seen = {};
    for (var i = 0; i < target.length; i++) if (target[i]) seen[target[i]] = true;
    return Object.keys(seen).sort();
  }

  function parseBoard(rows) {
    var n = rows.length;
    var target = [];
    for (var r = 0; r < n; r++) {
      var cells = rows[r].trim().split(/\s+/);
      if (cells.length !== n) throw new Error('행 길이가 격자와 다름: ' + rows[r]);
      for (var c = 0; c < n; c++) target.push(cells[c] === '.' ? null : cells[c]);
    }
    var colors = colorsOf(target);
    return { n: n, K: colors.length, colors: colors, target: target };
  }

  // ---------- 불일치 기호와 갈린 지점 ----------
  function mismatchMarks(n, target, mine) {
    var out = [];
    for (var i = 0; i < n * n; i++) {
      var a = mine[i], b = target[i];
      if (a === b) continue;
      var mark = b === null ? 'x' : (a === null ? 'o' : 'd');
      out.push({ r: Math.floor(i / n), c: i % n, mark: mark });
    }
    return out;
  }

  // 채택안: 다른 칸마다 책임 방울 = 내 판 그 칸에 보이는 색의 방울(내 판이 빈칸이면 목표판 그 칸 색의 방울).
  // 갈린 지점 = 책임 방울 가운데 내가 가장 먼저 떨어뜨린 것의 순번(1부터)
  function divergeBy(n, target, drops, pick) {
    var mine = paint(n, drops);
    var order = {};
    for (var i = 0; i < drops.length; i++) order[drops[i].color] = i + 1;
    var marks = mismatchMarks(n, target, mine);
    var best = null, bestColor = null;
    for (var k = 0; k < marks.length; k++) {
      var idx = marks[k].r * n + marks[k].c;
      var color = pick(mine[idx], target[idx], order);
      if (color === null || order[color] === undefined) continue;
      if (best === null || order[color] < best) { best = order[color]; bestColor = color; }
    }
    return { index: best, color: bestColor, marks: marks };
  }

  function diverge(n, target, drops) {
    return divergeBy(n, target, drops, function (a, b) { return a !== null ? a : b; });
  }

  // 기각한 대안: 책임 방울 = 그 칸의 내 판 색·목표판 색 두 방울 중 먼저 떨어뜨린 것
  function divergeAlt(n, target, drops) {
    return divergeBy(n, target, drops, function (a, b, order) {
      if (a === null) return b;
      if (b === null) return a;
      if (order[b] === undefined) return a;
      return order[a] <= order[b] ? a : b;
    });
  }

  // ---------- 한 판의 상태와 행동 ----------
  function newGame(board, S) {
    var cap = (S === null || S === undefined) ? null : S;
    return { S: cap, s: cap, u: 0, drops: [], attempt: 1, gaveUp: false,
      hintsLeft: 1, hintUsed: false, answerViewed: false, last: null };
  }

  function copyState(st) {
    return { S: st.S, s: st.s, u: st.u,
      drops: st.drops.map(function (d) { return { color: d.color, r: d.r, c: d.c }; }),
      attempt: st.attempt, gaveUp: st.gaveUp, hintsLeft: st.hintsLeft, hintUsed: st.hintUsed,
      answerViewed: st.answerViewed, last: st.last };
  }

  function hasSpare(st) { return st.s === null || st.s >= 1; }

  // 실패 ⇔ (n = K 이고 내 판 ≠ 목표판 이고 s = 0) 또는 포기
  function phase(board, st) {
    if (st.gaveUp) return PHASE.FAIL;
    var n = st.drops.length;
    if (n < board.K) return hasSpare(st) ? PHASE.PROGRESS : PHASE.NOSPARE;
    if (sameGrid(paint(board.n, st.drops), board.target)) return PHASE.SUCCESS;
    return hasSpare(st) ? PHASE.MISMATCH : PHASE.FAIL;
  }

  function isTerminal(board, st) {
    var ph = phase(board, st);
    return ph === PHASE.SUCCESS || ph === PHASE.FAIL;
  }

  function allowedActions(board, st) {
    var ph = phase(board, st);
    if (ph === PHASE.SUCCESS) return ['next'];
    if (ph === PHASE.FAIL) return ['retry', 'answer'];
    if (ph === PHASE.MISMATCH) return ['rewind', 'giveup'];
    var out = ['drop'];
    if (ph === PHASE.PROGRESS && st.drops.length >= 1) out.push('rewind');
    out.push('giveup');
    if (st.hintsLeft >= 1) out.push('hint');
    return out;
  }

  function chipsLeft(board, st) {
    var used = {};
    st.drops.forEach(function (d) { used[d.color] = true; });
    return board.colors.filter(function (c) { return !used[c]; });
  }

  function fail(error) { return { ok: false, error: error }; }

  function drop(board, st, color, r, c) {
    var ph = phase(board, st);
    if (ph !== PHASE.PROGRESS && ph !== PHASE.NOSPARE) return fail('지금은 방울을 놓을 수 없음 (' + ph + ')');
    if (board.colors.indexOf(color) < 0) return fail('이 판에 없는 색');
    if (!(r >= 0 && r < board.n && c >= 0 && c < board.n)) return fail('판 밖');
    for (var i = 0; i < st.drops.length; i++) {
      if (st.drops[i].color === color) return fail('색당 방울 1개');
      if (st.drops[i].r === r && st.drops[i].c === c) return fail('방울이 있는 칸');
    }
    var next = copyState(st);
    next.drops.push({ color: color, r: r, c: c });
    return { ok: true, state: next };
  }

  // 되감기로 칩에 돌아올 색 목록(고른 방울과 그 뒤 방울 전부). 놓지 않은 색이면 빈 목록
  function rewindPreview(st, color) {
    for (var i = 0; i < st.drops.length; i++) {
      if (st.drops[i].color === color) return st.drops.slice(i).map(function (d) { return d.color; });
    }
    return [];
  }

  function rewind(board, st, color) {
    var ph = phase(board, st);
    if (ph !== PHASE.PROGRESS && ph !== PHASE.MISMATCH) return fail('지금은 되감을 수 없음 (' + ph + ')');
    var back = rewindPreview(st, color);
    if (back.length === 0) return fail('놓지 않은 방울');
    var next = copyState(st);
    next.drops = next.drops.slice(0, next.drops.length - back.length);
    if (next.s !== null) next.s -= 1;
    next.u += 1;
    return { ok: true, state: next, returned: back };
  }

  function giveUp(board, st) {
    if (isTerminal(board, st)) return fail('이미 끝난 판');
    var next = copyState(st);
    next.gaveUp = true;
    return { ok: true, state: next };
  }

  function retry(board, st) {
    if (phase(board, st) !== PHASE.FAIL) return fail('실패한 판만 재도전');
    var next = newGame(board, st.S);
    next.attempt = st.attempt + 1;
    next.hintUsed = st.hintUsed;
    next.answerViewed = st.answerViewed;
    next.last = { drops: copyState(st).drops, gaveUp: st.gaveUp };
    return { ok: true, state: next };
  }

  function viewAnswer(board, st) {
    if (phase(board, st) !== PHASE.FAIL) return fail('정답 보기는 실패 뒤에만');
    var next = copyState(st);
    next.answerViewed = true;
    return { ok: true, state: next };
  }

  function usedSpare(st) { return st.u; }

  function gradeOf(u) { return u <= 0 ? 1 : (u === 1 ? 2 : 3); }

  function grade(board, st) {
    if (phase(board, st) !== PHASE.SUCCESS) return null;
    if (st.S === null) return { grade: null, label: '연습' };
    if (st.answerViewed) return { grade: null, label: '정답 열람' };
    if (st.attempt > 1) return { grade: null, label: '재도전 완료' };
    var g = gradeOf(st.u);
    return { grade: g, label: g + '등급', hint: st.hintUsed };
  }

  // 불일치 기호·갈린 지점은 n = K 판정 뒤에만
  function feedback(board, st) {
    if (st.drops.length !== board.K) return null;
    var d = diverge(board.n, board.target, st.drops);
    if (d.marks.length === 0) return null;
    return { marks: d.marks, index: d.index, color: d.color, text: d.index + '번째 방울부터 달라짐' };
  }

  // ---------- 풀이기 ----------
  function visibleCells(n, target, color) {
    var out = [];
    for (var i = 0; i < target.length; i++) if (target[i] === color) out.push(i);
    return out;
  }

  function shapeCands(n, target, color) {
    var vis = visibleCells(n, target, color);
    var out = [];
    for (var r = 0; r < n; r++) for (var c = 0; c < n; c++) {
      var ids = crossIdx(n, r, c);
      if (vis.every(function (v) { return ids.indexOf(v) >= 0; })) out.push([r, c]);
    }
    return out;
  }

  function blankOk(n, target, r, c) {
    return crossIdx(n, r, c).every(function (i) { return target[i] !== null; });
  }

  function firstBlank(n, target, r, c) {
    var cs = cross(n, r, c);
    for (var i = 0; i < cs.length; i++) if (target[cs[i][0] * n + cs[i][1]] === null) return cs[i];
    return null;
  }

  function permutations(k) {
    var out = [];
    (function rec(cur, used) {
      if (cur.length === k) { out.push(cur.slice()); return; }
      for (var i = 0; i < k; i++) if (!used[i]) {
        used[i] = true; cur.push(i); rec(cur, used); cur.pop(); used[i] = false;
      }
    })([], []);
    return out;
  }

  // 전수 탐색. positions = 목표판을 만드는 위치 조합 수(limit 에서 멈춤), orders = 그 조합들의 순서 포함 해 수
  function solveAll(n, target, limit) {
    limit = limit || 3;
    var cols = colorsOf(target);
    var cand = cols.map(function (c) {
      return shapeCands(n, target, c).filter(function (p) { return blankOk(n, target, p[0], p[1]); });
    });
    var perms = permutations(cols.length);
    var combos = [], orders = 0, firstOrder = null;
    var pick = new Array(cols.length);
    var stop = false;
    (function rec(i) {
      if (stop) return;
      if (i === cols.length) {
        var hit = 0;
        for (var p = 0; p < perms.length; p++) {
          var seq = perms[p].map(function (j) { return { color: cols[j], r: pick[j][0], c: pick[j][1] }; });
          if (sameGrid(paint(n, seq), target)) { hit++; if (!firstOrder) firstOrder = seq; }
        }
        if (hit) {
          var combo = {};
          cols.forEach(function (c, j) { combo[c] = [pick[j][0], pick[j][1]]; });
          combos.push(combo);
          orders += hit;
          if (combos.length >= limit) stop = true;
        }
        return;
      }
      for (var a = 0; a < cand[i].length && !stop; a++) {
        var q = cand[i][a], clash = false;
        for (var b = 0; b < i; b++) if (pick[b][0] === q[0] && pick[b][1] === q[1]) { clash = true; break; }
        if (clash) continue;
        pick[i] = q;
        rec(i + 1);
      }
    })(0);
    return { positions: combos.length, orders: orders, combos: combos, firstOrder: firstOrder };
  }

  function samePos(p, q) { return p[0] === q[0] && p[1] === q[1]; }

  // 모양 + 빈칸 + 점유만 반복 적용 (level_a)
  function levelA(n, target) {
    var cols = colorsOf(target);
    var cand = {};
    cols.forEach(function (c) {
      cand[c] = shapeCands(n, target, c).filter(function (p) { return blankOk(n, target, p[0], p[1]); });
    });
    var changed = true;
    while (changed) {
      changed = false;
      var fixed = [];
      cols.forEach(function (c) { if (cand[c].length === 1) fixed.push(cand[c][0]); });
      cols.forEach(function (c) {
        if (cand[c].length > 1) {
          var keep = cand[c].filter(function (p) { return !fixed.some(function (f) { return samePos(f, p); }); });
          if (keep.length !== cand[c].length) { cand[c] = keep; changed = true; }
        }
      });
    }
    return cand;
  }

  function closure(rel) {
    var set = {};
    rel.forEach(function (k) { set[k] = true; });
    var grown = true;
    while (grown) {
      grown = false;
      var keys = Object.keys(set);
      for (var i = 0; i < keys.length; i++) for (var j = 0; j < keys.length; j++) {
        var a = keys[i].split('>'), b = keys[j].split('>');
        if (a[1] === b[0]) {
          var k = a[0] + '>' + b[1];
          if (!set[k]) { set[k] = true; grown = true; }
        }
      }
    }
    return set;
  }

  // 확정된 방울만으로 얻는 순서 관계 ("a>b" = a 가 먼저, b 가 나중)와 그 추이 폐쇄
  function fixedRelations(n, target, fixed) {
    var rel = [];
    var names = Object.keys(fixed);
    names.forEach(function (x) {
      var cx = crossIdx(n, fixed[x][0], fixed[x][1]);
      cx.forEach(function (q) { if (target[q] !== x) rel.push(x + '>' + target[q]); });
      names.forEach(function (z) {
        if (z === x) return;
        var cz = crossIdx(n, fixed[z][0], fixed[z][1]);
        cx.forEach(function (q) { if (cz.indexOf(q) >= 0 && target[q] === x) rel.push(z + '>' + x); });
      });
    });
    return closure(rel);
  }

  // 깊이 1 귀류: 후보 p 하나를 가정 → 규칙을 1번 적용 → 확정 사실(fixed, rel)과 바로 모순이면 그 칸을 반환
  function contradiction(n, target, x, p, fixed, rel) {
    var cp = cross(n, p[0], p[1]);
    var need = [];
    for (var i = 0; i < cp.length; i++) {
      var q = cp[i][0] * n + cp[i][1];
      var v = target[q];
      if (v !== x) {
        if (fixed[v] && crossIdx(n, fixed[v][0], fixed[v][1]).indexOf(q) < 0) return cp[i];
        need.push({ a: x, b: v, cell: cp[i] });
      }
    }
    Object.keys(fixed).forEach(function (z) {
      var cz = crossIdx(n, fixed[z][0], fixed[z][1]);
      for (var i = 0; i < cp.length; i++) {
        var q = cp[i][0] * n + cp[i][1];
        if (cz.indexOf(q) >= 0 && target[q] === x) need.push({ a: z, b: x, cell: cp[i] });
      }
    });
    for (var k = 0; k < need.length; k++) if (rel[need[k].b + '>' + need[k].a]) return need[k].cell;
    return null;
  }

  // level_a + 순서 규칙(깊이 1 귀류) (level_b)
  function levelB(n, target) {
    var cols = colorsOf(target);
    var cand = levelA(n, target);
    for (;;) {
      var fixed = {};
      cols.forEach(function (c) { if (cand[c].length === 1) fixed[c] = cand[c][0]; });
      var rel = fixedRelations(n, target, fixed);
      var changed = false;
      cols.forEach(function (x) {
        if (cand[x].length === 1) return;
        var keep = cand[x].filter(function (p) {
          for (var f in fixed) if (samePos(fixed[f], p)) return false;
          return contradiction(n, target, x, p, fixed, rel) === null;
        });
        if (keep.length !== cand[x].length) { cand[x] = keep; changed = true; }
      });
      if (!changed) return cand;
    }
  }

  function needOrderCount(n, target) {
    var a = levelA(n, target), cnt = 0;
    for (var c in a) if (a[c].length > 1) cnt++;
    return cnt;
  }

  function candidateStages(n, target) {
    var a = levelA(n, target), b = levelB(n, target), out = {};
    colorsOf(target).forEach(function (c) {
      var shape = shapeCands(n, target, c);
      out[c] = { shape: shape.length,
        blank: shape.filter(function (p) { return blankOk(n, target, p[0], p[1]); }).length,
        occupy: a[c].length, order: b[c].length };
    });
    return out;
  }

  // 한 번에 후보 1개씩 지우며 근거를 남기는 풀이 기록. 힌트의 원천
  // steps: { color, rule, cell(근거 칸), removed(지운 후보 또는 null), left(남은 후보 수) }
  function solveTrace(n, target) {
    var cols = colorsOf(target);
    var cand = {}, steps = [], fixOrder = [];
    var byFirstCell = cols.slice().sort(function (a, b) {
      return visibleCells(n, target, a)[0] - visibleCells(n, target, b)[0];
    });
    function noteFixed(c) { if (cand[c].length === 1 && fixOrder.indexOf(c) < 0) fixOrder.push(c); }
    function remove(c, p, rule, cell) {
      cand[c] = cand[c].filter(function (q) { return !samePos(q, p); });
      steps.push({ color: c, rule: rule, cell: cell, removed: [p[0], p[1]], left: cand[c].length });
      noteFixed(c);
    }
    byFirstCell.forEach(function (c) {
      cand[c] = shapeCands(n, target, c);
      var v = visibleCells(n, target, c)[0];
      steps.push({ color: c, rule: RULES.shape, cell: [Math.floor(v / n), v % n], removed: null, left: cand[c].length });
      noteFixed(c);
    });
    byFirstCell.forEach(function (c) {
      cand[c].slice().forEach(function (p) {
        var b = firstBlank(n, target, p[0], p[1]);
        if (b) remove(c, p, RULES.blank, b);
      });
    });
    var changed = true;
    while (changed) {
      changed = false;
      // 점유: 확정된 다른 방울의 칸
      byFirstCell.forEach(function (c) {
        if (cand[c].length <= 1) return;
        cand[c].slice().forEach(function (p) {
          var taken = cols.some(function (z) { return z !== c && cand[z].length === 1 && samePos(cand[z][0], p); });
          if (taken && cand[c].length > 1) {
            var v = visibleCells(n, target, c)[0];
            remove(c, p, RULES.occupy, [Math.floor(v / n), v % n]);
            changed = true;
          }
        });
      });
      if (changed) continue;
      // 순서: 깊이 1 귀류. 이번 바퀴에 쓰는 확정 사실은 바퀴 시작 때의 것으로 고정
      var fixed = {};
      cols.forEach(function (c) { if (cand[c].length === 1) fixed[c] = cand[c][0]; });
      var rel = fixedRelations(n, target, fixed);
      byFirstCell.forEach(function (x) {
        if (fixed[x] || cand[x].length <= 1) return;
        cand[x].slice().forEach(function (p) {
          var cell = contradiction(n, target, x, p, fixed, rel);
          if (cell) { remove(x, p, RULES.order, cell); changed = true; }
        });
      });
    }
    var solved = cols.every(function (c) { return cand[c].length === 1; });
    return { cands: cand, steps: steps, fixOrder: fixOrder, solved: solved, maxDepth: 1 };
  }

  function revealedPairs(n, drops) {
    var g = paint(n, drops), shown = [], hidden = [];
    for (var i = 0; i < drops.length; i++) for (var j = i + 1; j < drops.length; j++) {
      var a = crossIdx(n, drops[i].r, drops[i].c), b = crossIdx(n, drops[j].r, drops[j].c);
      var common = a.filter(function (q) { return b.indexOf(q) >= 0; });
      if (common.length === 0) continue;
      var pair = [drops[i].color, drops[j].color];
      if (common.some(function (q) { return g[q] === pair[0] || g[q] === pair[1]; })) shown.push(pair);
      else hidden.push(pair);
    }
    return { shown: shown, hidden: hidden };
  }

  // 출제 판정: 유일해(위치 조합 1개) + 무추측(깊이 1 귀류까지로 전 색 확정)
  function verifyBoard(board) {
    var all = solveAll(board.n, board.target, 2);
    var b = levelB(board.n, board.target);
    var noGuess = board.colors.every(function (c) { return b[c].length === 1; });
    var unique = all.positions === 1;
    return { positions: all.positions, orders: all.orders, unique: unique,
      need: needOrderCount(board.n, board.target), noGuess: noGuess, pass: unique && noGuess };
  }

  function answerOf(board) {
    var all = solveAll(board.n, board.target, 1);
    return all.firstOrder ? all.firstOrder : [];
  }

  // 근거 보기: 아직 놓지 않은 색 가운데 풀이 순서가 가장 앞인 색의 확정 단계 → 칸 1개 + 규칙 이름
  function hint(board, st) {
    var t = solveTrace(board.n, board.target);
    var left = chipsLeft(board, st);
    for (var i = 0; i < t.fixOrder.length; i++) {
      var color = t.fixOrder[i];
      if (left.indexOf(color) < 0) continue;
      var step = null;
      for (var k = 0; k < t.steps.length; k++) if (t.steps[k].color === color) step = t.steps[k];
      return { cell: [step.cell[0], step.cell[1]], rule: step.rule };
    }
    return null;
  }

  function useHint(board, st) {
    var ph = phase(board, st);
    if (ph !== PHASE.PROGRESS && ph !== PHASE.NOSPARE) return fail('힌트는 진행 중에만');
    if (st.hintsLeft < 1) return fail('이번 시도의 힌트를 이미 씀');
    var h = hint(board, st);
    if (!h) return fail('풀이기가 다음 단계를 내지 못함');
    var next = copyState(st);
    next.hintsLeft -= 1;
    next.hintUsed = true;
    return { ok: true, state: next, hint: h };
  }

  // ---------- 클리어 순간 (메인 결정 D5, 1팀 05_verdict 3장 #2·#3, 4.1 #4) ----------
  // 별 = 이번 시도의 되감기 횟수 기준 (시간 기준 금지). 0번 = 3, 1번 = 2, 2번 이상 = 1
  function starsOf(board, st) {
    if (phase(board, st) !== PHASE.SUCCESS) return null;
    return st.u <= 0 ? 3 : (st.u === 1 ? 2 : 1);
  }

  // 열쇠 방울(aha_color) = 풀이 기록에서 규칙 "순서"로 후보가 1개가 된 첫 색.
  // "순서" 단계가 없는 판(need 0)은 마지막으로 확정된 색 (rule = '마지막 확정'). cells = 목표판에 보이는 그 색 칸 (aha_cells)
  function ahaOf(board) {
    var t = solveTrace(board.n, board.target);
    var color = null, rule = RULES.order;
    for (var i = 0; i < t.steps.length && !color; i++) {
      if (t.steps[i].rule === RULES.order && t.steps[i].left === 1) color = t.steps[i].color;
    }
    if (!color) { color = t.fixOrder[t.fixOrder.length - 1]; rule = '마지막 확정'; }
    var cells = visibleCells(board.n, board.target, color).map(function (q) { return [Math.floor(q / board.n), q % board.n]; });
    return { color: color, cells: cells, rule: rule };
  }

  // 클리어 순간 연출 자료: 떨어진 순서대로 재번짐 + 열쇠 방울 번호(1부터) + 별 + 상승 음계(5음 음계, C5 부터)
  var CLEAR_STEP_MS = 220, CLEAR_TONE_MS = 180;
  var PENTA = [0, 2, 4, 7, 9];
  function clearMoment(board, st) {
    if (phase(board, st) !== PHASE.SUCCESS) return null;
    var aha = ahaOf(board), key = 0;
    st.drops.forEach(function (d, i) { if (d.color === aha.color) key = i + 1; });
    var tones = st.drops.map(function (d, i) {
      var semi = PENTA[i % 5] + 12 * Math.floor(i / 5);
      return Math.round(523.25 * Math.pow(2, semi / 12) * 100) / 100;
    });
    return { seq: st.drops.map(function (d) { return { color: d.color, r: d.r, c: d.c }; }),
      key: key, keyColor: aha.color, keyRule: aha.rule, keyCells: aha.cells,
      stars: starsOf(board, st), rewinds: st.u, tones: tones, stepMs: CLEAR_STEP_MS, toneMs: CLEAR_TONE_MS };
  }

  // ---------- 프로토타입 판 목록 ----------
  // answer 는 [색, 행, 열] (1부터). source: 1팀 = docs/10_idea/tools/experiment_boards_output.txt 의 고정 판
  var LEVELS = [
    { id: 'p1', name: '연습 1: 한 방울', spec: '연습', n: 3, k: 1, need: 0, layers: 1, S: null,
      rows: ['. R .', 'R R R', '. R .'], answer: [['R', 2, 2]], source: '8팀 손 제작',
      tip: '잉크가 떨어진 자리를 눌러 보세요' },
    { id: 'p2', name: '연습 2: 겹친 두 방울', spec: '연습', n: 3, k: 2, need: 0, layers: 2, S: null,
      rows: ['. R B', 'R B B', '. R B'], answer: [['R', 2, 2], ['B', 2, 3]], source: '8팀 손 제작',
      tip: '두 색을 떨어뜨려 같은 무늬를 만들어 보세요' },
    { id: 'p3', name: '연습 3: 세 방울', spec: '연습', n: 4, k: 3, need: 0, layers: 2, S: null,
      rows: ['. R . .', 'R R B .', 'G B B B', 'G G B .'],
      answer: [['G', 4, 1], ['R', 2, 2], ['B', 3, 3]], source: '8팀 손 제작',
      tip: '틀리면 방울 표식을 눌러 되감을 수 있어요' },
    { id: 'a1', name: '5×5 방울 3', spec: '입문', n: 5, k: 3, need: 0, layers: 2, S: 3,
      rows: ['. . . . B', '. . . B B', 'Y . R . B', 'Y R R R .', 'Y . R . .'],
      answer: [['Y', 4, 1], ['R', 4, 3], ['B', 2, 5]], source: '1팀 E9 덧칠 쪽 판 #1',
      tip: '여기부터 여분 잉크가 3개. 되감기 1번에 1개' },
    { id: 'a2', name: '5×5 방울 4 (월·화)', spec: '월·화', n: 5, k: 4, need: 0, layers: 2, S: 3,
      rows: ['. B B G .', '. . G G G', '. . . G R', '. . . R Y', '. . . Y Y'],
      answer: [['R', 4, 5], ['B', 1, 3], ['G', 2, 4], ['Y', 5, 5]], source: '1팀 E1 가 묶음(월·화) 판 #1' },
    { id: 'a3', name: '5×5 방울 4 (월·화) 둘째', spec: '월·화', n: 5, k: 4, need: 0, layers: 1, S: 3,
      rows: ['Y Y Y . R', '. Y . R R', '. . B . R', 'G B B B .', 'G G B . .'],
      answer: [['B', 4, 3], ['Y', 1, 2], ['G', 5, 1], ['R', 2, 5]], source: '1팀 E10 색당 1개 쪽 판 #2' },
    { id: 'b1', name: '6×6 방울 6 (수·목)', spec: '수·목', n: 6, k: 6, need: 0, layers: 2, S: 3,
      rows: ['B . . R . .', 'B B R R R .', 'B . . R . .', '. . P P P .', '. . O P . Y', '. O G G Y Y'],
      answer: [['O', 6, 3], ['B', 2, 1], ['G', 6, 4], ['P', 4, 4], ['R', 2, 4], ['Y', 6, 6]],
      source: '1팀 E1 가 묶음(수·목) 판 #1' },
    { id: 'b2', name: '6×6 방울 6, 순서 추론 1', spec: '예시', n: 6, k: 6, need: 1, layers: 4, S: 3,
      rows: ['. . G . . .', 'O G G G . .', 'O R G B B .', 'O Y Y B . .', '. . P P P .', '. . . P . .'],
      answer: [['O', 3, 1], ['R', 3, 3], ['Y', 4, 3], ['P', 5, 4], ['B', 3, 4], ['G', 2, 3]],
      source: '1팀 03 4장 예시 판', tip: '한 칸만 보이는 색은 순서로 자리를 좁혀요' },
    { id: 'f1', name: '금 사양 1', spec: '금', n: 5, k: 6, need: 1, layers: 3, S: 2,
      rows: ['. R R B .', '. . B B B', '. G G B O', '. P G O O', 'P P Y Y O'],
      answer: [['P', 5, 2], ['G', 3, 3], ['Y', 5, 4], ['O', 4, 5], ['R', 1, 3], ['B', 2, 4]],
      source: '1팀 E1 나 묶음(금) 판 #25' },
    { id: 'f2', name: '금 사양 2', spec: '금', n: 5, k: 6, need: 1, layers: 3, S: 2,
      rows: ['R R . . O', 'R . . O O', 'G B . Y O', 'B B Y Y Y', 'G P P Y .'],
      answer: [['G', 4, 1], ['B', 4, 2], ['P', 5, 3], ['Y', 4, 4], ['R', 1, 1], ['O', 2, 5]],
      source: '1팀 E1 나 묶음(금) 판 #44' },
    { id: 'f3', name: '금 사양 3', spec: '금', n: 5, k: 6, need: 1, layers: 3, S: 2,
      rows: ['. . . Y Y', '. . . R G', '. . R P R', 'B . P P P', 'B B O P O'],
      answer: [['Y', 1, 5], ['B', 5, 1], ['G', 3, 5], ['O', 5, 4], ['R', 3, 4], ['P', 4, 4]],
      source: '1팀 E8(금) 판 #4' },
    { id: 's1', name: '토 사양', spec: '토', n: 5, k: 6, need: 1, layers: 4, S: 2,
      rows: ['G G Y . .', 'G Y Y Y .', 'P R Y . .', 'P O R B .', 'O O O . .'],
      answer: [['B', 4, 3], ['R', 4, 2], ['G', 1, 1], ['P', 4, 1], ['Y', 2, 3], ['O', 5, 2]],
      source: '1팀 E12 토 사양 판 #2325' },
    { id: 'u1', name: '일 사양', spec: '일', n: 5, k: 6, need: 2, layers: 3, S: 1,
      rows: ['. R G G .', 'R R R . .', '. R . B .', 'P Y O B B', 'Y Y Y B .'],
      answer: [['B', 4, 4], ['O', 4, 2], ['P', 5, 1], ['G', 1, 3], ['R', 2, 2], ['Y', 5, 2]],
      source: '1팀 E12 일 사양 판 #273', tip: '여분 잉크 1개. 두 번 틀리면 실패' }
  ];

  function boardOf(level) { return parseBoard(level.rows); }

  // 풀이기 판정의 통과·불통과 예시 (01 문서 4장·7장). 탐색 명령과 시드는 문서에 기재
  var FIXTURES = {
    // 3x3 방울 3, 시드 20261238 의 3번째 무작위 판: 위치 조합 2개 → 유일해 불통과
    notUnique: { rows: ['R B .', 'B B B', 'R B Y'] },
    // 유일해이면서 깊이 1 귀류로 안 풀리는 판: 무작위 63,000판(위치 유일 41,774판, 01 문서 4.5 탐색)에서 0건 → 예시 없음
    uniqueButNotNoGuess: null
  };

  return {
    RULES: RULES, RULE_TEXT: RULE_TEXT, PHASE: PHASE, MARKS: MARKS, LEVELS: LEVELS, FIXTURES: FIXTURES,
    cross: cross, paint: paint, layerGrid: layerGrid, maxLayers: maxLayers, sameGrid: sameGrid,
    parseBoard: parseBoard, boardOf: boardOf,
    mismatchMarks: mismatchMarks, diverge: diverge, divergeAlt: divergeAlt, feedback: feedback,
    newGame: newGame, phase: phase, isTerminal: isTerminal, allowedActions: allowedActions,
    chipsLeft: chipsLeft, drop: drop, rewind: rewind, rewindPreview: rewindPreview, giveUp: giveUp,
    retry: retry, viewAnswer: viewAnswer, usedSpare: usedSpare, gradeOf: gradeOf, grade: grade,
    shapeCands: shapeCands, blankOk: blankOk, solveAll: solveAll, levelA: levelA, levelB: levelB,
    needOrderCount: needOrderCount, candidateStages: candidateStages, solveTrace: solveTrace,
    revealedPairs: revealedPairs, verifyBoard: verifyBoard, answerOf: answerOf,
    fixedRelations: fixedRelations, contradiction: contradiction, hint: hint, useHint: useHint,
    starsOf: starsOf, ahaOf: ahaOf, clearMoment: clearMoment
  };
});
