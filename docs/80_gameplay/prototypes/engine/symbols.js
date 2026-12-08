/* 색각 대비 기호 단일 원본 (검수 1회차 Q8, 01_core-rules-spec.md 4.2 표)
 * - 24 단위 상자 안의 SVG 경로. f = 채움, s = 선 굵기(선 기호)
 * - 사용처: overpaint-order.html (SYMBOLS 사본, 테스트 H8 이 글자 단위 대조),
 *           mockups/e11-symbol-sheet.html (SYM, 테스트 H9 가 경로 대조),
 *           test-sheets/boards-print.html 판 W (tools/sim_sheets.py 가 이 파일을 읽어 그림)
 * - 채택 근거: 12px 래스터 겹침 최대 0.58 / 평균 0.31 (기존 덧칠 화면안 0.89 / 0.61), tools/output/symbol_overlap.txt
 * - 상태: 잠정 (사람 변별 E11 전 [미검증])
 */
(function (root, factory) {
  if (typeof module === 'object' && module.exports) module.exports = factory();
  else root.InkSymbols = factory();
})(typeof globalThis !== 'undefined' ? globalThis : this, function () {
  'use strict';
  var SYMBOLS = {
    R: { d: 'M12 3L21 12L12 21L3 12Z', f: 1, label: '마름모' },
    B: { d: 'M3 9c3-4 6-4 9 0s6 4 9 0M3 17c3-4 6-4 9 0s6 4 9 0', s: 3, label: '물결 두 줄' },
    Y: { d: 'M9 3h6v18h-6Z', f: 1, label: '세로 막대' },
    G: { d: 'M3 7h18a9 9 0 0 1-18 0Z', f: 1, label: '아래 반원' },
    P: { d: 'M3.8 7a3.2 3.2 0 1 0 6.4 0a3.2 3.2 0 1 0-6.4 0ZM13.8 7a3.2 3.2 0 1 0 6.4 0a3.2 3.2 0 1 0-6.4 0ZM3.8 17a3.2 3.2 0 1 0 6.4 0a3.2 3.2 0 1 0-6.4 0ZM13.8 17a3.2 3.2 0 1 0 6.4 0a3.2 3.2 0 1 0-6.4 0Z', f: 1, label: '점 네 개' },
    O: { d: 'M4 6h14v14', s: 4, label: '꺾쇠' }
  };
  var INK = '#1B1E28';
  // 칸 색 위 기호 색: 흰색과 INK 중 대비가 큰 쪽 (WCAG 상대 휘도)
  function lum(hex) {
    var v = [1, 3, 5].map(function (i) {
      var c = parseInt(hex.slice(i, i + 2), 16) / 255;
      return c <= 0.03928 ? c / 12.92 : Math.pow((c + 0.055) / 1.055, 2.4);
    });
    return 0.2126 * v[0] + 0.7152 * v[1] + 0.0722 * v[2];
  }
  function contrast(a, b) { var x = lum(a), y = lum(b); return (Math.max(x, y) + 0.05) / (Math.min(x, y) + 0.05); }
  function inkOn(bg) { return contrast(bg, '#FFFFFF') >= contrast(bg, INK) ? '#FFFFFF' : INK; }
  function svgPath(k, color) {
    var m = SYMBOLS[k];
    var paint = m.f ? 'fill="' + color + '"' :
      'fill="none" stroke="' + color + '" stroke-width="' + m.s + '" stroke-linecap="round" stroke-linejoin="round"';
    return '<path d="' + m.d + '" ' + paint + '/>';
  }
  return { SYMBOLS: SYMBOLS, INK: INK, inkOn: inkOn, contrast: contrast, svgPath: svgPath };
});
