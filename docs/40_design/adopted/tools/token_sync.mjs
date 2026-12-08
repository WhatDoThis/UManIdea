// 검수 3회차: design-tokens.md 9장 CSS 블록 ↔ lead-1/samples/tokens.html 변수 이름·값 대조 (외부 패키지 0)
// 대조 범위 = :root (첫 블록) + prefers-reduced-motion :root 블록. 값 비교 = 공백 제거 후 문자열 일치
// 출력 = token_sync_output.txt (UTF-8)
import fs from 'node:fs';
const D = 'C:/Project/UmanIdea/docs/40_design/';
const md = fs.readFileSync(D + 'lead-1/design-tokens.md', 'utf8');
const html = fs.readFileSync(D + 'lead-1/samples/tokens.html', 'utf8');
const sec = md.slice(md.indexOf('## 9.'));
const css9 = sec.slice(sec.indexOf('```css') + 6, sec.indexOf('```', sec.indexOf('```css') + 6));
const style = html.slice(html.indexOf('<style>'), html.indexOf('</style>'));
const strip = (t) => t.replace(/\/\*[\s\S]*?\*\//g, '');
function blocks(css) {
  const c = strip(css);
  const i = c.indexOf(':root'), j = c.indexOf('}', i);
  const m = c.indexOf('prefers-reduced-motion'), mi = c.indexOf(':root', m), mj = c.indexOf('}', mi);
  return { root: vars(c.slice(c.indexOf('{', i) + 1, j)), rm: vars(c.slice(c.indexOf('{', mi) + 1, mj)) };
}
function vars(body) { const o = new Map(); for (const d of body.split(';')) { const k = d.indexOf(':'); if (k < 0) continue; const n = d.slice(0, k).trim(); if (n.startsWith('--')) o.set(n, d.slice(k + 1).replace(/\s+/g, '')); } return o; }
const A = blocks(css9), B = blocks(style);
const L = [];
L.push('# 토큰 동기화 대조 (검수 3회차) ' + new Date().toISOString());
L.push('기준 = lead-1/design-tokens.md 9장 css 블록 / 대상 = lead-1/samples/tokens.html <style> 첫 :root + 움직임 줄이기 :root');
for (const [lab, a, b] of [[':root', A.root, B.root], ['prefers-reduced-motion :root', A.rm, B.rm]]) {
  const onlyA = [...a.keys()].filter(k => !b.has(k)), onlyB = [...b.keys()].filter(k => !a.has(k));
  const diff = [...a.keys()].filter(k => b.has(k) && a.get(k) !== b.get(k)).map(k => k + ' 9장=' + a.get(k) + ' tokens=' + b.get(k));
  L.push('');
  L.push('## ' + lab);
  L.push('9장 변수 수: ' + a.size + ' / tokens.html 변수 수: ' + b.size);
  L.push('9장에만 (누락): ' + (onlyA.length ? onlyA.join(' ') : '0'));
  L.push('tokens.html 에만 (초과): ' + (onlyB.length ? onlyB.join(' ') : '0'));
  L.push('값 불일치: ' + (diff.length ? diff.join(' | ') : '0'));
  L.push('판정: ' + (!onlyA.length && !onlyB.length && !diff.length ? '일치' : '불일치'));
}
const merged = ['--misreg', '--band', '--band-shade', '--font-num', '--focus-w', '--focus-gap', '--audio-offset', '--dur-land', '--clear-snap', '--clear-star-step', '--clear-star', '--clear-ripple-lag'];
L.push('');
L.push('## 병합 토큰 (9장 주석 하단 목록) 존재·값');
for (const k of merged) L.push(k + ' 9장=' + (A.root.get(k) ?? '없음') + ' tokens=' + (B.root.get(k) ?? '없음'));
L.push('※ 9장 258행 표기 "13종 (… addendum 5종 6변수 …)" ↔ 실측 병합 변수 ' + merged.length + '개 (:root ' + (A.root.size - merged.length) + ' → ' + A.root.size + '). 차이 1 = 문서 셈 방식 [미확인] → 팀장 확인 필요');
L.push('※ .num 규칙 (9장 블록 끝) tokens.html 존재: ' + /\.num\s*\{[^}]*font-variant-numeric:\s*tabular-nums/.test(style));
fs.writeFileSync(D + 'adopted/tools/token_sync_output.txt', L.join('\n') + '\n', 'utf8');
console.log(L.join('\n'));
