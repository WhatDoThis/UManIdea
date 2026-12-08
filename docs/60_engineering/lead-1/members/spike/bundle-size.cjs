// 스파이크 S2: 번들 크기 실측 (node 내장 fs·zlib·vm 만 사용, 설치 0)
// 실행: node docs/60_engineering/lead-1/members/spike/bundle-size.cjs   (작업 폴더 C:\Project\UmanIdea)
// 원본 프로토타입 파일은 읽기만 함. '단순 제거' 수치 = 주석·공백만 지운 값 (압축기 최소화 아님)
'use strict';
const fs = require('node:fs');
const path = require('node:path');
const zlib = require('node:zlib');
const vm = require('node:vm');

const ROOT = path.resolve(__dirname, '../../../../..');
const P = (rel) => path.join(ROOT, rel);
const gz = (b) => zlib.gzipSync(b, { level: 9 }).length;
const br = (b) => zlib.brotliCompressSync(b, { params: {
  [zlib.constants.BROTLI_PARAM_QUALITY]: 11,
  [zlib.constants.BROTLI_PARAM_SIZE_HINT]: b.length } }).length;

// 단순 제거: 문자열·정규식 리터럴을 건드리지 않도록 문자 단위 상태 기계로 주석 제거 후 줄 앞뒤 공백·빈 줄 제거
function naiveStrip(src) {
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

function row(label, buf) {
  return { label, raw: buf.length, gzip: gz(buf), brotli: br(buf) };
}

const engines = ['overpaint-engine.js', 'symbols.js', 'mix-engine.js', 'dye-engine.js'];
const rows = [];
const bufs = {};
for (const f of engines) {
  bufs[f] = fs.readFileSync(P('docs/80_gameplay/prototypes/engine/' + f));
  rows.push(row('engine/' + f, bufs[f]));
}
const adopted = Buffer.concat([bufs['overpaint-engine.js'], Buffer.from('\n'), bufs['symbols.js']]);
rows.push(row('채택 엔진 합계 (overpaint-engine + symbols)', adopted));

const stripped = {};
for (const f of ['overpaint-engine.js', 'symbols.js']) {
  stripped[f] = Buffer.from(naiveStrip(bufs[f].toString('utf8')), 'utf8');
  rows.push(row('[단순 제거] engine/' + f, stripped[f]));
}
rows.push(row('[단순 제거] 채택 엔진 합계', Buffer.concat([stripped['overpaint-engine.js'], Buffer.from('\n'), stripped['symbols.js']])));

const html = fs.readFileSync(P('docs/80_gameplay/prototypes/overpaint-order.html'));
rows.push(row('prototypes/overpaint-order.html (단일 파일 화면 전체)', html));

for (const f of ['daily_2027.json', 'daily_2028.json', 'campaign_v1.json']) {
  const b = fs.readFileSync(P('docs/80_gameplay/boards/' + f));
  const n = JSON.parse(b.toString('utf8')).boards.length;
  rows.push(row('boards/' + f + ' (' + n + '판)', b));
}

// 단순 제거본이 원본과 같은 결과를 내는지 확인 (LEVELS 전 판 verifyBoard·answerOf 비교)
function load(src) {
  const sb = { module: { exports: {} } }; sb.globalThis = sb;
  vm.runInNewContext(src, sb); return sb.module.exports;
}
const A = load(bufs['overpaint-engine.js'].toString('utf8'));
const B = load(stripped['overpaint-engine.js'].toString('utf8'));
let same = 0;
for (const lv of A.LEVELS) {
  const a = JSON.stringify([A.verifyBoard(A.boardOf(lv)), A.answerOf(A.boardOf(lv))]);
  const b = JSON.stringify([B.verifyBoard(B.boardOf(lv)), B.answerOf(B.boardOf(lv))]);
  if (a === b) same++;
}

console.log('# bundle-size  node ' + process.version + '  gzip level 9 / brotli quality 11');
console.log(['항목', '원본(B)', 'gzip(B)', 'brotli(B)'].join('\t'));
for (const r of rows) console.log([r.label, r.raw, r.gzip, r.brotli].join('\t'));
console.log('단순 제거본 동작 대조: LEVELS ' + same + ' / ' + A.LEVELS.length + ' 판 verifyBoard·answerOf 일치');
const cnt = (s, re) => (s.match(re) || []).length;
const sum = (fn) => engines.map((f) => fn(bufs[f].toString('utf8'))).reduce((x, y) => x + y, 0);
console.log('외부 의존: engine 4개 파일 require( 전체 = ' + sum((s) => cnt(s, /require\(/g)) +
  ' / 주석 제거 후 = ' + sum((s) => cnt(naiveStrip(s), /require\(/g)) +
  ', import 문(주석 제거 후) = ' + sum((s) => cnt(naiveStrip(s), /^\s*import\s/gm)));
const d27 = fs.readFileSync(P('docs/80_gameplay/boards/daily_2027.json'));
console.log('참고 daily_2027 gzip: level 6(기본) = ' + zlib.gzipSync(d27).length + ' / level 9 = ' + gz(d27));
