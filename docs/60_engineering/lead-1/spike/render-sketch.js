// 팀장 1 스파이크: Canvas 2D 판 렌더러 최소 스케치 (제품 코드 아님, D6 준수 = 설계 검증용)
// 입력: 판 {n, target}, 기호 SYMBOLS(symbols.js 경로 문자열), 색표 PAL / 출력: ctx 호출만 (DOM 0)
'use strict';
function createRenderer(ctx, SYMBOLS, PAL, inkOn) {
  const sym = {};
  for (const k in SYMBOLS) sym[k] = new Path2D(SYMBOLS[k].d);
  function layout(w, h, n) {
    const pad = Math.round(w * 0.04);
    const size = Math.min(w - pad * 2, Math.round(h * 0.55));
    const cell = Math.floor(size / n);
    return { x: Math.round((w - cell * n) / 2), y: pad, cell: cell };
  }
  function drawSymbol(k, x, y, cell, bg) {
    const m = SYMBOLS[k], s = (cell * 0.5) / 24, c = inkOn(bg);
    ctx.save();
    ctx.translate(x + cell * 0.25, y + cell * 0.25);
    ctx.scale(s, s);
    if (m.f) { ctx.fillStyle = c; ctx.fill(sym[k]); }
    else { ctx.strokeStyle = c; ctx.lineWidth = m.s; ctx.lineCap = 'round'; ctx.lineJoin = 'round'; ctx.stroke(sym[k]); }
    ctx.restore();
  }
  function drawBoard(board, cells, w, h, dpr) {
    const L = layout(w, h, board.n);
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    ctx.fillStyle = '#F4F1EA'; ctx.fillRect(0, 0, w, h);
    for (let i = 0; i < board.n * board.n; i++) {
      const r = (i / board.n) | 0, c = i % board.n, x = L.x + c * L.cell, y = L.y + r * L.cell;
      const k = cells[i];
      ctx.fillStyle = k === '.' ? '#FFFFFF' : PAL[k];
      ctx.fillRect(x + 1, y + 1, L.cell - 2, L.cell - 2);
      if (k !== '.') drawSymbol(k, x, y, L.cell, PAL[k]);
    }
    return L;
  }
  function hit(L, n, px, py) {
    const c = Math.floor((px - L.x) / L.cell), r = Math.floor((py - L.y) / L.cell);
    return r >= 0 && c >= 0 && r < n && c < n ? { r: r, c: c } : null;
  }
  return { layout: layout, drawBoard: drawBoard, hit: hit };
}
module.exports = { createRenderer };
