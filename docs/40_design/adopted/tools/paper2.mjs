import { launch, connect, evalJs, setView, nav } from './cdp.mjs';
const FILE = process.argv[2];
const { proc, ws } = await launch(9335); const c = await connect(ws);
await c.send('Page.enable'); await c.send('Runtime.enable');
const out = [];
for (const w of [360, 1280]) for (const dpr of [1, 2]) {
  await setView(c, w, 900, dpr, w < 768); await nav(c, 'file:///' + FILE);
  for (const pr of [{ grain: 100, density: 45 }, { grain: 100, density: 100 }, { grain: 100, density: 100, safe: false }]) {
    const g = await evalJs(c, `(function(){var g=window.__gen(Object.assign({seed:712,mode:'riso',plates:'B,O',safe:true},${JSON.stringify(pr)}));return {sub:g.subContrast,body:g.bodyContrast,pad:g.pad,half:g.half,lv:g.protectLevel,ms:g.ms,msTotal:g.msTotal};})()`);
    out.push(Object.assign({ w, dpr, cond: JSON.stringify(pr) }, g));
  }
}
console.table(out); c.close(); proc.kill();
