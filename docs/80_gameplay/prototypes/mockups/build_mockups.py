# -*- coding: utf-8 -*-
"""판정용 화면 시안 5종 생성기 (표준 라이브러리만 사용, 외부 요청 없음).
실행: python build_mockups.py  → 같은 폴더에 HTML 5개를 덮어씀
공통 토큰(색·기호·판 그리기)을 한 곳에 두고 각 파일에 그대로 넣어 단일 파일로 만든다.
"""
import io, os

HERE = os.path.dirname(os.path.abspath(__file__))

COMMON_CSS = r"""
:root{--paper:#F6F7F3;--board:#FBFBF8;--ink:#1B1E28;--mute:#5A5F6B;--frame:#E6E8E1}
*{box-sizing:border-box}
html,body{margin:0}
body{background:var(--paper);color:var(--ink);font:16px/1.5 system-ui,-apple-system,"Segoe UI","Malgun Gothic","Apple SD Gothic Neo",sans-serif}
.wrap{width:100%;max-width:400px;margin:0 auto;padding:12px 16px}
.top{display:flex;align-items:flex-start;justify-content:space-between;gap:12px;margin-bottom:12px}
.target{width:min(190px,58vw);flex:none;padding:5px;background:var(--frame);border-radius:6px}
.side{display:flex;flex-direction:column;align-items:flex-end;gap:10px;padding-top:4px}
.spare{display:flex;gap:6px}
.pip{width:18px;height:18px;border-radius:50%;background:var(--ink);border:2px solid var(--ink)}
.pip.off{background:transparent;border-style:dashed;border-color:var(--mute)}
.mine{width:100%}
.chips{display:flex;justify-content:space-between;gap:6px;margin-top:12px}
.chip{width:48px;height:48px;padding:0;border:0;background:none;flex:none;position:relative}
.chip svg{display:block;width:48px;height:48px}
"""

