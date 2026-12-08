// 넘침 요소 판별: 오른쪽 끝 > 화면 폭인 요소마다 가장 가까운 잘림 조상(overflow ≠ visible) 확인
import fs from 'node:fs';
import { launch, connect, evalJs, setView, nav, sleep } from './cdp.mjs';
const D = 'C:/Project/UmanIdea/docs/40_design/';
const files = ['lead-1/samples/tokens.html', 'lead-2/samples/tokens.html', 'lead-2/samples/drop-bloom.html', 'lead-1/samples/chain-bloom-tokens.html'];
const { proc, ws } = await launch(9353); const c = await connect(ws);
await c.send('Page.enable'); await c.send('Runtime.enable');
const out = { date: new Date().toISOString() };
for (const f of files) {
  await setView(c, 360, 900, 2, true); await nav(c, 'file:///' + D + f); await sleep(300);
  out[f] = await evalJs(c, `(function(){var W=document.documentElement.clientWidth,clip={},free=[];Array.prototype.forEach.call(document.querySelectorAll('*'),function(e){var r=e.getBoundingClientRect();if(r.width===0&&r.height===0)return;if(r.right<=W+1)return;var p=e.parentElement,anc=null;while(p&&p!==document.body&&p!==document.documentElement){var o=getComputedStyle(p).overflowX;if(o!=='visible'){anc=p;break;}p=p.parentElement;}if(anc){var k=anc.tagName+'.'+anc.className+'#'+anc.id+':'+getComputedStyle(anc).overflowX+':right'+Math.round(anc.getBoundingClientRect().right);clip[k]=(clip[k]||0)+1;}else free.push(e.tagName+'.'+e.className+':'+Math.round(r.right));});return {W:W,clippedBy:clip,unclipped:free.slice(0,10),unclippedN:free.length};})()`);
}
fs.writeFileSync(D + 'adopted/tools/over_probe_output.json', JSON.stringify(out, null, 1), 'utf8');
console.log(JSON.stringify(out, null, 1)); c.close(); proc.kill();
