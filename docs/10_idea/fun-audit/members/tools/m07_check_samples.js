// m07 샘플 판 검산: node docs/10_idea/fun-audit/members/tools/m07_check_samples.js
// 1) 연쇄 번짐 6판: 빈 칸 전수 탭 → 정답 칸 수, 터진 알 수 분포  2) 겹 벗기기 칠하기 3판: 8팀 엔진 solveAll 유일성
const path = require('path');
const N = 6;
const SH = { K: [[0,0],[-1,0],[1,0],[0,-1],[0,1]], R: [[0,0],[-1,0],[1,0],[0,-1],[0,1]], B: [[0,0],[0,-1],[0,-2],[0,1],[0,2]], Y: [[0,0],[-1,0],[-2,0],[1,0],[2,0]], G: [[0,0],[-1,-1],[-1,1],[1,-1],[1,1]] };
function sim(blobs, tr, tc) {
  const map = {}; blobs.forEach(b => map[b[0]*N+b[1]] = b[2]);
  if (map[tr*N+tc]) return null;
  const burst = new Set(); let q = [[tr, tc, 'K']], depth = 0;
  while (q.length) { const nq = []; for (const [r,c,k] of q) for (const [dr,dc] of SH[k]) { const rr=r+dr, cc=c+dc; if (rr<0||rr>=N||cc<0||cc>=N) continue; const id=rr*N+cc; if (map[id] && !burst.has(id)) { burst.add(id); nq.push([rr,cc,map[id]]); } } q = nq; if (q.length) depth++; }
  return { n: burst.size, depth };
}
const CHAIN = [
  [[2,2,'R'],[3,3,'R']], [[2,1,'R'],[2,3,'B'],[2,5,'B']], [[1,4,'R'],[3,0,'B'],[3,2,'Y'],[1,2,'B']],
  [[2,3,'R'],[2,5,'Y'],[0,5,'B'],[0,3,'R']], [[4,5,'R'],[4,3,'B'],[2,1,'R'],[4,1,'B']],
  [[4,2,'B'],[2,0,'Y'],[0,0,'G'],[2,4,'R'],[4,4,'B'],[4,0,'Y']]
];
console.log('[연쇄 번짐] 판 | 알 | 빈 칸 | 정답 칸 | 정답(행,열,연쇄 깊이) | 터진 알 수 분포');
CHAIN.forEach((L, i) => {
  const w = [], hist = {}; let empty = 0;
  for (let r = 0; r < N; r++) for (let c = 0; c < N; c++) { const s = sim(L, r, c); if (!s) continue; empty++; hist[s.n] = (hist[s.n]||0)+1; if (s.n === L.length) w.push([r,c,s.depth]); }
  console.log(i+1, '|', L.length, '|', empty, '|', w.length, '|', JSON.stringify(w), '|', JSON.stringify(hist));
});
const E = require(path.resolve(__dirname, '../../../../80_gameplay/prototypes/engine/overpaint-engine.js'));
const PAINT = { 4: [5, [['Y',1,1],['R',2,2],['B',3,3]]], '4(2회차 구판)': [4, [['R',1,1],['B',2,2]]], 5: [5, [['R',2,2],['B',2,3],['Y',2,1]]], 6: [5, [['P',3,3],['R',2,2],['G',1,3],['B',3,1]]] };
console.log('[겹 벗기기 칠하기] 판 | 목표판 | 위치 조합 수 | 유효 순서 수 | 정답 위치 고정 시 순서 찍기 성공 (유효 순서 / 순열 수)');
function perms(a){ if(a.length<=1) return [a]; const o=[]; a.forEach((x,i)=>perms(a.slice(0,i).concat(a.slice(i+1))).forEach(p=>o.push([x].concat(p)))); return o; }
for (const k in PAINT) { const [n, d] = PAINT[k]; const t = E.paint(n, d.map(x => ({ color: x[0], r: x[1], c: x[2] }))); let s = ''; for (let r = 0; r < n; r++) s += t.slice(r*n, r*n+n).map(x => x || '.').join('') + ' '; const res = E.solveAll(n, t, 5); const ds = d.map(x => ({ color: x[0], r: x[1], c: x[2] })); const P = perms(ds); const ok = P.filter(p => E.paint(n, p).join() === t.join()).length; console.log(k, '|', s.trim(), '|', res.combos.length, '|', res.orders, '|', ok + '/' + P.length, '=', (100*ok/P.length).toFixed(1) + '%'); }
