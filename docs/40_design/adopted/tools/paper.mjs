import { launch, connect, evalJs, setView, nav, sleep } from './cdp.mjs';
const FILE = process.argv[2]; const LABEL = process.argv[3] || '';
const { proc, ws } = await launch(9334); const c = await connect(ws);
await c.send('Page.enable'); await c.send('Runtime.enable');
const out = [];
for (const w of [360, 1280]) for (const dpr of [1, 1.5, 2]) {
  await setView(c, w, 900, dpr, w < 768);
  await nav(c, 'file:///' + FILE);
  const res = await evalJs(c, `(function(){var seeds=[712,20261208,4471,90210],r=[];seeds.forEach(function(s){for(var k=0;k<3;k++){var g=window.__gen({seed:s,mode:'riso',plates:'B,O'});r.push({seed:s,ms:g.ms,body:g.bodyContrast,sub:g.subContrast,dpr:g.dpr,W:g.W,H:g.H,pad:g.pad+(g.half?'h':''),lv:g.protectLevel});}});return r;})()`);
  const subs = res.map(x => x.sub), bodies = res.map(x => x.body), ms = res.map(x => x.ms);
  const first = res.filter((x, i) => i % 3 === 0);
  out.push({ w, dpr, internalDpr: res[0].dpr, canvas: res[0].W + 'x' + res[0].H, subMin: Math.min(...subs), subMax: Math.max(...subs), bodyMin: Math.min(...bodies),
    seed712: first[0].sub, msMin: Math.min(...ms), msMax: Math.max(...ms), pads: [...new Set(res.map(x => x.pad))].join('/'), perSeed: first.map(x => x.seed + ':' + x.sub).join(' ') });
}
console.log(LABEL); console.table(out);
c.close(); proc.kill();
