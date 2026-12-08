// mix-solo.html 완주 드라이버: 12판(연습 3 + E7a 9) 각각 엔진 solutions(단서와 모순 없는 배치, 유일해) 첫 해를
// 칩 탭 → 칸 탭(포인터 누름·뗌)으로 놓고 제출 버튼 클릭. 결과 = window.__pt.log
(function () {
  var M = window.MixEngine, log = window.__pt.log;
  var set = M.buildBoards(), lv = set.practice.concat(set.e7a);
  var btns = document.querySelectorAll('#level-list .lv');
  lv.forEach(function (L, i) {
    btns[i].click();
    var sol = M.solutions(L.puzzle)[0];
    M.COLORS.forEach(function (col) {
      var chip = document.querySelector('#chips [data-color="' + col + '"]');
      var xy = ptCenter(chip);
      ptPointer(chip, 'pointerdown', xy, 4); ptPointer(document, 'pointerup', xy, 4);
      var cell = document.querySelector('#clue-board [data-i="' + sol[col] + '"]');
      xy = ptCenter(cell);
      ptPointer(cell, 'pointerdown', xy, 4); ptPointer(document, 'pointerup', xy, 4);
    });
    var sb = document.getElementById('btn-submit');
    var cs = getComputedStyle(sb);
    sb.click();
    log.push((i + 1) + '판 ' + L.id + ' | 입력 R' + sol.R + ' B' + sol.B + ' Y' + sol.Y + ' | 제출 버튼 글자 ' + cs.color + ' / 바탕 ' + cs.backgroundColor +
      ' | 결과 ' + document.getElementById('feedback').textContent.slice(0, 20));
  });
  log.push('기록 목록: ' + document.getElementById('record-list').textContent);
  log.push('가로 스크롤 ' + (document.documentElement.scrollWidth > document.documentElement.clientWidth ? '있음' : '없음') + ' | 폭 ' + window.innerWidth + 'px');
  window.__pt.done = true;
})();
