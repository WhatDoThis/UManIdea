// m3 스파이크: 판 묶음(daily_2027.json) 365판을 브라우저용 순수 JS 엔진으로 실행 시 재검증하는 비용 측정
// 실행: node docs/60_engineering/lead-2/members/spike/m3_runtime_verify.js  (설치 없음, 읽기 전용)
'use strict';
const fs = require('fs'), path = require('path');
const root = path.resolve(__dirname, '../../../../..');
const E = require(path.join(root, 'docs/80_gameplay/prototypes/engine/overpaint-engine.js'));
const bundle = JSON.parse(fs.readFileSync(path.join(root, 'docs/80_gameplay/boards/daily_2027.json'), 'utf8'));
function toBoard(b) {
  const target = b.target.split('').map(ch => ch === bundle.blank ? null : ch);
  const colors = [...new Set(target.filter(Boolean))].sort();
  return { n: b.n, K: colors.length, colors, target };
}
let pass = 0, kMismatch = 0, ahaMs = 0, maxMs = 0;
const t0 = process.hrtime.bigint();
for (const b of bundle.boards) {
  const s = process.hrtime.bigint();
  const board = toBoard(b);
  if (board.K !== b.k) kMismatch++;
  const v = E.verifyBoard(board);
  if (v.pass) pass++;
  const a0 = process.hrtime.bigint(); E.ahaOf(board); ahaMs += Number(process.hrtime.bigint() - a0) / 1e6;
  const ms = Number(process.hrtime.bigint() - s) / 1e6; if (ms > maxMs) maxMs = ms;
}
const total = Number(process.hrtime.bigint() - t0) / 1e6;
const raw = fs.readFileSync(path.join(root, 'docs/80_gameplay/boards/daily_2027.json'));
const gz = require('zlib').gzipSync(raw).length;
console.log(`node ${process.version}`);
console.log(`boards=${bundle.boards.length} format=${bundle.format}`);
console.log(`verify pass=${pass}/${bundle.boards.length} kMismatch=${kMismatch}`);
console.log(`total_ms=${total.toFixed(1)} per_board_avg_ms=${(total / bundle.boards.length).toFixed(2)} max_ms=${maxMs.toFixed(1)} aha_total_ms=${ahaMs.toFixed(1)}`);
console.log(`bundle_bytes=${raw.length} gzip_bytes=${gz}`);
