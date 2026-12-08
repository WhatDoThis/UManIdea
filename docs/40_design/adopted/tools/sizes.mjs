// 검수 2회차 Q13: 화면 폭별 목표판 칸·내 판 칸·기호 크기 실측 (adopted/samples/stage-clear.html)
import fs from 'node:fs';
import { launch, connect, evalJs, setView, nav } from './cdp.mjs';
const URL = 'file:///C:/Project/UmanIdea/docs/40_design/adopted/samples/stage-clear.html';
const { proc, ws } = await launch(9354); const c = await connect(ws);
await c.send('Page.enable'); await c.send('Runtime.enable');
const rows = [];
for (const w of [320, 360, 375, 412, 768, 1280]) {
  await setView(c, w, 900, w < 768 ? 2 : 1, w < 768); await nav(c, URL);
  rows.push(Object.assign({ w }, await evalJs(c, `(function(){var t=document.querySelector('#target .cell').getBoundingClientRect(),s=document.querySelector('#target .cell svg.sym'),p=document.querySelector('#plate .cell').getBoundingClientRect(),ps=document.querySelector('#plate .cell svg.sym');return {targetCell:+t.width.toFixed(1),targetSym:s?+s.getBoundingClientRect().width.toFixed(1):null,plateCell:+p.width.toFixed(1),plateSym:ps?+ps.getBoundingClientRect().width.toFixed(1):null,sw:document.documentElement.scrollWidth};})()`)));
}
const out = { date: new Date().toISOString(), cond: '폭 < 768 = 배율 2 mobile, 그 외 배율 1, 높이 900', rows };
fs.writeFileSync('C:/Project/UmanIdea/docs/40_design/adopted/tools/sizes_output.json', JSON.stringify(out, null, 1), 'utf8');
console.log(JSON.stringify(rows)); c.close(); proc.kill();