COMMON_JS = r"""
/* 공통 토큰: 색 6종 + 혼합 판용 K, 기호색, 흑백 인쇄 회색(상대 휘도 보존값) */
const PAL={R:'#D62839',B:'#17408A',Y:'#FBE066',G:'#4FBF7F',P:'#C48AE0',O:'#EE7B1E',K:'#2A2D34'};
const SYMCOL={R:'#FFFFFF',B:'#FFFFFF',Y:'#1B1E28',G:'#1B1E28',P:'#1B1E28',O:'#1B1E28',K:'#FFFFFF'};
const GRAY={R:'#707070',B:'#434343',Y:'#E0E0E0',G:'#AAAAAA',P:'#A0A0A0',O:'#9A9A9A',K:'#2D2D2D'};
const NAME={R:'빨강',B:'파랑',Y:'노랑',G:'초록',P:'보라',O:'주황',K:'검정'};
const INK='#1B1E28',MUTE='#5A5F6B';
/* 기호: 24 단위 상자 안의 경로. f=채움, s=선(굵기) */
const SYM={
 R:{d:'M12 3L21 12L12 21L3 12Z',f:1,label:'마름모'},
 B:{d:'M3 9c3-4 6-4 9 0s6 4 9 0M3 17c3-4 6-4 9 0s6 4 9 0',s:3,label:'물결 두 줄'},
 Y:{d:'M9 3h6v18h-6Z',f:1,label:'세로 막대'},
 G:{d:'M3 7h18a9 9 0 0 1-18 0Z',f:1,label:'아래 반원'},
 P:{d:'M3.8 7a3.2 3.2 0 1 0 6.4 0a3.2 3.2 0 1 0-6.4 0ZM13.8 7a3.2 3.2 0 1 0 6.4 0a3.2 3.2 0 1 0-6.4 0ZM3.8 17a3.2 3.2 0 1 0 6.4 0a3.2 3.2 0 1 0-6.4 0ZM13.8 17a3.2 3.2 0 1 0 6.4 0a3.2 3.2 0 1 0-6.4 0Z',f:1,label:'점 네 개'},
 O:{d:'M4 6h14v14',s:4,label:'꺾쇠'},
 K:{d:'M4 4h16v16h-16Z',f:1,label:'채운 네모'},
 x:{d:'M5 5L19 19M19 5L5 19',s:3,label:'불일치 ×'},
 o:{d:'M4 12a8 8 0 1 0 16 0a8 8 0 1 0-16 0Z',s:3,label:'불일치 ○'},
 t:{d:'M12 4L21 20H3Z',s:3,label:'불일치 △'}
};
function symSVG(k,cx,cy,size,color){
 const m=SYM[k],sc=size/24;
 const paint=m.f?`fill="${color}"`:`fill="none" stroke="${color}" stroke-width="${m.s}" stroke-linecap="round" stroke-linejoin="round"`;
 return `<path transform="translate(${(cx-size/2).toFixed(2)} ${(cy-size/2).toFixed(2)}) scale(${sc.toFixed(4)})" d="${m.d}" ${paint}/>`;
}
/* 덧칠 규칙: 방울 칸 + 상하좌우 1칸, 나중 방울이 덮음. drops=[색,행,열] (1부터) */
const CROSS=[[0,0],[-1,0],[1,0],[0,-1],[0,1]];
function sim(n,drops){
 const g=Array.from({length:n},()=>Array(n).fill('.'));
 for(const [c,r,q] of drops)for(const [dr,dc] of CROSS){const a=r-1+dr,b=q-1+dc;if(a>=0&&a<n&&b>=0&&b<n)g[a][b]=c;}
 return g;
}
function rows(g){return g.map(r=>r.join(' '));}
/* 판 그리기: 칸 단위 평면 색 + 기호. style merge=면 병합형, tile=타일 분리형 */
function boardSVG(g,o){
 o=o||{};const n=g.length,C=40,W=n*C,tile=o.style==='tile',sr=o.sym||0.5;
 let s=`<svg viewBox="0 0 ${W} ${W}" width="100%" style="display:block" aria-hidden="true">`;
 s+=`<rect width="${W}" height="${W}" fill="#FBFBF8"/>`;
 for(let r=0;r<n;r++)for(let c=0;c<n;c++){
  const v=g[r][c],x=c*C,y=r*C;
  if(v==='.'){if(tile)s+=`<rect x="${x+2}" y="${y+2}" width="${C-4}" height="${C-4}" rx="6" fill="#EEF0EA"/>`;continue;}
  if(v==='?'){s+=`<rect x="${x}" y="${y}" width="${C}" height="${C}" fill="#E3E5DE"/><text x="${x+C/2}" y="${y+C/2+7}" text-anchor="middle" font-size="20" font-weight="700" fill="${MUTE}">?</text>`;continue;}
  const fill=o.gray?GRAY[v]:PAL[v];
  if(tile)s+=`<rect x="${x+2}" y="${y+2}" width="${C-4}" height="${C-4}" rx="6" fill="${fill}"/>`;
  else s+=`<rect x="${x}" y="${y}" width="${C}" height="${C}" fill="${fill}"/>`;
  s+=symSVG(v,x+C/2,y+C/2,C*sr,SYMCOL[v]);
  if(o.clue)s+=`<rect x="${x+2}" y="${y+2}" width="${C-4}" height="${C-4}" fill="none" stroke="${INK}" stroke-width="3"/>`;
 }
 if(!tile)for(let i=1;i<n;i++)s+=`<path d="M${i*C} 0V${W}M0 ${i*C}H${W}" stroke="${INK}" stroke-opacity=".28" stroke-width="1"/>`;
 for(const m of (o.marks||[])){
  const x=(m.c-1)*C,y=(m.r-1)*C;
  s+=`<rect x="${x+2}" y="${y+2}" width="${C-4}" height="${C-4}" fill="none" stroke="${INK}" stroke-width="3"/>`;
  s+=`<rect x="${x+C-21}" y="${y+3}" width="18" height="18" rx="4" fill="#FFFFFF" stroke="${INK}" stroke-width="1.5"/>`;
  s+=symSVG(m.m,x+C-12,y+12,13,INK);
 }
 for(const t of (o.tags||[])){
  const x=(t.c-1)*C+10,y=(t.r-1)*C+10;
  if(t.frame)s+=`<rect x="${(t.c-1)*C+2}" y="${(t.r-1)*C+2}" width="${C-4}" height="${C-4}" fill="none" stroke="${INK}" stroke-width="3" stroke-dasharray="5 3"/>`;
  s+=`<circle cx="${x}" cy="${y}" r="8" fill="${t.hl?INK:'#FFFFFF'}" stroke="${INK}" stroke-width="1.5"/>`;
  s+=`<text x="${x}" y="${y+4}" text-anchor="middle" font-size="11" font-weight="700" fill="${t.hl?'#FFFFFF':INK}">${t.i}</text>`;
 }
 s+=`<rect x="1" y="1" width="${W-2}" height="${W-2}" fill="none" stroke="${INK}" stroke-width="2"/></svg>`;
 return s;
}
/* 색 칩: 색당 1개. used=놓은 순번(0 이면 남은 칩). shape drop=물방울꼴, tile=둥근 네모 */
function chipSVG(k,used,shape){
 const d=shape==='tile'?'M12 5h24a7 7 0 0 1 7 7v24a7 7 0 0 1-7 7h-24a7 7 0 0 1-7-7v-24a7 7 0 0 1 7-7Z':'M24 3C24 3 8 19 8 29a16 16 0 0 0 32 0C40 19 24 3 24 3Z';
 const cy=shape==='tile'?24:29;
 let s=`<svg viewBox="0 0 48 48" aria-hidden="true">`;
 if(used){
  s+=`<path d="${d}" fill="none" stroke="${MUTE}" stroke-width="1.5" stroke-dasharray="4 3"/>`;
  s+=symSVG(k,24,cy,19,MUTE);
  s+=`<circle cx="38" cy="10" r="9" fill="#FFFFFF" stroke="${INK}" stroke-width="1.5"/><text x="38" y="14.5" text-anchor="middle" font-size="13" font-weight="700" fill="${INK}">${used}</text>`;
 }else{
  s+=`<path d="${d}" fill="${PAL[k]}" stroke="${INK}" stroke-width="1.5"/>`;
  s+=symSVG(k,24,cy,19,SYMCOL[k]);
 }
 return s+'</svg>';
}
function chipsHTML(keys,order,shape){
 return keys.map(k=>{const u=order.indexOf(k)+1;
  return `<button class="chip" type="button" aria-label="${NAME[k]} 칩${u?' 사용함 '+u+'번째':''}"${u?' aria-disabled="true"':''}>${chipSVG(k,u,shape)}</button>`;}).join('');
}
function pipsHTML(total,left){let s='';for(let i=0;i<total;i++)s+=`<span class="pip${i<left?'':' off'}"></span>`;return s;}
const EXAMPLE=[['O',3,1],['R',3,3],['Y',4,3],['P',5,4],['B',3,4],['G',2,3]];
const EXAMPLE_ROWS=['. . G . . .','O G G G . .','O R G B B .','O Y Y B . .','. . P P P .','. . . P . .'];
"""

HEAD = r"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>__TITLE__</title>
<!--
__NOTE__
-->
<style>__CSS__</style>
</head>
<body>
"""

# ---------------------------------------------------------------- E4a
E4A_NOTE = """목적: 실험 E4a 판정용 정지 화면 1장 (5초 제시 뒤 문 6 질문). 디자인 확정안 아님
변형 수: 2 (기본 = A 면 병합형·물방울꼴 칩 = 판정에 쓰는 장 / 주소 끝에 ?v=b = B 타일 분리형·둥근 네모 칩 = 비교용)
사용 토큰: --paper --board --ink --mute --frame, 색 6종(R B Y G P O), 기호 6종
상태: 6x6 예시 판, 방울 3개(O, R, Y)를 정답 순서로 놓은 진행 중, 여분 3 중 2 남음
화면에 게임 이름·설명 글 없음"""
E4A_BODY = r"""<main class="wrap">
 <div class="top">
  <div class="target" id="target" role="img" aria-label="목표판"></div>
  <div class="side"><div class="spare" id="spare" role="img" aria-label="여분 3 가운데 2 남음"></div></div>
 </div>
 <div class="mine" id="mine" role="img" aria-label="내 판"></div>
 <div class="chips" id="chips"></div>
