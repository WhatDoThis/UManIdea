const fs=require('fs');const path=require('path');
const I=require('./icons-data.js');const OUT=process.argv[2];
const defs=fs.readFileSync(path.join(__dirname,'_defs.txt'),'utf8');
const data=JSON.stringify(I.map(i=>({id:i.id,ko:i.ko,fn:i.fn,where:i.where})));
const html=`<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>아이콘 세트 견본 (덧칠 순서+, 팀장 2 m4)</title>
<!--
  목적: '덧칠 순서+' UI 아이콘 ${I.length}종 견본. 24 격자 겹쳐 보기, 24px·48px 표시, 44px 이상 터치 목표 버튼 예시
  변형 수: 2 스타일 (A 선형 = 권장 / B 채움 칩형) x 아이콘 ${I.length}종 x 크기 2 + 버튼 예시 4묶음 (상단 줄, 진행, 성공, 실패)
  사용 토큰: 동결 프로토타입 overpaint-order-e00-712770.html :root (--ink --paper --blank --line --soft --warn --ok), 버튼 바탕 #fff, 테두리 2px, 모서리 10px
  원본: 같은 폴더 icons.svg 의 defs 를 그대로 인라인 (단일 파일, 외부 요청 0)
-->
<style>
  :root {
    --ink: #1a1c24; --paper: #e8ecf1; --blank: #f8f9fb; --line: #d5dce5; --soft: #4a5263;
    --warn: #b3261e; --ok: #1f6f43; --c-B: #2450b8;
    --r-btn: 10px; --stroke: 2px;
  }
  * { box-sizing: border-box; }
  html { -webkit-text-size-adjust: 100%; }
  body { margin: 0; background: var(--paper); color: var(--ink);
    font: 16px/1.5 system-ui, -apple-system, "Segoe UI", "Malgun Gothic", "Apple SD Gothic Neo", sans-serif; }
  main { max-width: 1040px; margin: 0 auto; padding: 12px 12px 40px; }
  h1 { font-size: 24px; line-height: 1.3; margin: 4px 0; }
  h2 { font-size: 19px; line-height: 1.35; margin: 28px 0 8px; }
  p { margin: 0 0 8px; max-width: 40em; }
  .lead, .note { color: var(--soft); }
  .note { font-size: 14px; }
  button { font: inherit; color: inherit; }
  :focus-visible { outline: 3px solid var(--c-B); outline-offset: 2px; }
  svg.ic { display: block; flex: none; }

  .switch { display: flex; flex-wrap: wrap; gap: 8px; margin: 12px 0; }
  .switch button { min-height: 44px; padding: 4px 14px; border: var(--stroke) solid var(--ink); border-radius: var(--r-btn); background: #fff; cursor: pointer; }
  .switch button[aria-pressed="true"] { background: var(--ink); color: var(--paper); }

  .grid { display: grid; gap: 10px; grid-template-columns: repeat(auto-fill, minmax(150px, 1fr)); }
  .cell { background: #fff; border: 1px solid var(--line); border-radius: 12px; padding: 10px; }
  .cell .pair { display: flex; align-items: center; gap: 14px; }
  .big { position: relative; width: 48px; height: 48px; }
  .big .gridov { position: absolute; inset: 0; display: none; }
  .showgrid .big .gridov { display: block; }
  .cell b { display: block; margin-top: 6px; font-size: 15px; }
  .cell small { display: block; font-size: 13px; color: var(--soft); line-height: 1.4; }

  .demo { background: #fff; border: var(--stroke) solid var(--ink); border-radius: 16px; padding: 12px; margin-bottom: 12px; max-width: 420px; }
  .demo h3 { font-size: 15px; margin: 0 0 8px; color: var(--soft); }
  .top { display: grid; grid-template-columns: 44px 1fr 44px 44px; gap: 8px; align-items: center; }
  .btn { min-height: 48px; min-width: 44px; display: inline-flex; align-items: center; justify-content: center; gap: 8px;
    padding: 4px 14px; border: var(--stroke) solid var(--ink); border-radius: var(--r-btn); background: #fff; cursor: pointer; line-height: 1.25; }
  .btn.icon { width: 44px; height: 44px; min-height: 44px; padding: 0; }
  .btn.primary { background: var(--ink); color: var(--paper); --knock: var(--ink); }
  .btn { --knock: #fff; }
  .btn.danger { color: var(--warn); border-color: var(--warn); }
  .btn:disabled { opacity: .4; cursor: default; }
  .btn.lv { justify-content: flex-start; font-weight: 800; }
  .row { display: flex; flex-wrap: wrap; gap: 8px; }
  .measure .btn { outline: 1px dashed var(--soft); outline-offset: 3px; }

  .tablewrap { overflow-x: auto; max-width: 100%; }
  table { border-collapse: collapse; font-size: 15px; }
  th, td { border: 1px solid var(--line); padding: 6px 8px; text-align: left; vertical-align: top; }
  th { background: var(--blank); }
  td.num { text-align: right; font-variant-numeric: tabular-nums; }
</style>
</head>
<body>
<svg width="0" height="0" style="position:absolute" aria-hidden="true">
${defs}
<symbol id="grid24" viewBox="0 0 24 24"><g fill="none" stroke="#2450b8" stroke-width="0.08" opacity="0.55">${Array.from({length:25},(_,i)=>`<path d="M${i} 0V24M0 ${i}H24"/>`).join('')}</g><rect x="2" y="2" width="20" height="20" fill="none" stroke="#b3261e" stroke-width="0.12" stroke-dasharray="0.5 0.5"/></symbol>
</svg>
<main>
  <h1>아이콘 세트 견본</h1>
  <p class="lead">권장 = A 선형. 24 격자, 선 2px, 둥근 끝·둥근 이음, 그림 영역 20 x 20 (안전 여백 2px).</p>

  <div class="switch" role="group" aria-label="스타일과 격자">
    <button type="button" data-style="a" aria-pressed="true">A 선형 (권장)</button>
    <button type="button" data-style="b" aria-pressed="false">B 채움 칩형</button>
    <button type="button" id="gridtog" aria-pressed="false">24 격자 겹쳐 보기</button>
  </div>

  <h2>아이콘 ${I.length}종 (48px, 24px)</h2>
  <div class="grid" id="grid"></div>

  <h2>버튼 예시 (터치 목표 44px 이상)</h2>
  <p class="note">점선 = 터치 영역 경계. 아이콘만 있는 버튼 44 x 44, 글자 버튼 높이 48. 아이콘 단독 버튼은 aria-label 필수, 행동 버튼은 아이콘 + 글자 병기.</p>
  <div id="demos" class="measure">
    <div class="demo"><h3>상단 줄</h3>
      <div class="top">
        <button class="btn icon" type="button" aria-label="이전 판"><svg class="ic" width="24" height="24" style="transform:scaleX(-1)"><use data-i="next"/></svg></button>
        <button class="btn lv" type="button"><svg class="ic" width="24" height="24"><use data-i="levels"/></svg>7번째 판</button>
        <button class="btn icon" type="button" aria-label="소리 끄기" aria-pressed="true" id="snd"><svg class="ic" width="24" height="24"><use data-i="sound-on"/></svg></button>
        <button class="btn icon" type="button" aria-label="설정"><svg class="ic" width="24" height="24"><use data-i="settings"/></svg></button>
      </div>
    </div>
    <div class="demo"><h3>진행 중</h3>
      <div class="row">
        <button class="btn" type="button"><svg class="ic" width="24" height="24"><use data-i="rewind"/></svg>되감기</button>
        <button class="btn" type="button"><svg class="ic" width="24" height="24"><use data-i="hint"/></svg>근거 보기</button>
        <button class="btn" type="button" aria-pressed="false"><svg class="ic" width="24" height="24"><use data-i="zoom"/></svg>목표판 크게</button>
        <button class="btn danger" type="button"><svg class="ic" width="24" height="24"><use data-i="giveup"/></svg>포기</button>
      </div>
    </div>
    <div class="demo"><h3>성공 뒤</h3>
      <div class="row">
        <button class="btn primary" type="button"><svg class="ic" width="24" height="24"><use data-i="next"/></svg>다음 판</button>
        <button class="btn" type="button"><svg class="ic" width="24" height="24"><use data-i="replay"/></svg>덧칠 다시 보기</button>
        <button class="btn icon" type="button" aria-label="결과 공유"><svg class="ic" width="24" height="24"><use data-i="share"/></svg></button>
      </div>
    </div>
    <div class="demo"><h3>실패 뒤</h3>
      <div class="row">
        <button class="btn primary" type="button"><svg class="ic" width="24" height="24"><use data-i="retry"/></svg>재도전</button>
        <button class="btn" type="button"><svg class="ic" width="24" height="24"><use data-i="answer"/></svg>정답 보기</button>
        <button class="btn" type="button"><svg class="ic" width="24" height="24"><use data-i="last"/></svg>직전 시도 보기</button>
        <button class="btn icon" type="button" aria-label="닫기"><svg class="ic" width="24" height="24"><use data-i="close"/></svg></button>
      </div>
    </div>
  </div>

  <h2>두 스타일 비교</h2>
  <div class="tablewrap"><table>
    <thead><tr><th>기준</th><th>A 선형 (권장)</th><th>B 채움 칩형</th></tr></thead>
    <tbody>
      <tr><td>실효 선 두께 (24px)</td><td class="num">2.0px</td><td class="num">1.9px (2.8 x 0.68)</td></tr>
      <tr><td>그림 영역</td><td class="num">20 x 20</td><td class="num">약 13.6 x 13.6 (칩 안)</td></tr>
      <tr><td>프로토타입 버튼과 겹침</td><td>테두리 버튼 안에 그대로 들어감</td><td>버튼 테두리 + 칩 테두리 = 이중 틀</td></tr>
      <tr><td>잉크 칩과 혼동</td><td>낮음 (선만)</td><td>높음 (둥근 채움 사각 = 방울 칩 모양)</td></tr>
      <tr><td>촉감 장난감 인상</td><td>보통 (굵은 선, 둥근 끝)</td><td>강함 (누르는 단추 느낌)</td></tr>
    </tbody>
  </table></div>
  <p class="note">권장 사유: 판의 방울 칩도 둥근 채움 사각이라 B안은 버튼과 칩을 헷갈리게 함. A안은 칩과 모양 언어가 갈려 판 읽기를 방해하지 않음.</p>
</main>
<script>
(function () {
  'use strict';
  var ICONS = ${data};
  var style = 'a';
  var grid = document.getElementById('grid');
  grid.innerHTML = ICONS.map(function (ic) {
    return '<div class="cell"><div class="pair"><div class="big"><svg class="ic" width="48" height="48" role="img" aria-label="' + ic.ko + ' 48px"><use data-i="' + ic.id + '"/></svg>' +
      '<svg class="gridov" width="48" height="48" aria-hidden="true"><use href="#grid24"/></svg></div>' +
      '<svg class="ic" width="24" height="24" role="img" aria-label="' + ic.ko + ' 24px"><use data-i="' + ic.id + '"/></svg></div>' +
      '<b>' + ic.ko + '</b><small>' + ic.fn + '</small><small>위치: ' + ic.where + '</small></div>';
  }).join('');
  function apply() {
    [].forEach.call(document.querySelectorAll('use[data-i]'), function (u) { u.setAttribute('href', '#' + style + '-' + u.getAttribute('data-i')); });
    [].forEach.call(document.querySelectorAll('[data-style]'), function (b) { b.setAttribute('aria-pressed', String(b.dataset.style === style)); });
  }
  [].forEach.call(document.querySelectorAll('[data-style]'), function (b) { b.addEventListener('click', function () { style = b.dataset.style; apply(); }); });
  document.getElementById('gridtog').addEventListener('click', function () {
    var on = this.getAttribute('aria-pressed') !== 'true'; this.setAttribute('aria-pressed', String(on)); grid.classList.toggle('showgrid', on);
  });
  var snd = document.getElementById('snd');
  snd.addEventListener('click', function () {
    var on = snd.getAttribute('aria-pressed') !== 'true';
    snd.setAttribute('aria-pressed', String(on)); snd.setAttribute('aria-label', on ? '소리 끄기' : '소리 켜기');
    snd.querySelector('use').setAttribute('data-i', on ? 'sound-on' : 'sound-off'); apply();
  });
  apply();
})();
</script>
</body>
</html>
`;
fs.writeFileSync(path.join(OUT,'icons.html'),html);console.log('ok');
