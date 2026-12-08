// 스파이크 전용 — 제품 코드 아님 (재사용 금지)
// V-a 내장 스냅샷 재현 (검수 2회차 Q8 보존). 설치 0, node 24 내장 t.assert.snapshot
// 1회차: node --test --test-update-snapshots docs/60_engineering/lead-1/spike/snapshot-sketch.test.cjs
// 2회차: node --test docs/60_engineering/lead-1/spike/snapshot-sketch.test.cjs  → 같은 명령 배열이면 pass
// 대상 = 순수 render(vm, vp) 스케치 (보완본 3장 계약 형태, 제품 코드 아님)
'use strict';
const test = require('node:test');
const path = require('path');
const E = require(path.join(__dirname, '../../../80_gameplay/prototypes/engine/overpaint-engine.js'));

function layout(n, vp) {
  const pad = 12, top = 96, bottom = 120;
  const side = Math.min(vp.w - pad * 2, vp.h - top - bottom);
  const cell = Math.floor(side / n), x0 = Math.floor((vp.w - cell * n) / 2);
  return { cell, x0, top };
}
function render(vm, vp) {
  const L = layout(vm.n, vp), cmds = [];
  for (let i = 0; i < vm.n * vm.n; i++) {
    const r = Math.floor(i / vm.n), c = i % vm.n, x = L.x0 + c * L.cell, y = L.top + r * L.cell;
    cmds.push({ op: 'rect', x, y, w: L.cell, h: L.cell, fill: vm.target[i] || '.' });
    if (vm.target[i]) cmds.push({ op: 'glyph', x: x + L.cell / 2, y: y + L.cell / 2, glyph: vm.target[i] });
  }
  return cmds;
}

test('V-a 스냅샷: 프로토 판 b2 360x640', (t) => {
  const lv = E.LEVELS.find((l) => l.id === 'b2');
  const b = E.boardOf(lv);
  const cmds = render({ n: b.n, target: b.target }, { w: 360, h: 640, dpr: 1 });
  t.assert.snapshot(cmds);
});
