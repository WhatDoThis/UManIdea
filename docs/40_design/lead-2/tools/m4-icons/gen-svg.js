const fs=require('fs');const path=require('path');
const I=require('./icons-data.js');const OUT=process.argv[2];
const PAPER='#e8ecf1',INK='#1a1c24',SOFT='#4a5263',LINE='#d5dce5';
function glyph(ic){
  const rings=(ic.ring||[]).map(([x,y])=>`<circle cx="${x}" cy="${y}" r="2.5"/>`).join('');
  return `<symbol id="g-${ic.id}" viewBox="0 0 24 24"><g fill="none" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round">${ic.s.map(d=>`<path d="${d}"/>`).join('')}${rings}</g>`+
   (ic.f.length?`<g fill="currentColor" stroke="none">${ic.f.join('')}</g>`:'')+`</symbol>`;
}
const defs='<defs>\n'+I.map(glyph).join('\n')+'\n'+
 I.map(ic=>`<symbol id="a-${ic.id}" viewBox="0 0 24 24"><use href="#g-${ic.id}" stroke-width="2"/></symbol>`).join('\n')+'\n'+
 I.map(ic=>`<symbol id="b-${ic.id}" viewBox="0 0 24 24"><rect x="1" y="1" width="22" height="22" rx="6.5" fill="currentColor"/><use href="#g-${ic.id}" style="color:var(--knock, ${PAPER})" stroke-width="2.8" transform="translate(12 12) scale(0.68) translate(-12 -12)"/></symbol>`).join('\n')+
 '\n</defs>';
fs.writeFileSync(path.join(__dirname,'_defs.txt'),defs);
// 견본 시트
const CW=128,CH=96,COLS=5;let y=0;let body='';
body+=`<rect width="640" height="__H__" fill="${PAPER}"/>`;
body+=`<text x="16" y="34" font-size="22" font-weight="800" fill="${INK}">아이콘 세트 견본 (24 격자, 선 2px, 둥근 끝)</text>`;
body+=`<text x="16" y="58" font-size="14" fill="${SOFT}">A 선형 = 권장 / B 채움 칩형 = 대안. 칸마다 48px 와 24px 표시</text>`;
y=76;
for(const st of [['a','A 선형 (권장)'],['b','B 채움 칩형 (대안)']]){
  body+=`<text x="16" y="${y+22}" font-size="17" font-weight="700" fill="${INK}">${st[1]}</text>`;y+=34;
  I.forEach((ic,i)=>{const cx=(i%COLS)*CW+8,cy=y+Math.floor(i/COLS)*CH;
    body+=`<g transform="translate(${cx} ${cy})"><rect x="0.5" y="0.5" width="${CW-8}" height="${CH-8}" rx="10" fill="#fff" stroke="${LINE}"/>`+
    `<use href="#${st[0]}-${ic.id}" x="14" y="10" width="48" height="48" color="${INK}"/>`+
    `<use href="#${st[0]}-${ic.id}" x="78" y="22" width="24" height="24" color="${INK}"/>`+
    `<text x="${(CW-8)/2}" y="76" font-size="13" text-anchor="middle" fill="${INK}">${ic.ko}</text></g>`;});
  y+=Math.ceil(I.length/COLS)*CH+8;
}
const H=y+8;body=body.replace('__H__',H);
const svg=`<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 640 ${H}" font-family="system-ui, -apple-system, 'Segoe UI', 'Malgun Gothic', 'Apple SD Gothic Neo', sans-serif">
<!--
  목적: '덧칠 순서+' UI 아이콘 세트 (스프라이트 + 견본 시트). 직접 작성, 외부 아이콘 팩 미사용
  변형 수: 2 스타일 (A 선형 = 권장 / B 채움 칩형) x 아이콘 ${I.length}종 x 표시 크기 2 (48px, 24px)
  사용 토큰: ink ${INK} / paper ${PAPER} / soft ${SOFT} / line ${LINE} (동결 프로토타입 :root), 흰 바탕 #fff (프로토타입 버튼 바탕)
  격자: 24 x 24, 안전 여백 2px (그림 영역 20), 선 2px (B = 2.8 x 0.68 = 실효 1.9px), stroke-linecap/linejoin = round
  사용법: <use href="#a-아이디"/> (선형) 또는 #b-아이디 (채움 칩형), 색 = currentColor, B 칩 안 글리프 색 = CSS 변수 knock (기본 paper). 원본 글리프 = #g-아이디
  아이디: ${I.map(i=>i.id).join(', ')}
-->
${defs}
${body}
</svg>
`;
fs.writeFileSync(path.join(OUT,'icons.svg'),svg);
console.log('H',H);
