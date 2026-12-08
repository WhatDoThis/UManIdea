'use strict';
// 검수 1회차 Q10: 재시험 R1~R5·연습 Q1·Q2 판(boards/retest_v1.json, Python gen_retest.py 생성)을 JS 엔진으로 독립 검산
const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const E = require('../engine/overpaint-engine.js');

const data = JSON.parse(fs.readFileSync(path.join(__dirname, '..', '..', 'boards', 'retest_v1.json'), 'utf8'));
const toDrops = (ans) => ans.split('->').map((t) => { const m = t.trim().match(/^([A-Z])\((\d),(\d)\)$/); return { color: m[1], r: +m[2] - 1, c: +m[3] - 1 }; });

test('RT1 R1~R5·Q1·Q2: 7판, 정답 낙하 = 목표판, 위치 유일 + 무추측, need 값 일치', () => {
  assert.deepEqual(data.boards.map((b) => b.id), ['R1', 'R2', 'R3', 'R4', 'R5', 'Q1', 'Q2']);
  for (const b of data.boards) {
    const board = E.parseBoard(b.rows);
    assert.ok(E.sameGrid(E.paint(board.n, toDrops(b.answer)), board.target), b.id + ' 정답');
    const v = E.verifyBoard(board);
    assert.ok(v.pass, b.id + ' 유일·무추측');
    assert.equal(v.need, b.need, b.id + ' need');
  }
  assert.deepEqual(data.boards.slice(0, 5).map((b) => b.need), [1, 1, 2, 1, 2]);
});

test('RT2 X1 E7b 연습: 안개 칸 3개, 안개 칸을 원판 내용으로 채우면 바탕 판과 같음', () => {
  const x = data.e7b_practice;
  assert.equal(x.fog_cells.length, 3);
  const fog = x.rows_fog.join(' ').split(/\s+/), full = x.rows_full.join(' ').split(/\s+/);
  fog.forEach((v, i) => { if (x.fog_cells.includes(i)) assert.equal(v, '?'); else assert.equal(v, full[i]); });
});
