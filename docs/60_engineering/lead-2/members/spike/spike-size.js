/* 스파이크 (b)(c): 엔진 로직·판 묶음 크기 (원본 / 최소화 근사 / gzip / brotli)
 * - 실행: node spike-size.js   (외부 라이브러리 0, node zlib 만)
 * - 최소화 근사 = 주석 제거 + 공백 축약 (문자열·정규식 리터럴 보존). 이름 줄이기(맹글링) 없음 → 실제 terser 보다 큼
 * - 근사 결과가 원본과 같은 동작인지 verifyBoard 로 대조
 */
'use strict';
var fs = require('fs'), path = require('path'), zlib = require('zlib'), vm = require('vm');
var ENG = path.resolve(__dirname, '../../../../80_gameplay/prototypes/engine');
var BOARDS = path.resolve(__dirname, '../../../../80_gameplay/boards');
var FILES = ['overpaint-engine.js', 'symbols.js'];

function strip(src) {
  var out = '', i = 0, n = src.length, prevSig = '';
  while (i < n) {
    var ch = src[i], nx = src[i + 1];
    if (ch === '/' && nx === '*') { var e = src.indexOf('*/', i + 2); i = e < 0 ? n : e + 2; out += ' '; continue; }
    if (ch === '/' && nx === '/') { while (i < n && src[i] !== '\n') i++; continue; }
    if (ch === '"' || ch === "'" || ch === '`') {
      var j = i + 1;
      while (j < n && src[j] !== ch) { if (src[j] === '\\') j++; j++; }
      out += src.slice(i, j + 1); i = j + 1; prevSig = ch; continue;
    }
    // 정규식 리터럴: 직전 유효 문자가 ( , = : [ ! & | ? { } ; 이면 정규식으로 간주
    if (ch === '/' && /[(,=:[!&|?{};]/.test(prevSig)) {
      j = i + 1;
      while (j < n && src[j] !== '/') { if (src[j] === '\\') j++; j++; }
      out += src.slice(i, j + 1); i = j + 1; prevSig = '/'; continue;
    }
    if (/\s/.test(ch)) {
      while (i < n && /\s/.test(src[i])) i++;
      var last = out[out.length - 1], next = src[i];
      if (last && next && /[\w$]/.test(last) && /[\w$]/.test(next)) out += ' ';
      continue;
    }
    out += ch; prevSig = ch; i++;
  }
  return out;
}

function sizes(buf) {
  return { raw: buf.length,
    gzip: zlib.gzipSync(buf, { level: 9 }).length,
    br: zlib.brotliCompressSync(buf, { params: { [zlib.constants.BROTLI_PARAM_QUALITY]: 11 } }).length };
}
function row(name, s) { return name + ': 원본 ' + s.raw + ' B | gzip-9 ' + s.gzip + ' B | brotli-11 ' + s.br + ' B'; }
function load(code) { var m = { exports: {} }; vm.runInNewContext(code, { module: m, globalThis: {} }); return m.exports; }

console.log('# spike-size (b)(c) 크기');
console.log('node ' + process.version + ' | zlib ' + process.versions.zlib + ' | brotli ' + (process.versions.brotli || '-'));
console.log('');
console.log('## (b) 엔진 로직 파일');
var allRaw = '', allMin = '';
FILES.forEach(function (f) {
  var src = fs.readFileSync(path.join(ENG, f), 'utf8'), min = strip(src);
  allRaw += src + '\n'; allMin += min + '\n';
  console.log(row(f + ' 원본', sizes(Buffer.from(src))));
  console.log(row(f + ' 최소화 근사', sizes(Buffer.from(min))));
});
console.log(row('합계 원본', sizes(Buffer.from(allRaw))));
console.log(row('합계 최소화 근사', sizes(Buffer.from(allMin))));

// 동작 대조: 원본·근사에서 LEVELS 13판 verifyBoard·ahaOf 결과 동일 여부
var A = require(path.join(ENG, 'overpaint-engine.js'));
var B = load(strip(fs.readFileSync(path.join(ENG, 'overpaint-engine.js'), 'utf8')));
var same = A.LEVELS.every(function (lv) {
  var a = A.boardOf(lv), b = B.boardOf(lv);
  return JSON.stringify([A.verifyBoard(a), A.ahaOf(a)]) === JSON.stringify([B.verifyBoard(b), B.ahaOf(b)]);
});
console.log('최소화 근사 동작 대조 (LEVELS ' + A.LEVELS.length + '판 verifyBoard + ahaOf): ' + (same ? '일치' : '불일치'));
console.log('');
console.log('## (c) 판 묶음');
['daily_2027.json', 'daily_2028.json', 'campaign_v1.json'].forEach(function (f) {
  var buf = fs.readFileSync(path.join(BOARDS, f));
  console.log(row(f, sizes(buf)));
  if (f === 'daily_2027.json') {
    var j = JSON.parse(buf.toString('utf8'));
    console.log(row(f + ' 재직렬화(공백 0)', sizes(Buffer.from(JSON.stringify(j)))));
    var slim = j.boards.map(function (b) { return [b.date, b.n, b.S, b.target]; });
    console.log(row(f + ' 화면 필드만(date·n·S·target)', sizes(Buffer.from(JSON.stringify(slim)))));
    console.log('판 수 ' + j.boards.length + ' | 1판 평균 gzip ' + (sizes(buf).gzip / j.boards.length).toFixed(1) + ' B');
  }
});
