// 검수 3회차: tokens.html 동기화(12:20) 이후 회색조 보기 재촬영 → captures/tokens_360_gray.jpg
import fs from 'node:fs';
import { launch, connect, evalJs, setView, nav, sleep, shot } from './cdp.mjs';
const D = 'C:/Project/UmanIdea/docs/40_design/';
const { proc, ws } = await launch(9371); const c = await connect(ws);
await c.send('Page.enable'); await c.send('Runtime.enable');
let errs = 0; c.on(d => { if (d.method === 'Runtime.exceptionThrown') errs++; });
await setView(c, 360, 900, 2, true); await nav(c, 'file:///' + D + 'lead-1/samples/tokens.html'); await sleep(300);
const r = await evalJs(c, `(function(){var b=document.querySelector('button[data-k="gray"]');b.click();b.scrollIntoView({block:'start'});return {pressed:b.getAttribute('aria-pressed'),sw:document.documentElement.scrollWidth};})()`);
await sleep(300);
await shot(c, D + 'adopted/captures/tokens_360_gray.jpg');
const out = { date: new Date().toISOString(), tool: 'gray3.mjs', r, errs };
fs.writeFileSync(D + 'adopted/tools/gray3_output.json', JSON.stringify(out, null, 1), 'utf8');
console.log(JSON.stringify(out)); c.close(); proc.kill();
