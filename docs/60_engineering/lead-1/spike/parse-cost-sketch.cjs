// 스파이크 전용 — 제품 코드 아님 (재사용 금지)
// 파싱·컴파일·첫 실행 비용 스케치 (검수 2회차 Q7). 설치 0, node 내장 vm·perf_hooks 만
// 실행 (작업 폴더 무관): node docs/60_engineering/lead-1/spike/parse-cost-sketch.cjs
// 대상 = 현 실측 번들 구성 (엔진 + 기호 + 렌더 스케치 + daily_2027 + campaign_v1), 데스크톱 측정 → 저사양 배수는 문서에서 가정
'use strict';
const fs = require('fs'), path = require('path'), vm = require('vm'), os = require('os');
const { performance } = require('perf_hooks');
const ROOT = path.resolve(__dirname, '../../../..');
const rd = (p) => fs.readFileSync(path.join(ROOT, p), 'utf8');
const js = [rd('docs/80_gameplay/prototypes/engine/overpaint-engine.js'), rd('docs/80_gameplay/prototypes/engine/symbols.js'),
  fs.readFileSync(path.join(__dirname, 'render-sketch.js'), 'utf8')].join('\n;\n');
const packs = [rd('docs/80_gameplay/boards/daily_2027.json'), rd('docs/80_gameplay/boards/campaign_v1.json')];
const RUNS = 7, med = (a) => a.slice().sort((x, y) => x - y)[Math.floor(a.length / 2)];
const tCompile = [], tRun = [], tJson = [];
for (let i = 0; i < RUNS; i++) {
  const src = js + '\n//' + i;                      // 캐시 회피용 꼬리 주석
  let t = performance.now(); const s = new vm.Script(src, { filename: 'b' + i + '.js' }); tCompile.push(performance.now() - t);
  const ctx = vm.createContext({ module: { exports: {} }, console });
  t = performance.now(); s.runInContext(ctx); tRun.push(performance.now() - t);
  t = performance.now(); packs.forEach((p) => JSON.parse(p)); tJson.push(performance.now() - t);
}
console.log('node ' + process.version + ' / cpu ' + os.cpus()[0].model + ' / runs ' + RUNS + ' (median)');
console.log('js_bytes=' + Buffer.byteLength(js) + ' json_bytes=' + packs.reduce((a, p) => a + Buffer.byteLength(p), 0));
console.log('compile_ms=' + med(tCompile).toFixed(2) + ' top_level_run_ms=' + med(tRun).toFixed(2) + ' json_parse_ms=' + med(tJson).toFixed(2));
console.log('sum_ms=' + (med(tCompile) + med(tRun) + med(tJson)).toFixed(2));
