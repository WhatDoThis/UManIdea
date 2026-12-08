// dye-orders.html 실시간 90초 드라이버: 0.5초마다 화면 판·대기줄 상태를 읽고 (1) 대기줄 색과 같은 혼합칸이 있으면 탭(납품)
// (2) 없으면 맨 앞 주문 색을 만드는 긋기(없으면 대기줄 다른 색)를 포인터 끌기로 입력. 주소에 ?seed=e5-01 을 붙여 연 뒤 실행
// 엔진·DyeProto 는 읽기 전용(긋기 후보 목록·현재 판 읽기). 입력은 포인터 이벤트만. 종료 시 window.__pt.done = true
(function () {
  var E = window.DyeEngine, P = window.DyeProto, log = window.__pt.log;
  var board = document.getElementById('board');
  function cellEl(r, c) { return board.children[r * E.CONFIG.SIZE + c]; }
  function act() {
    var st = P.getState();
    if (!P.isRunning()) {
      log.push('종료 | 사유 ' + st.overReason + ' | 점수 ' + st.score + ' | 납품 ' + st.delivered + ' | 낭비 ' + st.wasted + ' | 진행 ' + (st.tick / 10).toFixed(1) + '초 | 시드 ' + st.seed);
      log.push('화면 종료 문구: ' + document.getElementById('end-reason').textContent + ' / ' + document.getElementById('end-score').textContent);
      window.__pt.done = true; return;
    }
    var want = st.queue.map(function (o) { return o.color; });
    for (var r = 0; r < 5; r++) for (var c = 0; c < 5; c++) {
      if (E.isMixed(st.grid[r][c]) && want.indexOf(st.grid[r][c]) >= 0) {
        var xy = ptCenter(cellEl(r, c));
        ptPointer(board, 'pointerdown', xy, 5); ptPointer(board, 'pointerup', xy, 5);
        return setTimeout(act, 500);
      }
    }
    var strokes = E.listStrokes(st), pick = null;
    for (var w = 0; w < want.length && !pick; w++) {
      for (var k = 0; k < strokes.length; k++) if (E.strokeColor(st, strokes[k]) === want[w]) { pick = strokes[k]; break; }
    }
    if (pick) {
      ptPointer(board, 'pointerdown', ptCenter(cellEl(pick[0][0], pick[0][1])), 6);
      for (var j = 1; j < pick.length; j++) ptPointer(board, 'pointermove', ptCenter(cellEl(pick[j][0], pick[j][1])), 6);
      ptPointer(board, 'pointerup', ptCenter(cellEl(pick[pick.length - 1][0], pick[pick.length - 1][1])), 6);
    }
    setTimeout(act, 500);
  }
  document.getElementById('btn-start-daily').click();
  log.push('시작 | ' + document.getElementById('seed-label').textContent);
  setTimeout(act, 500);
})();