</main>
<script>
__JS__
const VAR=/[?&]v=b/.test(location.search)?'tile':'merge';
const shape=VAR==='tile'?'tile':'drop';
const target=sim(6,EXAMPLE),placed=EXAMPLE.slice(0,3),mine=sim(6,placed);
document.getElementById('target').innerHTML=boardSVG(target,{sym:0.74,style:VAR});
document.getElementById('mine').innerHTML=boardSVG(mine,{sym:0.42,style:VAR,tags:placed.map((d,i)=>({r:d[1],c:d[2],i:i+1}))});
document.getElementById('chips').innerHTML=chipsHTML(['R','B','Y','G','P','O'],placed.map(d=>d[0]),shape);
document.getElementById('spare').innerHTML=pipsHTML(3,2);
window.__check={variant:VAR,targetMatchesDoc:rows(target).join('/')===EXAMPLE_ROWS.join('/'),mine:rows(mine)};
</script>
</body>
</html>
"""

# ---------------------------------------------------------------- mismatch
MIS_NOTE = """목적: 판정 뒤 불일치 표시 견본 (정지 화면 1장). 디자인 확정안 아님
변형 수: 1
사용 토큰: 공통 색 6종·기호 6종 + 불일치 기호 3종(× ○ △)
상태: 6x6 예시 판에서 O → R(3,2) → Y → P → B → G 로 놓은 경우. 다른 칸 (3,1) = △, 갈린 지점 2번째
출처: 03_recommended-concept.md 3.1 '4장 예시 판 적용 예' 1행"""
MIS_CSS = r"""
.msg{margin:10px 0 0;padding:8px 12px;border:2px solid var(--ink);border-radius:8px;background:#FFFFFF;font-size:17px;font-weight:700;text-align:center}
.legend{list-style:none;margin:10px 0 0;padding:0;font-size:14px;line-height:1.4}
.legend li{display:flex;align-items:center;gap:8px;padding:2px 0}
.legend svg{width:26px;height:26px;flex:none}
.legend li.on{font-weight:700}
.legend li.offrow{color:var(--mute)}
"""
MIS_BODY = r"""<main class="wrap">
 <div class="top">
  <div class="target" id="target" role="img" aria-label="목표판"></div>
  <div class="side"><div class="spare" id="spare" role="img" aria-label="여분 3 가운데 3 남음"></div></div>
 </div>
 <div class="mine" id="mine" role="img" aria-label="내 판. 3행 1열에 세모 표시"></div>
 <p class="msg" id="msg"></p>
 <ul class="legend" id="legend"></ul>
 <div class="chips" id="chips"></div>
</main>
<script>
__JS__
const myDrops=[['O',3,1],['R',3,2],['Y',4,3],['P',5,4],['B',3,4],['G',2,3]];
const target=sim(6,EXAMPLE),mine=sim(6,myDrops),marks=[];
for(let r=0;r<6;r++)for(let c=0;c<6;c++){const a=mine[r][c],b=target[r][c];
 if(a===b)continue;marks.push({r:r+1,c:c+1,m:a!=='.'&&b==='.'?'x':a==='.'?'o':'t',mine:a,target:b});}
/* 갈린 지점: 다른 칸마다 내 판 색(빈칸이면 목표판 색)의 방울 가운데 가장 먼저 놓은 순번 */
const order=myDrops.map(d=>d[0]);
const fork=Math.min(...marks.map(m=>order.indexOf(m.mine!=='.'?m.mine:m.target)+1));
document.getElementById('target').innerHTML=boardSVG(target,{sym:0.74});
document.getElementById('mine').innerHTML=boardSVG(mine,{sym:0.42,marks,tags:myDrops.map((d,i)=>({r:d[1],c:d[2],i:i+1,hl:i+1===fork}))});
document.getElementById('msg').textContent=fork+'번째 방울부터 달라짐';
const used=new Set(marks.map(m=>m.m));
document.getElementById('legend').innerHTML=[['x','×','물들면 안 되는 칸'],['o','○','물들어야 하는 칸'],['t','△','다른 색이 위에 있어야 하는 칸']]
 .map(([k,ch,txt])=>`<li class="${used.has(k)?'on':'offrow'}"><svg viewBox="0 0 24 24" aria-hidden="true">${symSVG(k,12,12,22,used.has(k)?INK:MUTE)}</svg><span>${txt}${used.has(k)?' (이번 판 '+marks.filter(m=>m.m===k).length+'칸)':''}</span></li>`).join('');
document.getElementById('chips').innerHTML=chipsHTML(['R','B','Y','G','P','O'],order,'drop');
document.getElementById('spare').innerHTML=pipsHTML(3,3);
window.__check={marks:marks.map(m=>`(${m.r},${m.c})${m.m}`),fork,mine:rows(mine)};
</script>
</body>
</html>
"""

# ---------------------------------------------------------------- E4v
E4V_NOTE = """목적: 실험 E4v 판정용 V7(단서 편지) 정지 화면 1장 (5초 제시 뒤 문 6 질문). 디자인 확정안 아님
변형 수: 1
사용 토큰: 공통 색 R B Y + 혼합색 P O G K, 기호 7종
상태: 5x5, 단서 5칸만 색(굵은 테두리), 나머지 '?', 칩 3개 미사용, 혼합표 4줄
출처: members/02_inkgrid-variants.md 4.7 예시 판과 2.1 혼합 표기
화면에 게임 이름·설명 글 없음"""
E4V_CSS = r"""
.mix{display:grid;grid-template-columns:1fr 1fr;gap:6px 10px;margin-top:12px;padding:8px;background:var(--frame);border-radius:6px}
.mix .row{display:flex;align-items:center;gap:3px;font-size:16px;font-weight:700}
.mix svg{width:36px;height:36px;flex:none;display:block}
.mix .wide{grid-column:1 / -1}
.chips.three{justify-content:center;gap:20px}
"""
E4V_BODY = r"""<main class="wrap">
 <div class="mine" id="board" role="img" aria-label="5행 5열 판. 단서 5칸만 색이 보이고 나머지는 물음표"></div>
 <div class="chips three" id="chips"></div>
 <div class="mix" id="mix" role="img" aria-label="혼합표"></div>
</main>
<script>
__JS__
const CLUE=['? R ? ? ?','? ? ? ? ?','? R G ? ?','? ? ? Y ?','? ? Y ? ?'].map(r=>r.split(' '));
document.getElementById('board').innerHTML=boardSVG(CLUE,{sym:0.46,clue:1});
document.getElementById('chips').innerHTML=chipsHTML(['R','B','Y'],[],'drop');
function sw(k){return `<svg viewBox="0 0 26 26" aria-hidden="true"><rect x="1" y="1" width="24" height="24" rx="4" fill="${PAL[k]}" stroke="${INK}" stroke-width="1.5"/>${symSVG(k,13,13,18,SYMCOL[k])}</svg>`;}
const MIX=[['R','B','P'],['R','Y','O'],['B','Y','G'],['R','B','Y','K']];
document.getElementById('mix').innerHTML=MIX.map(m=>{const out=m[m.length-1],ins=m.slice(0,-1);
 return `<div class="row${ins.length>2?' wide':''}">${ins.map(sw).join('<span>+</span>')}<span>=</span>${sw(out)}</div>`;}).join('');
/* 검산: 4.7 의 풀이 배치 R(2,2) B(2,3) Y(4,3) 를 집합 혼합으로 펼쳐 단서 칸과 대조 */
const sets=Array.from({length:5},()=>Array.from({length:5},()=>new Set()));
for(const [c,r,q] of [['R',2,2],['B',2,3],['Y',4,3]])for(const [dr,dc] of CROSS){const a=r-1+dr,b=q-1+dc;if(a>=0&&a<5&&b>=0&&b<5)sets[a][b].add(c);}
const MIXMAP={'':'.',R:'R',B:'B',Y:'Y',BR:'P',RY:'O',BY:'G',BRY:'K'};
const full=sets.map(r=>r.map(s=>MIXMAP[[...s].sort().join('')]));
let ok=true;CLUE.forEach((r,i)=>r.forEach((v,j)=>{if(v!=='?'&&v!==full[i][j])ok=false;}));
window.__check={clueMatchesSolution:ok,full:rows(full)};
</script>
</body>
</html>
"""

# ---------------------------------------------------------------- E4b
E4B_NOTE = """목적: 실험 E4b 판정용 10초 움직임 화면 (자동 재생 1회 뒤 문 6 질문). 디자인 확정안 아님
미학 방향: 방울이 떨어진 자리에서 시드 고정 원 묶음이 십자 팔을 따라 자라며 앞 색을 덮고, 방울마다 칸 단위 평면 색으로 정착
변형 수: 1 (움직임 줄이기 설정이면 전환 없이 1.5초마다 다음 정지 상태로 바뀜 + 이전·다음 버튼)
파라미터: 시드 20261205 (주소 끝 ?seed=숫자 로 교체), 방울당 1.5초 x 6 + 정착 유지 1초 = 10초, 번짐 넘침 한도 0.10칸
사용 토큰: 공통 색 6종·기호 6종
원칙: 번짐은 전환 구간에만 그림. 정착한 칸은 칸 경계 안의 평면 색 (V6 대응)
주소 끝 ?rm=1 = 움직임 줄이기 화면을 강제로 확인
화면에 게임 이름·설명 글 없음"""
E4B_CSS = r"""
#cv{display:block;width:100%;aspect-ratio:1/1;background:var(--board)}
.bar{height:6px;margin-top:8px;background:var(--frame);border-radius:3px;overflow:hidden}
.bar i{display:block;height:100%;width:0;background:var(--ink)}
.ctl{display:flex;gap:8px;margin-top:12px;align-items:center}
.ctl button{min-height:44px;min-width:44px;padding:0 16px;font:inherit;font-weight:700;color:var(--ink);background:#FFFFFF;border:2px solid var(--ink);border-radius:8px}
.ctl button:disabled{color:var(--mute);border-color:var(--mute)}
.ctl output{margin-left:auto;font-weight:700;font-variant-numeric:tabular-nums}
[hidden]{display:none!important}
"""
E4B_BODY = r"""<main class="wrap">
 <canvas id="cv" role="img" aria-label="방울 6개가 차례로 떨어져 십자로 번지고 앞 색을 덮는 10초 화면"></canvas>
 <div class="bar" aria-hidden="true"><i id="bar"></i></div>
 <div class="chips" id="chips"></div>
 <div class="ctl">
  <button type="button" id="replay">다시 재생</button>
  <button type="button" id="prev" hidden>이전</button>
  <button type="button" id="next" hidden>다음</button>
  <output id="out" aria-live="polite"></output>
 </div>
</main>
<script>
__JS__
function mulberry32(a){return function(){a|=0;a=(a+0x6D2B79F5)|0;let t=Math.imul(a^(a>>>15),1|a);t=(t+Math.imul(t^(t>>>7),61|t))^t;return((t^(t>>>14))>>>0)/4294967296;};}
const P={seed:20261205,n:6,step:1.5,total:10,bleed:0.10,fall:0.2,spread:0.75};
const qs=/[?&]seed=(\d+)/.exec(location.search);if(qs)P.seed=+qs[1];
const RM=matchMedia('(prefers-reduced-motion: reduce)').matches||/[?&]rm=1/.test(location.search);
const DROPS=EXAMPLE,K=DROPS.length,N=P.n;
const rnd=mulberry32(P.seed);
/* 방울마다 원 묶음을 미리 뽑아 둠 (칸 단위 좌표). d=중심에서의 거리 → 번짐 진행에 따라 차례로 나타남 */
const BLOBS=DROPS.map(()=>{const a=[];
 for(let i=0;i<7;i++)a.push({x:(rnd()-.5)*.3,y:(rnd()-.5)*.3,d:0,r:.36+rnd()*.12});
 for(const [dx,dy] of [[0,-1],[0,1],[-1,0],[1,0]])for(let i=0;i<16;i++){const d=.15+rnd()*1.2,j=(rnd()-.5)*.24;
  a.push({x:dx*d+(dx?0:j),y:dy*d+(dy?0:j),d,r:.26+rnd()*.14});}
 return a;});
const STATES=[];for(let k=0;k<=K;k++)STATES.push(sim(N,DROPS.slice(0,k)));
const cv=document.getElementById('cv'),ctx=cv.getContext('2d');
const layer=document.createElement('canvas'),lx=layer.getContext('2d');
let S=0,cell=0;
function resize(){const css=cv.clientWidth||328,d=Math.min(2,window.devicePixelRatio||1);const px=Math.round(css*d);
 if(px===S)return;cv.width=cv.height=layer.width=layer.height=px;S=px;cell=S/N;}
const PATHS={};for(const k in SYM)PATHS[k]=new Path2D(SYM[k].d);
function drawSym(c,k,cx,cy,size,color){const m=SYM[k];c.save();c.translate(cx-size/2,cy-size/2);c.scale(size/24,size/24);
 if(m.f){c.fillStyle=color;c.fill(PATHS[k]);}else{c.strokeStyle=color;c.lineWidth=m.s;c.lineCap='round';c.lineJoin='round';c.stroke(PATHS[k]);}c.restore();}
function shade(hex,f){const v=parseInt(hex.slice(1),16),r=v>>16,g=(v>>8)&255,b=v&255;return `rgb(${Math.round(r*f)},${Math.round(g*f)},${Math.round(b*f)})`;}
function flatCell(r,c,v,alpha){if(v==='.')return;ctx.save();ctx.globalAlpha=alpha;ctx.fillStyle=PAL[v];
 ctx.fillRect(Math.round(c*cell),Math.round(r*cell),Math.round((c+1)*cell)-Math.round(c*cell),Math.round((r+1)*cell)-Math.round(r*cell));
 drawSym(ctx,v,(c+.5)*cell,(r+.5)*cell,cell*.42,SYMCOL[v]);ctx.restore();}
function flatGrid(g){for(let r=0;r<N;r++)for(let c=0;c<N;c++)flatCell(r,c,g[r][c],1);}
function gridLines(){ctx.save();ctx.strokeStyle='rgba(27,30,40,.28)';ctx.lineWidth=Math.max(1,S/328);ctx.beginPath();
 for(let i=1;i<N;i++){const p=Math.round(i*cell)+.5;ctx.moveTo(p,0);ctx.lineTo(p,S);ctx.moveTo(0,p);ctx.lineTo(S,p);}ctx.stroke();
 ctx.strokeStyle=INK;ctx.lineWidth=Math.max(2,S/164);ctx.strokeRect(ctx.lineWidth/2,ctx.lineWidth/2,S-ctx.lineWidth,S-ctx.lineWidth);ctx.restore();}
function crossCells(k){const [,r,q]=DROPS[k],a=[];for(const [dr,dc] of CROSS){const y=r-1+dr,x=q-1+dc;if(y>=0&&y<N&&x>=0&&x<N)a.push([y,x]);}return a;}
function blob(k,p){const [col,r,q]=DROPS[k],cx=(q-.5)*cell,cy=(r-.5)*cell,reach=p*1.45,b=P.bleed*cell;
 lx.setTransform(1,0,0,1,0,0);lx.clearRect(0,0,S,S);lx.save();lx.beginPath();
 for(const [y,x] of crossCells(k))lx.rect(x*cell-b,y*cell-b,cell+2*b,cell+2*b);lx.clip();
 for(const pass of [0,1]){lx.fillStyle=pass?PAL[col]:shade(PAL[col],.72);lx.beginPath();
  for(const o of BLOBS[k]){if(o.d>reach)continue;const g=Math.min(1,(reach-o.d)/.3),rad=(o.r*g+(pass?0:.035))*cell;
   const X=cx+o.x*cell,Y=cy+o.y*cell;lx.moveTo(X+rad,Y);lx.arc(X,Y,rad,0,6.2832);}
  lx.fill();}
 lx.restore();}
const ease=t=>1-Math.pow(1-t,3);
function render(t,still){resize();t=Math.max(0,Math.min(P.total,t));
 const k=Math.min(K,Math.floor(t/P.step)),u=k<K?(t-k*P.step)/P.step:1;
 ctx.setTransform(1,0,0,1,0,0);ctx.globalAlpha=1;ctx.fillStyle='#FBFBF8';ctx.fillRect(0,0,S,S);
 flatGrid(STATES[k]);
 let phase='정착';
 if(k<K&&!still){const [col,r,q]=DROPS[k],cx=(q-.5)*cell,cy=(r-.5)*cell;
  if(u<P.fall){phase='낙하';const f=u/P.fall,rad=cell*(.5-.3*f),off=-cell*1.3*(1-f)*(1-f);
   ctx.save();ctx.globalAlpha=.35+.6*f;ctx.fillStyle=PAL[col];ctx.strokeStyle=INK;ctx.lineWidth=Math.max(1,S/328);
   ctx.beginPath();ctx.arc(cx,cy+off,rad,0,6.2832);ctx.fill();ctx.stroke();ctx.restore();}
  else if(u<P.spread){phase='번짐';blob(k,ease((u-P.fall)/(P.spread-P.fall)));ctx.drawImage(layer,0,0);}
  else{phase='정착 중';const s=(u-P.spread)/(1-P.spread);blob(k,1);ctx.save();ctx.globalAlpha=1-s;ctx.drawImage(layer,0,0);ctx.restore();
   for(const [y,x] of crossCells(k))flatCell(y,x,DROPS[k][0],s);}
 }
 gridLines();
 const done=!still&&k<K&&u>=P.fall?k+1:k;
 if(done!==render.done){render.done=done;document.getElementById('chips').innerHTML=chipsHTML(['R','B','Y','G','P','O'],DROPS.slice(0,done).map(d=>d[0]),'drop');}
 document.getElementById('bar').style.width=(t/P.total*100).toFixed(1)+'%';
 document.getElementById('out').textContent=RM?`${k} / ${K}`:`${t.toFixed(1)} / ${P.total}초`;
 return {t,k,phase};}
let raf=0,t0=0,stepK=K;
function frame(now){const t=(now-t0)/1000;render(t);if(t<P.total)raf=requestAnimationFrame(frame);else raf=0;}
let tick=0;
function play(){cancelAnimationFrame(raf);clearInterval(tick);if(RM){stepK=0;showStep();/* 움직임 줄이기: 전환 없이 1.5초마다 다음 정지 상태로 바꿈 */tick=setInterval(()=>{if(stepK>=K){clearInterval(tick);return;}stepK++;showStep();},P.step*1000);return;}t0=performance.now();raf=requestAnimationFrame(frame);}
function showStep(){render(stepK*P.step,true);document.getElementById('prev').disabled=stepK<=0;document.getElementById('next').disabled=stepK>=K;}
document.getElementById('replay').addEventListener('click',play);
document.getElementById('prev').addEventListener('click',()=>{clearInterval(tick);stepK=Math.max(0,stepK-1);showStep();});
document.getElementById('next').addEventListener('click',()=>{clearInterval(tick);stepK=Math.min(K,stepK+1);showStep();});
window.addEventListener('resize',()=>{if(!raf)render(RM?stepK*P.step:P.total,RM);});
if(RM){document.getElementById('prev').hidden=false;document.getElementById('next').hidden=false;document.getElementById('replay').textContent='처음부터';play();}
else{render(0);play();}
/* 확인용: 임의 시각의 화면을 그리고, 정착 화면이 칸 단위 평면 색인지 화소로 검사 */
window.__mock={P,RM,renderAt:t=>{cancelAnimationFrame(raf);raf=0;return render(t);},
 flatCheck:()=>{cancelAnimationFrame(raf);raf=0;render(P.total);const g=STATES[K];let bad=0,n=0;
  const hx=h=>[parseInt(h.slice(1,3),16),parseInt(h.slice(3,5),16),parseInt(h.slice(5,7),16)];
  for(let r=0;r<N;r++)for(let c=0;c<N;c++)for(const [fx,fy] of [[.1,.1],[.9,.1],[.1,.9],[.9,.9]]){
   const d=ctx.getImageData(Math.floor((c+fx)*cell),Math.floor((r+fy)*cell),1,1).data,e=hx(g[r][c]==='.'?'#FBFBF8':PAL[g[r][c]]);
   n++;if(Math.abs(d[0]-e[0])+Math.abs(d[1]-e[1])+Math.abs(d[2]-e[2])>6)bad++;}
  return {samples:n,mismatch:bad,final:rows(g),matchesDoc:rows(g).join('/')===EXAMPLE_ROWS.join('/')};}};
</script>
</body>
</html>
"""

# ---------------------------------------------------------------- E11
E11_NOTE = """목적: 실험 E11 (6색 기호 변별) 인쇄용 장 + 진행자용 표시본·정답표 + 기호 근거 + 색각 모의 견본
변형 수: 1
사용 토큰: 공통 색 6종·기호 6종, 흑백 회색 6종(상대 휘도 보존값), 불일치 기호 3종
판: docs/10_idea/tools/experiment_boards_output.txt 의 'E1 가 묶음 (수·목 사양) 판 #1'
계산: 12px 겹침 비율과 색각 모의 변환은 이 파일 안의 스크립트가 열 때마다 다시 계산
색각 모의 행렬: Machado·Oliveira·Fernandes(2009) 심도 1.0 값을 기억으로 옮김. 원문 대조 없음"""
E11_CSS = r"""
.wrap{max-width:720px}
h1{font-size:20px;margin:0 0 4px}
h2{font-size:17px;margin:28px 0 8px;padding-top:12px;border-top:2px solid var(--ink)}
p,li{font-size:14px;margin:4px 0}
ul{padding-left:18px;margin:4px 0}
.sheet{max-width:520px}
.legend6{display:grid;grid-template-columns:repeat(3,1fr);gap:8px;max-width:520px}
.legend6 div{display:flex;align-items:center;gap:8px;font-weight:700;font-size:16px}
.legend6 svg{width:40px;height:40px;flex:none}
table{border-collapse:collapse;width:100%;table-layout:fixed;font-size:12px;line-height:1.35;word-break:keep-all;overflow-wrap:anywhere}
th,td{border:1px solid #9A9FA8;padding:3px 2px;text-align:center;vertical-align:middle}
th{background:var(--frame)}
td.l{text-align:left;padding-left:4px}
td svg{width:24px;height:24px;display:inline-block;vertical-align:middle}
.sw{height:26px}
.warn{font-weight:700}
.px12{display:flex;gap:10px;flex-wrap:wrap;align-items:flex-end}
.px12 figure{margin:0;text-align:center;font-size:12px}
.px12 canvas{display:block;margin:0 auto 2px;image-rendering:pixelated;border:1px solid #9A9FA8}
@media print{
 .noprint{display:none!important}
 body{background:#FFFFFF}
 *{-webkit-print-color-adjust:exact;print-color-adjust:exact}
 section{page-break-after:always;break-after:page}
 h2{border-top:0;margin-top:0}
}
"""
E11_BODY = r"""<main class="wrap">
 <h1>E11 6색 기호 변별 시트</h1>
 <p class="noprint">1~2장은 참가자에게, 3장은 진행자만 봄. 4~5장은 기호·색 근거 자료. 인쇄하면 장마다 쪽이 나뉨</p>

 <section>
  <h2>1. 참가자용: 기호와 색 이름</h2>
  <div class="legend6" id="legend"></div>
 </section>

 <section>
  <h2>2. 참가자용: 흑백 판</h2>
  <div class="sheet" id="sheet"></div>
 </section>

 <section>
  <h2>3. 진행자용: 짚을 6칸과 정답표</h2>
  <div class="sheet" id="guide"></div>
  <table id="answers" style="max-width:520px;margin-top:8px"></table>
  <ul>
   <li>1번부터 6번까지 순서대로 짚고 "이 칸은 무슨 색입니까?"라고 물음</li>
   <li>기록: 칸마다 들은 색 이름. 오답 칸 수를 셈</li>
  </ul>
 </section>

 <section>
  <h2>4. 기호 선택 근거</h2>
  <table id="why"></table>
  <p>12px 로 그렸을 때의 겹침 비율 (두 기호가 함께 칠한 화소 ÷ 둘 중 하나라도 칠한 화소, 0 = 전혀 안 겹침, 1 = 같은 모양)</p>
  <div class="px12" id="px12"></div>
  <table id="iou" style="margin-top:8px"></table>
  <p id="iousum"></p>
 </section>

 <section>
  <h2>5. 색각 유형별 모의 견본</h2>
  <table id="cvd"></table>
  <table id="contrast" style="margin-top:8px"></table>
  <p id="cvdsum"></p>
  <ul>
   <li>변환식: sRGB → 선형 RGB → 유형별 3×3 행렬 → sRGB. 거리 = CIELAB(D65) 의 CIE76 색차</li>
   <li>흑백 = 상대 휘도만 남긴 회색. 모의 값이며 사람 변별은 E11 로 확인</li>
  </ul>
 </section>
</main>
<script>
__JS__
const KEYS=['R','B','Y','G','P','O'];
const BOARD=['B . . R . .','B B R R R .','B . . R . .','. . P P P .','. . O P . Y','. O G G Y Y'].map(r=>r.split(' '));
const ANSWER=[['O',6,3],['B',2,1],['G',6,4],['P',4,4],['R',2,4],['Y',6,6]];
const POINTS=[{r:5,c:6},{r:2,c:2},{r:6,c:3},{r:4,c:3},{r:2,c:5},{r:6,c:2}].map((p,i)=>({...p,i:i+1,frame:1}));
const icon=(k,col)=>`<svg viewBox="0 0 24 24" aria-hidden="true">${symSVG(k,12,12,22,col||INK)}</svg>`;
document.getElementById('legend').innerHTML=KEYS.map(k=>`<div><svg viewBox="0 0 40 40" aria-hidden="true"><rect x="1" y="1" width="38" height="38" fill="${PAL[k]}" stroke="${INK}" stroke-width="1.5"/>${symSVG(k,20,20,22,SYMCOL[k])}</svg>${NAME[k]}</div>`).join('');
document.getElementById('sheet').innerHTML=boardSVG(BOARD,{gray:1,sym:0.5});
document.getElementById('guide').innerHTML=boardSVG(BOARD,{gray:1,sym:0.5,tags:POINTS});
document.getElementById('answers').innerHTML='<tr><th>짚는 순서</th><th>칸 (행,열)</th><th>정답 색</th><th>기호</th><th>기호 이름</th></tr>'+
 POINTS.map(p=>{const k=BOARD[p.r-1][p.c-1];return `<tr><td>${p.i}</td><td>(${p.r},${p.c})</td><td>${NAME[k]}</td><td>${icon(k)}</td><td>${SYM[k].label}</td></tr>`;}).join('');

/* 4. 근거 표 */
const WHY={R:['채움','1','없음','꼭짓점 4개, 속이 참 → 선으로만 된 △·○ 와 다름'],
 B:['선','2','있음','굽은 선 2줄, 닫힌 도형 아님'],
 Y:['채움','1','없음','세로로 긴 덩어리 1개. × 와 달리 교차 없음'],
 G:['채움','1','있음','위가 평평하고 아래만 둥근 채운 반원. ○ 는 속이 빈 고리'],
 P:['채움','4','있음','떨어진 점 4개. 조각 수가 유일하게 4'],
 O:['선','1','없음','직각으로 한 번 꺾인 선. △ 와 달리 열려 있음']};
document.getElementById('why').innerHTML='<tr><th style="width:9%">색</th><th style="width:9%">기호</th><th style="width:16%">이름</th><th style="width:10%">채움·선</th><th style="width:9%">조각 수</th><th style="width:9%">곡선</th><th>불일치 기호(× ○ △)와의 차이</th></tr>'+
 KEYS.map(k=>`<tr><td>${NAME[k]}</td><td>${icon(k)}</td><td>${SYM[k].label}</td><td>${WHY[k][0]}</td><td>${WHY[k][1]}</td><td>${WHY[k][2]}</td><td class="l">${WHY[k][3]}</td></tr>`).join('');

/* 12px 래스터 겹침 비율 */
const ALL=[...KEYS,'x','o','t'];
function raster(k,px){const c=document.createElement('canvas');c.width=c.height=px;const x=c.getContext('2d'),m=SYM[k],p=new Path2D(m.d);
 x.scale(px/24,px/24);if(m.f){x.fillStyle='#000';x.fill(p);}else{x.strokeStyle='#000';x.lineWidth=m.s;x.lineCap='round';x.lineJoin='round';x.stroke(p);}
 const d=x.getImageData(0,0,px,px).data,b=[];for(let i=3;i<d.length;i+=4)b.push(d[i]>127?1:0);return {b,c};}
function iou(a,b){let i=0,u=0;for(let n=0;n<a.length;n++){if(a[n]&&b[n])i++;if(a[n]||b[n])u++;}return u?i/u:0;}
const R12={};ALL.forEach(k=>R12[k]=raster(k,12));
const px=document.getElementById('px12');
ALL.forEach(k=>{const f=document.createElement('figure'),big=document.createElement('canvas');big.width=big.height=48;
 const bx=big.getContext('2d');bx.imageSmoothingEnabled=false;bx.fillStyle='#FFF';bx.fillRect(0,0,48,48);bx.drawImage(R12[k].c,0,0,48,48);
 const small=R12[k].c;small.style.width=small.style.height='12px';
 f.appendChild(big);f.appendChild(small);f.appendChild(document.createTextNode(SYM[k].label));px.appendChild(f);});
const pairs=[];let h='<tr><th></th>'+ALL.map(k=>`<th>${icon(k)}</th>`).join('')+'</tr>';
ALL.forEach((a,i)=>{h+=`<tr><th>${icon(a)}</th>`;ALL.forEach((b,j)=>{if(i===j){h+='<td>-</td>';return;}
 const v=iou(R12[a].b,R12[b].b);if(i<j)pairs.push({a,b,v});h+=`<td${v>=0.5?' class="warn"':''}>${v.toFixed(2)}</td>`;});h+='</tr>';});
document.getElementById('iou').innerHTML=h;
pairs.sort((p,q)=>q.v-p.v);
const cc=pairs.filter(p=>KEYS.includes(p.a)&&KEYS.includes(p.b)),cm=pairs.filter(p=>KEYS.includes(p.a)!==KEYS.includes(p.b));
const pl=p=>`${SYM[p.a].label}-${SYM[p.b].label} ${p.v.toFixed(2)}`;
document.getElementById('iousum').textContent=`가장 많이 겹치는 쌍: 색 기호끼리 ${pl(cc[0])} / 색 기호와 불일치 기호 ${pl(cm[0])}`;

/* 5. 색각 모의 */
const MAT={
 '적색맹 모의':[[0.152286,1.052583,-0.204868],[0.114503,0.786281,0.099216],[-0.003882,-0.048116,1.051998]],
 '녹색맹 모의':[[0.367322,0.860646,-0.227968],[0.280085,0.672501,0.047413],[-0.011820,0.042940,0.968881]],
 '청황 모의':[[1.255528,-0.076749,-0.178779],[-0.078411,0.930809,0.147602],[0.004733,0.691367,0.303900]]};
const h2r=h=>[1,3,5].map(i=>parseInt(h.slice(i,i+2),16)/255);
const lin=c=>c<=0.04045?c/12.92:Math.pow((c+0.055)/1.055,2.4);
const unlin=c=>{c=Math.min(1,Math.max(0,c));return c<=0.0031308?12.92*c:1.055*Math.pow(c,1/2.4)-0.055;};
const r2h=v=>'#'+v.map(c=>Math.round(unlin(c)*255).toString(16).padStart(2,'0')).join('').toUpperCase();
const lum=h=>{const [r,g,b]=h2r(h).map(lin);return 0.2126*r+0.7152*g+0.0722*b;};
const contrast=(a,b)=>{const x=lum(a),y=lum(b);return (Math.max(x,y)+0.05)/(Math.min(x,y)+0.05);};
function simc(h,kind){if(kind==='정상')return h;const v=h2r(h).map(lin);if(kind==='흑백'){const y=lum(h);return r2h([y,y,y]);}
 const m=MAT[kind];return r2h(m.map(row=>row[0]*v[0]+row[1]*v[1]+row[2]*v[2]));}
function lab(h){const [r,g,b]=h2r(h).map(lin);const x=(0.4124564*r+0.3575761*g+0.1804375*b)/0.95047,y=0.2126729*r+0.7151522*g+0.0721750*b,z=(0.0193339*r+0.1191920*g+0.9503041*b)/1.08883;
 const f=t=>t>0.008856?Math.cbrt(t):7.787*t+16/116;return [116*f(y)-16,500*(f(x)-f(y)),200*(f(y)-f(z))];}
const dE=(a,b)=>{const p=lab(a),q=lab(b);return Math.hypot(p[0]-q[0],p[1]-q[1],p[2]-q[2]);};
const KINDS=['정상','적색맹 모의','녹색맹 모의','청황 모의','흑백'],cvdOut={};
let t='<tr><th style="width:22%">보기</th>'+KEYS.map(k=>`<th>${NAME[k]} ${icon(k)}</th>`).join('')+'<th style="width:22%">가장 가까운 쌍 (색차)</th></tr>';
KINDS.forEach(kind=>{const s={};KEYS.forEach(k=>s[k]=simc(PAL[k],kind));let best=null;
 KEYS.forEach((a,i)=>KEYS.slice(i+1).forEach(b=>{const d=dE(s[a],s[b]);if(!best||d<best.d)best={a,b,d};}));
 cvdOut[kind]={colors:s,min:best.a+'-'+best.b,dE:+best.d.toFixed(1)};
 t+=`<tr><th>${kind}</th>`+KEYS.map(k=>`<td class="sw" style="background:${s[k]}"><svg viewBox="0 0 24 24" aria-hidden="true">${symSVG(k,12,12,18,lum(s[k])>0.3?'#1B1E28':'#FFFFFF')}</svg></td>`).join('')+`<td>${NAME[best.a]}-${NAME[best.b]} (${best.d.toFixed(1)})</td></tr>`;});
document.getElementById('cvd').innerHTML=t;
const conOut={};
document.getElementById('contrast').innerHTML='<tr><th style="width:22%">대비 (배)</th>'+KEYS.map(k=>`<th>${NAME[k]}</th>`).join('')+'</tr>'+
 '<tr><th>색값</th>'+KEYS.map(k=>`<td>${PAL[k]}</td>`).join('')+'</tr>'+
 '<tr><th>기호색 대 칸 색</th>'+KEYS.map(k=>{const v=contrast(PAL[k],SYMCOL[k]);conOut[k]={sym:+v.toFixed(2),paper:+contrast(PAL[k],'#FBFBF8').toFixed(2)};return `<td>${v.toFixed(2)}</td>`;}).join('')+'</tr>'+
 '<tr><th>칸 색 대 빈칸</th>'+KEYS.map(k=>`<td>${conOut[k].paper.toFixed(2)}</td>`).join('')+'</tr>';
document.getElementById('cvdsum').textContent='흑백에서 가장 가까운 쌍의 색차가 '+cvdOut['흑백'].dE+' 라 회색 농도만으로는 구분할 수 없음 → 흑백 판에서는 기호가 유일한 구분 수단';
window.__check={boardMatchesAnswer:rows(sim(6,ANSWER)).join('/')===rows(BOARD).join('/'),
 points:POINTS.map(p=>`${p.i}:(${p.r},${p.c})${BOARD[p.r-1][p.c-1]}`),iouTop:pairs.slice(0,5).map(pl),iouColorColorMax:pl(cc[0]),iouColorMarkMax:pl(cm[0]),cvd:cvdOut,contrast:conOut};
</script>
</body>
</html>
"""

PAGES = [
    ("e4a-still.html", "화면 시안 A", E4A_NOTE, "", E4A_BODY),
    ("e4b-motion.html", "화면 시안 B", E4B_NOTE, E4B_CSS, E4B_BODY),
    ("e4v-still.html", "화면 시안 V", E4V_NOTE, E4V_CSS, E4V_BODY),
    ("e11-symbol-sheet.html", "E11 기호 시트", E11_NOTE, E11_CSS, E11_BODY),
    ("mismatch-sample.html", "불일치 표시 견본", MIS_NOTE, MIS_CSS, MIS_BODY),
]

if __name__ == "__main__":
    for name, title, note, css, body in PAGES:
        html = HEAD.replace("__TITLE__", title).replace("__NOTE__", note).replace("__CSS__", COMMON_CSS + css)
        html += body.replace("__JS__", COMMON_JS)
        with io.open(os.path.join(HERE, name), "w", encoding="utf-8", newline="\n") as f:
            f.write(html)
        print(name, len(html.encode("utf-8")), "bytes")
