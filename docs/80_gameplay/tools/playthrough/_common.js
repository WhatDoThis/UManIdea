// 공통: 페이지 안에서 실행. 콘솔 오류·경고·예외를 모아 window.__pt.console 에 기록 (검수 2회차 Q1)
// 사용: 각 드라이버 파일 맨 앞에 이 파일 내용을 붙여 넣어 실행 (도구: 브라우저 개발자 콘솔 또는 내장 브라우저 javascript 실행)
window.__pt = window.__pt || { log: [], console: [], done: false };
(function () {
  if (window.__ptHooked) return;
  window.__ptHooked = true;
  ['error', 'warn'].forEach(function (k) {
    var orig = console[k];
    console[k] = function () { window.__pt.console.push(k + ': ' + Array.prototype.join.call(arguments, ' ')); return orig.apply(console, arguments); };
  });
  window.addEventListener('error', function (e) { window.__pt.console.push('exception: ' + e.message); });
  window.addEventListener('unhandledrejection', function (e) { window.__pt.console.push('rejection: ' + e.reason); });
})();
function ptCenter(el) { var r = el.getBoundingClientRect(); return { x: r.left + r.width / 2, y: r.top + r.height / 2 }; }
function ptPointer(target, type, xy, id) {
  target.dispatchEvent(new PointerEvent(type, { bubbles: true, cancelable: true, clientX: xy.x, clientY: xy.y, pointerId: id || 1, pointerType: 'mouse', button: 0, isPrimary: true }));
}
