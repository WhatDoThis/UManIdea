// overpaint-order.html 완주 드라이버: 13판 각각 정답 순서(엔진 answerOf)를 칩 클릭 + 칸 포인터 누름·뗌으로 입력
// 화면 입력만 씀. 엔진은 정답 순서 읽기에만 사용 (상태 변경 없음). 결과 = window.__pt.log
(function () {
  var E = window.OverpaintEngine, log = window.__pt.log;
  localStorage.removeItem('overpaint-proto-v1');
  document.getElementById('btn-reset-all').click();
  for (var i = 0; i < E.LEVELS.length; i++) {
    document.getElementById('btn-levels').click();
    document.querySelectorAll('#level-items .lv')[i].click();
    var lv = E.LEVELS[i], b = E.boardOf(lv), ans = E.answerOf(b);
    ans.forEach(function (d) {
      document.querySelector('#chips .chip[data-color="' + d.color + '"]').click();
      var cell = document.querySelector('#my-board .cell[data-i="' + (d.r * b.n + d.c) + '"]');
      var xy = ptCenter(cell);
      ptPointer(document.getElementById('my-board'), 'pointerdown', xy, 3);
      ptPointer(window, 'pointerup', xy, 3);
    });
    var s = window.__overpaint.snapshot();
    log.push((i + 1) + '판 ' + lv.id + ' | 입력 ' + ans.map(function (d) { return d.color + '(' + (d.r + 1) + ',' + (d.c + 1) + ')'; }).join('→') +
      ' | 국면 ' + s.phase + ' | 기록 ' + (s.results[lv.id] || '-'));
  }
  log.push('가로 스크롤 ' + (document.documentElement.scrollWidth > document.documentElement.clientWidth ? '있음' : '없음') + ' | 폭 ' + window.innerWidth + 'px');
  window.__pt.done = true;
})();
