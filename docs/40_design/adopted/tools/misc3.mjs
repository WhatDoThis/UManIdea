// 검수 3회차 보조: (1) wordmark W1 엠블럼 겹침부 불투명·혼색 0 확인 (2) board-drop-bloom 낙하·착지음 조절부 360 캡처
// 출력 = misc3_output.json (UTF-8), 캡처 = captures/l1_board-drop-bloom_360_land-controls.jpg
import fs from 'node:fs';
import { launch, connect, evalJs, setView, nav, sleep, shot } from './cdp.mjs';
const D = 'C:/Project/UmanIdea/docs/40_design/';
const { proc, ws } = await launch(9364); const c = await connect(ws);
await c.send('Page.enable'); await c.send('Runtime.enable');
const out = { date: new Date().toISOString(), tool: 'misc3.mjs (검수 3회차)' };
await setView(c, 360, 900, 2, true); await nav(c, 'file:///' + D + 'lead-1/samples/wordmark-placeholder.html');
// W1 svg 2개: 엠블럼 = 첫 두 path (파랑 아래, 빨강 위). 자신·조상 opacity·mix-blend·fill-opacity 검사 + 겹침 중심 화소 = 빨강 여부
out.w1 = await evalJs(c, `(function(){var res=[];document.querySelectorAll('svg[data-wm="w1"]').forEach(function(s){var ps=s.querySelectorAll('path');var a=ps[0],b=ps[1];var bad=0;[a,b].forEach(function(e){for(var n=e;n&&n!==document.documentElement;n=n.parentElement){var cs=getComputedStyle(n);if(parseFloat(cs.opacity)<1||cs.mixBlendMode!=='normal'||(n.tagName==='path'&&parseFloat(cs.fillOpacity)<1))bad++;}});
var ra=a.getBBox(),rb=b.getBBox(),x=(Math.max(ra.x,rb.x)+Math.min(ra.x+ra.width,rb.x+rb.width))/2,y=(Math.max(ra.y,rb.y)+Math.min(ra.y+ra.height,rb.y+rb.height))/2;var pt=s.createSVGPoint();pt.x=x;pt.y=y+10;var inA=a.isPointInFill(pt),inB=b.isPointInFill(pt);
res.push({bg:s.parentElement.className,blendOrAlphaLayers:bad,topFill:getComputedStyle(b).fill,overlapProbe:{x:+x.toFixed(1),y:+(y+10).toFixed(1),inBlue:inA,inRed:inB}});});return res;})()`);
await sleep(200);
await setView(c, 360, 900, 2, true); await nav(c, 'file:///' + D + 'lead-1/samples/board-drop-bloom.html');
const y = await evalJs(c, `(function(){var f=document.getElementById('falls').closest('fieldset');f.scrollIntoView({block:'start'});var r=f.getBoundingClientRect();return {top:r.top+scrollY,h:r.height};})()`);
await sleep(200);
await shot(c, D + 'adopted/captures/l1_board-drop-bloom_360_land-controls.jpg', { clip: { x: 0, y: Math.max(0, y.top - 8), width: 360, height: y.h + 16, scale: 2 } });
out.landFieldset = y;
fs.writeFileSync(D + 'adopted/tools/misc3_output.json', JSON.stringify(out, null, 1), 'utf8');
console.log(JSON.stringify(out)); c.close(); proc.kill();
