// 팀장 1 스파이크: Canvas 2D 렌더러 스케치 크기·그리기 비용·첫 화면 합산 gzip (node 내장 기능만, 설치 0)
// 실행: node docs/60_engineering/lead-1/spike/canvas-sketch.cjs   (경로 = __dirname 기준, 작업 폴더 무관)
// 주의 (검수 2회차 Q12): 스파이크 = 참고 자료, 제품 코드는 C-xx 실패 시험부터 새로 작성, 복사 반입 금지 / render-sketch.js = 크기 기준값 1,862 B 고정 (수정 금지)
'use strict';
const fs = require('node:fs'), path = require('node:path'), zlib = require('node:zlib');
const { performance } = require('node:perf_hooks');
const ROOT = path.resolve(__dirname, '../../../..');
const rd = (p) => fs.readFileSync(path.join(ROOT, p));
const gz = (b) => zlib.gzipSync(b, { level: 9 }).length;
function strip(src) { // bundle-size.cjs 의 단순 제거와 같은 규칙 (주석·줄 앞뒤 공백·빈 줄)
  let out = '', i = 0, q = null;
  while (i < src.length) {
    const ch = src[i], nx = src[i + 1];
    if (q) { out += ch; if (ch === '\\') { out += nx; i += 2; continue; } if (ch === q) q = null; i++; continue; }
    if (ch === '"' || ch === "'" || ch === '`') { q = ch; out += ch; i++; continue; }
    if (ch === '/' && nx === '*') { const e = src.indexOf('*/', i + 2); i = e < 0 ? src.length : e + 2; continue; }
    if (ch === '/' && nx === '/') { const e = src.indexOf('\n', i); i = e < 0 ? src.length : e; continue; }
    out += ch; i++;
  }
  return out.split('\n').map((l) => l.trim()).filter((l) => l.length).join('\n');
}
// 기록용 Canvas 2D 대역 (test-strategy V-a 방식)
const log = [];
globalThis.Path2D = class { constructor(d) { this.d = d; } };
const ctx = new Proxy({}, { get: (t, k) => (k in t ? t[k] : (...a) => { log.push(k); }), set: (t, k, v) => { t[k] = v; return true; } });
const S = require(path.join(ROOT, 'docs/80_gameplay/prototypes/engine/symbols.js'));
const E = require(path.join(ROOT, 'docs/80_gameplay/prototypes/engine/overpaint-engine.js'));
const { createRenderer } = require('./render-sketch.js');
const PAL = { R: '#D64545', B: '#3A6FD8', Y: '#E8C547', G: '#3E9E5B', P: '#8E5BC2', O: '#E8873A' }; // 스케치용 임시 색 (4부서 색표 아님)
const R = createRenderer(ctx, S.SYMBOLS, PAL, S.inkOn);
const pack = JSON.parse(rd('docs/80_gameplay/boards/daily_2027.json'));
// 1) 정확성: 정답 재생 결과판 = target 을 그림 → 칸 수·히트 테스트
const b0 = pack.boards[0];
const drops = b0.answer.split(' ').map((t) => ({ color: t[0], r: +t[1] - 1, c: +t[2] - 1 }));
const painted = E.paint(b0.n, drops).map((x) => x || '.').join('');
log.length = 0;
const L = R.drawBoard(b0, painted, 360, 640, 2);
const fills = log.filter((k) => k === 'fillRect').length;
const hc = R.hit(L, b0.n, L.x + L.cell * 2.5, L.y + L.cell * 3.5);
console.log('# canvas-sketch  node ' + process.version);
console.log('판 ' + b0.id + ' paint(answer)=target: ' + (painted === b0.target) + ' | 360x640 칸 크기 ' + L.cell + 'px (>=44: ' + (L.cell >= 44) + ') | fillRect ' + fills + '회 | 그리기 호출 총 ' + log.length + '회');
console.log('히트 테스트 (2.5칸, 3.5칸) → r' + hc.r + ' c' + hc.c);
// 2) 그리기 비용 (대역 = JS 호출 비용만, 실제 래스터 비용 아님)
const reps = [];
for (let k = 0; k < 5; k++) { const t = performance.now(); for (const b of pack.boards) R.drawBoard(b, b.target, 360, 640, 2); reps.push(performance.now() - t); log.length = 0; }
reps.sort((a, b) => a - b);
console.log('365판 drawBoard 5회 중앙값 ' + reps[2].toFixed(1) + ' ms (판당 ' + (reps[2] / 365).toFixed(4) + ' ms, 대역 ctx)');
// 3) 크기
const rsrc = fs.readFileSync(path.join(__dirname, 'render-sketch.js'), 'utf8');
const eng = rd('docs/80_gameplay/prototypes/engine/overpaint-engine.js').toString();
const sym = rd('docs/80_gameplay/prototypes/engine/symbols.js').toString();
const daily = rd('docs/80_gameplay/boards/daily_2027.json'), camp = rd('docs/80_gameplay/boards/campaign_v1.json');
console.log('렌더러 스케치 원본 ' + Buffer.byteLength(rsrc) + ' B / gzip ' + gz(Buffer.from(rsrc)) + ' B / [단순 제거] gzip ' + gz(Buffer.from(strip(rsrc))) + ' B');
const code = Buffer.from(strip(eng) + '\n' + strip(sym) + '\n' + strip(rsrc));
const all = Buffer.concat([code, daily, camp]);
console.log('[단순 제거] 엔진+기호+렌더러 한 파일 gzip ' + gz(code) + ' B');
console.log('위 + daily_2027 + campaign_v1 한 파일 원본 ' + all.length + ' B / gzip ' + gz(all) + ' B (UI·상태 기계·i18n·오디오·포털 어댑터 미포함)');
