// 실패 안내 k = fw 참 검사 (검수 3회차 정정). 실행: node measure/fw_truth.mjs single-screen-flow.html
// fw  = 시안 fwOf (앞 i개 + 남은 색을 정답 순서로 놓아 목표판 불일치인 첫 i)
// fw* = 앞 i개 뒤에 남은 색을 어떤 순서·어떤 빈 자리에 놓아도 목표판에 못 닿는 첫 i (전수 탐색)
// 문구 "k번째 방울이나 그 앞에서 갈렸어요" 거짓 = fw* > fw
import fs from 'node:fs';
import vm from 'node:vm';
const html = fs.readFileSync(process.argv[2], 'utf8');
const scripts = [...html.matchAll(/<script>([\s\S]*?)<\/script>/g)].map(m => m[1]);
const ctx = { console }; ctx.window = ctx; ctx.self = ctx; ctx.globalThis = ctx; vm.createContext(ctx);
vm.runInContext(scripts[0], ctx);
const E = ctx.OverpaintEngine;
const LEVELS = E.LEVELS || ctx.LEVELS;
if (!LEVELS) { console.log('engine keys', Object.keys(E).join(' ')); process.exit(1); }
let seed = 20261208; const rnd = () => (seed = (seed * 1103515245 + 12345) & 0x7fffffff) / 0x7fffffff;
const same = (n, d, t) => E.sameGrid(E.paint(n, d), t);
function fwOf(b, drops) {
  const ans = E.answerOf(b);
  for (let i = 1; i <= drops.length; i++) {
    const pre = drops.slice(0, i), used = new Set(pre.map(d => d.color));
    if (!same(b.n, pre.concat(ans.filter(a => !used.has(a.color))), b.target)) return i;
  }
  return drops.length + 1;
}
// 뒤에서부터 벗기기: 마지막 방울 십자 = 목표판에서 그 색(또는 이미 덮인 칸)이어야 함 → 가지치기 전수 탐색
function reachable(b, pre, rest) {
  const n = b.n, N = n * n, occ = new Set(pre.map(d => d.r * n + d.c));
  const base = E.paint(n, pre);
  function rec(left, covered, taken) {
    if (!left.length) { for (let i = 0; i < N; i++) if (!covered[i] && (base[i] || null) !== (b.target[i] || null)) return false; return true; }
    for (const c of left) for (let p = 0; p < N; p++) {
      if (occ.has(p) || taken.has(p)) continue;
      const cells = E.cross(n, Math.floor(p / n), p % n).map(q => q[0] * n + q[1]);
      if (cells.some(q => !covered[q] && b.target[q] !== c)) continue;
      const cv = covered.slice(); cells.forEach(q => { cv[q] = true; });
      taken.add(p); const ok = rec(left.filter(x => x !== c), cv, taken); taken.delete(p);
      if (ok) return true;
    }
    return false;
  }
  return rec(rest, new Array(N).fill(false), new Set());
}
const PER = 400; let tot = 0, falseN = 0, early = 0; const ex = [];
console.log('| 판 | 불일치 표본 | 거짓 (fw* > fw) | fw* < fw |');
for (const lv of (Array.isArray(LEVELS) ? LEVELS : Object.values(LEVELS))) {
  const b = E.boardOf(lv), ans = E.answerOf(b); let m = 0, f = 0, e = 0;
  for (let t = 0; t < PER; t++) {
    const order = ans.map(a => ({ ...a })).sort(() => rnd() - 0.5), occ = new Set(), drops = [];
    for (const a of order) {
      let r = a.r, c = a.c;
      if (rnd() < 0.3 || occ.has(r * b.n + c)) do { r = Math.floor(rnd() * b.n); c = Math.floor(rnd() * b.n); } while (occ.has(r * b.n + c));
      occ.add(r * b.n + c); drops.push({ color: a.color, r, c });
    }
    if (same(b.n, drops, b.target)) continue;
    m++; const fw = fwOf(b, drops); let star = drops.length + 1;
    for (let i = 1; i <= drops.length; i++) {
      const pre = drops.slice(0, i), u = new Set(pre.map(d => d.color));
      if (!reachable(b, pre, ans.map(a => a.color).filter(x => !u.has(x)))) { star = i; break; }
    }
    if (star > fw) { f++; if (ex.length < 3) ex.push(JSON.stringify({ id: lv.id, fw, star, drops })); } else if (star < fw) e++;
  }
  tot += m; falseN += f; early += e; console.log(`| ${lv.id} | ${m} | ${f} | ${e} |`);
}
console.log(`| 전체 | ${tot} | ${falseN} (${(100 * falseN / tot).toFixed(2)}%) | ${early} |`);
ex.forEach(x => console.log('반례 ' + x));
