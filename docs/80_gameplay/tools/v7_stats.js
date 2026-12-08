'use strict';
// V7 판 통계 (검수 1회차 Q9: 01 10장 비교표의 출처 파일 생성)
// 실행: node docs/80_gameplay/tools/v7_stats.js > docs/80_gameplay/tools/output/v7_stats.txt
const path = require('node:path');
const M = require(path.join(__dirname, '..', 'prototypes', 'engine', 'mix-engine.js'));
const b = M.buildBoards();
const L = [];
L.push('# V7 판 통계 (검수 1회차 Q9: 비교표 출처 파일). 명령: node docs/80_gameplay/tools/v7_stats.js');
L.push('판 | 단서 칸 | level(1 덮기·2 없음·3 점유) | 색별 level R/B/Y | 덮기만 후보 수 | 덮기만 봇 기대 제출 (후보+1)/2');
const all = b.practice.map((x, i) => ['연습 ' + (i + 1), x]).concat(b.e7a.map((x, i) => ['E7a 판 ' + (i + 1), x]));
const lv = {};
for (const [n, x] of all) {
  const p = x.puzzle;
  const t = M.solveTrace(p);
  const c = M.coverOnlyCount(p);
  lv[t.level] = (lv[t.level] || 0) + 1;
  L.push([n, p.clues.filter((v) => v !== null).length, t.level, [t.levels.R, t.levels.B, t.levels.Y].join('/'), c, ((c + 1) / 2).toFixed(2)].join(' | '));
}
L.push('level 분포: ' + JSON.stringify(lv) + ' → 12판 전부 level 2 이면 추론 종류 = 덮기·없음 2종, 점유 필요 판 0');
console.log(L.join('\n'));
