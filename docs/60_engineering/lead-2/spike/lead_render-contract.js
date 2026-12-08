// 팀장 2 스파이크: 렌더 계약 render(vm, viewport) -> commands[] 순수성 + hitTest 왕복 + 360px 배치 검사
// 설치 0, 외부 라이브러리 0. 실행: node lead_render-contract.js
'use strict';
const fs = require('fs'), path = require('path'), zlib = require('zlib');
const ROOT = path.resolve(__dirname, '../../../80_gameplay');
const E = require(path.join(ROOT, 'prototypes/engine/overpaint-engine.js'));
const bundle = JSON.parse(fs.readFileSync(path.join(ROOT, 'boards/daily_2027.json'), 'utf8'));

// ---- view/ (순수, DOM·엔진 import 0) ----
function toBoard(e) { const rows = []; for (let r = 0; r < e.n; r++) rows.push(e.target.slice(r * e.n, (r + 1) * e.n).split("").join(" ")); return E.parseBoard(rows); }
function selectVM(board) { return { n: board.n, target: board.target.slice() }; }
function layout(vm, vp) {
  const pad = 12, top = 96, bottom = 120;
  const side = Math.min(vp.w - pad * 2, vp.h - top - bottom);
  const cell = Math.floor(side / vm.n), x0 = Math.floor((vp.w - cell * vm.n) / 2);
  const cells = [];
  for (let r = 0; r < vm.n; r++) for (let c = 0; c < vm.n; c++) cells.push({ r, c, x: x0 + c * cell, y: top + r * cell, w: cell, h: cell });
  return { cell, cells, buttons: [{ id: 'next', x: pad, y: vp.h - 64, w: vp.w - pad * 2, h: 52 }] };
}
function render(vm, vp) {
  const L = layout(vm, vp);
  return L.cells.map(k => ({ op: 'rect', x: k.x, y: k.y, w: k.w, h: k.h, fill: vm.target[k.r * vm.n + k.c] || '.' }))
    .concat(L.cells.filter(k => vm.target[k.r * vm.n + k.c]).map(k => ({ op: 'glyph', x: k.x + k.w / 2, y: k.y + k.h / 2, glyph: vm.target[k.r * vm.n + k.c] })));
}
function hitTest(L, x, y) {
  for (const k of L.cells) if (x >= k.x && x < k.x + k.w && y >= k.y && y < k.y + k.h) return { r: k.r, c: k.c };
  for (const b of L.buttons) if (x >= b.x && x < b.x + b.w && y >= b.y && y < b.y + b.h) return { ui: b.id };
  return null;
}

// ---- 검사 ----
const vp = { w: 360, h: 640, dpr: 2 };
let boards = 0, cmds = 0, idemFail = 0, hitFail = 0, overflow = 0, minCell = 1e9, cellChecks = 0;
const t0 = process.hrtime.bigint();
for (const e of bundle.boards) {
  const vm = selectVM(toBoard(e));
  const a = JSON.stringify(render(vm, vp)), b = JSON.stringify(render(vm, vp));
  if (a !== b) idemFail++;
  cmds += JSON.parse(a).length;
  const L = layout(vm, vp); minCell = Math.min(minCell, L.cell);
  for (const k of L.cells) {
    if (k.x + k.w > vp.w - 12 || k.x < 12) overflow++;
    for (const [px, py] of [[k.x + k.w / 2, k.y + k.h / 2], [k.x + 1, k.y + 1], [k.x + k.w - 2, k.y + k.h - 2]]) {
      const h = hitTest(L, px, py); cellChecks++;
      if (!h || h.r !== k.r || h.c !== k.c) hitFail++;
    }
  }
  boards++;
}
const ms = Number(process.hrtime.bigint() - t0) / 1e6;
const src = fs.readFileSync(__filename, 'utf8');
const viewSrc = src.slice(src.indexOf('// ---- view/'), src.indexOf('// ---- 검사'));
const domRefs = (viewSrc.match(/\b(document|window|localStorage|PIXI|Phaser|canvas)\b/g) || []).length;
console.log('node ' + process.version);
console.log(`boards=${boards} viewport=${vp.w}x${vp.h} commands_total=${cmds}`);
console.log(`idempotent_fail=${idemFail} hit_checks=${cellChecks} hit_fail=${hitFail} overflow_cells=${overflow} min_cell_px=${minCell}`);
console.log(`view_dom_engine_refs=${domRefs} view_src_bytes=${Buffer.byteLength(viewSrc)} view_gzip9_bytes=${zlib.gzipSync(viewSrc, { level: 9 }).length}`);
console.log(`total_ms=${ms.toFixed(1)}`);
