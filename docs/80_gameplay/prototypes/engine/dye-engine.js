// C1 염색 주문소 엔진 (순수 모듈: 화면·시계·내장 난수 미사용). 시간은 tick() 인자, 난수는 시드 고정.
(function (root, factory) {
  var api = factory();
  if (typeof module === 'object' && module.exports) module.exports = api;
  else root.DyeEngine = api;
})(typeof globalThis !== 'undefined' ? globalThis : this, function () {
  'use strict';

  // 색 = 원색 비트 합. 빨강 1, 노랑 2, 파랑 4 -> 주황 3, 보라 5, 초록 6, 검정 7
  var COLORS = Object.freeze({ R: 1, Y: 2, B: 4, O: 3, P: 5, G: 6, K: 7 });
  var COLOR_NAMES = Object.freeze({ 1: '빨강', 2: '노랑', 4: '파랑', 3: '주황', 5: '보라', 6: '초록', 7: '검정' });
  var PRIMARIES = Object.freeze([1, 2, 4]);
  var SECONDARIES = Object.freeze([3, 5, 6]);

  var CONFIG = Object.freeze({
    SIZE: 5,
    TICKS_PER_SEC: 10,
    TOTAL_TICKS: 900,          // 90초
    START_ORDERS: 3,
    QUEUE_LIMIT: 5,            // 6장째가 오면 종료
    STROKE_MIN: 2,
    STROKE_MAX: 3,
    ORDER_INTERVAL_START: 45,  // 첫 정시 주문 간격 4.5초
    ORDER_INTERVAL_STEP: 1,    // 정시 주문 1장마다 0.1초 단축
    ORDER_INTERVAL_MIN: 14,    // 하한 1.4초
    BLACK_FROM_ORDER: 5,       // 주문 번호 5(6번째)부터 검정 등장
    BLACK_RATE_EARLY: 0.25,
    BLACK_RATE_LATE: 0.4,
    BLACK_LATE_FROM_ORDER: 20,
    MAX_MULT: 5,
    BASE_SCORE: Object.freeze({ 3: 100, 5: 100, 6: 100, 7: 250 })
  });

  // ---- 난수 (mulberry32 계열, 상태는 정수 1개) ----
  function hash32(a) {
    a = (a + 0x6D2B79F5) >>> 0;
    var t = a;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return (t ^ (t >>> 14)) >>> 0;
  }
  function nextFloat(state, key) {
    state[key] = (state[key] + 0x6D2B79F5) >>> 0;
    return hash32(state[key] - 0x6D2B79F5) / 4294967296;
  }
  function seedFromString(str) {
    var h = 2166136261;
    for (var i = 0; i < str.length; i++) {
      h ^= str.charCodeAt(i);
      h = Math.imul(h, 16777619);
    }
    return h >>> 0;
  }
  function normSeed(seed) {
    if (typeof seed === 'string') return seedFromString(seed);
    return (Number(seed) >>> 0);
  }

  // ---- 혼합 ----
  function mix(colors) {
    var v = 0;
    for (var i = 0; i < colors.length; i++) v |= colors[i];
    return v;
  }
  function isPrimary(color) { return color === 1 || color === 2 || color === 4; }
  function isMixed(color) { return color === 3 || color === 5 || color === 6 || color === 7; }

  // ---- 주문: k번째 주문 색은 (시드, k) 만으로 결정 ----
  function orderColorAt(seed, k) {
    var u = hash32(hash32((normSeed(seed) ^ 0x9E3779B9) >>> 0) + Math.imul(k + 1, 0x85EBCA6B)) / 4294967296;
    var pBlack = 0;
    if (k >= CONFIG.BLACK_LATE_FROM_ORDER) pBlack = CONFIG.BLACK_RATE_LATE;
    else if (k >= CONFIG.BLACK_FROM_ORDER) pBlack = CONFIG.BLACK_RATE_EARLY;
    if (u < pBlack) return 7;
    var v = (u - pBlack) / (1 - pBlack);
    return SECONDARIES[Math.min(2, Math.floor(v * 3))];
  }
  function orderSequence(seed, n) {
    var out = [];
    for (var k = 0; k < n; k++) out.push(orderColorAt(seed, k));
    return out;
  }
  function orderInterval(n) {
    return Math.max(CONFIG.ORDER_INTERVAL_MIN, CONFIG.ORDER_INTERVAL_START - CONFIG.ORDER_INTERVAL_STEP * n);
  }
  function spawnOrder(state) {
    var id = state.nextOrderId++;
    state.queue.push({ id: id, color: orderColorAt(state.seed, id), born: state.tick });
  }

  // ---- 판 ----
  function drawPrimary(state) {
    return PRIMARIES[Math.min(2, Math.floor(nextFloat(state, 'rngBoard') * 3))];
  }
  function createGame(seed) {
    var s = {
      seed: normSeed(seed),
      rngBoard: hash32((normSeed(seed) ^ 0x51ED270B) >>> 0),
      grid: [],
      queue: [],
      nextOrderId: 0,
      timedOrders: 0,
      nextOrderTick: orderInterval(0),
      tick: 0,
      score: 0,
      mult: 1,
      maxMult: 1,
      delivered: 0,
      wasted: 0,
      strokes: 0,
      over: false,
      overReason: null
    };
    for (var r = 0; r < CONFIG.SIZE; r++) {
      var row = [];
      for (var c = 0; c < CONFIG.SIZE; c++) row.push(drawPrimary(s));
      s.grid.push(row);
    }
    for (var i = 0; i < CONFIG.START_ORDERS; i++) spawnOrder(s);
    return s;
  }
  function clone(state) {
    var t = {};
    for (var k in state) t[k] = state[k];
    t.grid = state.grid.map(function (row) { return row.slice(); });
    t.queue = state.queue.map(function (o) { return { id: o.id, color: o.color, born: o.born }; });
    return t;
  }
  function timeLeftTicks(state) { return Math.max(0, CONFIG.TOTAL_TICKS - state.tick); }
  function inBounds(r, c) {
    return Number.isInteger(r) && Number.isInteger(c) && r >= 0 && c >= 0 && r < CONFIG.SIZE && c < CONFIG.SIZE;
  }

  // 빈칸(0)을 메움: 위 칸이 내려오고 맨 위에 새 원색. 바뀐 칸 목록 반환
  function settle(state) {
    var changed = [];
    for (var c = 0; c < CONFIG.SIZE; c++) {
      var lowestHole = -1;
      for (var r = CONFIG.SIZE - 1; r >= 0; r--) if (state.grid[r][c] === 0) { lowestHole = r; break; }
      if (lowestHole < 0) continue;
      var w = CONFIG.SIZE - 1;
      for (var r2 = CONFIG.SIZE - 1; r2 >= 0; r2--) {
        var v = state.grid[r2][c];
        if (v !== 0) { state.grid[w][c] = v; w--; }
      }
      for (; w >= 0; w--) state.grid[w][c] = drawPrimary(state);
      for (var r3 = lowestHole; r3 >= 0; r3--) changed.push([r3, c]);
    }
    return changed;
  }

  // ---- 행동 1: 긋기 ----
  function validateStroke(state, path) {
    if (state.over) return { ok: false, reason: 'over' };
    if (!Array.isArray(path) || path.length < CONFIG.STROKE_MIN || path.length > CONFIG.STROKE_MAX) {
      return { ok: false, reason: 'length' };
    }
    for (var i = 0; i < path.length; i++) {
      if (!inBounds(path[i][0], path[i][1])) return { ok: false, reason: 'bounds' };
    }
    for (var a = 0; a < path.length; a++) {
      for (var b = a + 1; b < path.length; b++) {
        if (path[a][0] === path[b][0] && path[a][1] === path[b][1]) return { ok: false, reason: 'revisit' };
      }
    }
    for (var j = 1; j < path.length; j++) {
      var d = Math.abs(path[j][0] - path[j - 1][0]) + Math.abs(path[j][1] - path[j - 1][1]);
      if (d !== 1) return { ok: false, reason: 'adjacent' };
    }
    return { ok: true };
  }
  function strokeColor(state, path) {
    var v = 0;
    for (var i = 0; i < path.length; i++) v |= state.grid[path[i][0]][path[i][1]];
    return v;
  }
  function applyStroke(state, path) {
    var check = validateStroke(state, path);
    if (!check.ok) return check;
    var inputs = [];
    for (var i = 0; i < path.length; i++) inputs.push(state.grid[path[i][0]][path[i][1]]);
    var color = mix(inputs);
    var last = path[path.length - 1];
    var holesBelow = 0;
    for (var k = 0; k < path.length - 1; k++) {
      state.grid[path[k][0]][path[k][1]] = 0;
      if (path[k][1] === last[1] && path[k][0] > last[0]) holesBelow++;
    }
    state.grid[last[0]][last[1]] = color;
    var changed = settle(state);
    state.strokes++;
    return { ok: true, color: color, inputs: inputs, at: [last[0] + holesBelow, last[1]], changed: changed };
  }

  // ---- 행동 2: 납품 (혼합색 칸 탭) ----
  function deliver(state, r, c) {
    if (state.over) return { ok: false, reason: 'over' };
    if (!inBounds(r, c)) return { ok: false, reason: 'bounds' };
    var color = state.grid[r][c];
    if (!isMixed(color)) return { ok: false, reason: 'primary' };
    var idx = -1;
    for (var i = 0; i < state.queue.length; i++) if (state.queue[i].color === color) { idx = i; break; }
    state.grid[r][c] = 0;
    var changed = settle(state);
    if (idx < 0) {
      state.mult = 1;
      state.wasted++;
      return { ok: true, matched: false, color: color, changed: changed };
    }
    var order = state.queue.splice(idx, 1)[0];
    var gain = CONFIG.BASE_SCORE[color] * state.mult;
    state.score += gain;
    state.delivered++;
    state.mult = Math.min(CONFIG.MAX_MULT, state.mult + 1);
    if (state.mult > state.maxMult) state.maxMult = state.mult;
    if (state.queue.length === 0) spawnOrder(state);
    return { ok: true, matched: true, color: color, gain: gain, orderId: order.id, mult: state.mult, changed: changed };
  }

  // ---- 시간 ----
  function tick(state, n) {
    var count = n === undefined ? 1 : n;
    for (var i = 0; i < count; i++) {
      if (state.over) return state;
      state.tick++;
      if (state.tick >= state.nextOrderTick) {
        spawnOrder(state);
        state.timedOrders++;
        state.nextOrderTick += orderInterval(state.timedOrders);
        if (state.queue.length > CONFIG.QUEUE_LIMIT) {
          state.over = true;
          state.overReason = 'overflow';
          return state;
        }
      }
      if (state.tick >= CONFIG.TOTAL_TICKS) {
        state.over = true;
        state.overReason = 'time';
      }
    }
    return state;
  }

  // ---- 가능한 긋기 전수 (방향 구분) ----
  var DIRS = [[-1, 0], [1, 0], [0, -1], [0, 1]];
  var ALL_STROKES = (function () {
    var out = [];
    for (var r = 0; r < CONFIG.SIZE; r++) for (var c = 0; c < CONFIG.SIZE; c++) {
      for (var d = 0; d < 4; d++) {
        var r1 = r + DIRS[d][0], c1 = c + DIRS[d][1];
        if (!inBounds(r1, c1)) continue;
        out.push([[r, c], [r1, c1]]);
        for (var e = 0; e < 4; e++) {
          var r2 = r1 + DIRS[e][0], c2 = c1 + DIRS[e][1];
          if (!inBounds(r2, c2) || (r2 === r && c2 === c)) continue;
          out.push([[r, c], [r1, c1], [r2, c2]]);
        }
      }
    }
    return out;
  })();
  function listStrokes(state) {
    return state.over ? [] : ALL_STROKES.slice();
  }

  return {
    COLORS: COLORS, COLOR_NAMES: COLOR_NAMES, PRIMARIES: PRIMARIES, SECONDARIES: SECONDARIES, CONFIG: CONFIG,
    mix: mix, isPrimary: isPrimary, isMixed: isMixed,
    seedFromString: seedFromString, orderColorAt: orderColorAt, orderSequence: orderSequence, orderInterval: orderInterval,
    createGame: createGame, clone: clone, timeLeftTicks: timeLeftTicks,
    validateStroke: validateStroke, strokeColor: strokeColor, applyStroke: applyStroke, deliver: deliver,
    tick: tick, listStrokes: listStrokes
  };
});
