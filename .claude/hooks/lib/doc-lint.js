// 문서 형식 점검기 (표준 골격: structured-doc-writing-standard/references/doc-skeleton.md)
// 사용: node .claude/hooks/lib/doc-lint.js <파일.md> [...]   → 파일별 PASS/FAIL 과 위반 목록
// 모듈: require('./doc-lint').lint(text) → { score, total, fails: [{id, msg, line}] }
const fs = require('fs');

function lint(text) {
  const lines = text.replace(/^﻿/, '').split(/\r?\n/);
  const fails = [];
  const add = (id, msg, line) => fails.push({ id, msg, line: line || 0 });
  let inCode = false;
  const body = [];            // 코드블록 밖 줄만
  lines.forEach((l, i) => {
    if (/^\s*```/.test(l)) { inCode = !inCode; return; }
    if (!inCode) body.push({ l, n: i + 1 });
  });
  const heads = body.filter(x => /^#{1,6} /.test(x.l));
  const has = re => body.some(x => re.test(x.l));

  // L1 제목 1개, 첫 줄
  const h1 = heads.filter(x => /^# /.test(x.l));
  if (h1.length !== 1 || !/^# /.test(lines[0] || '')) add('L1', '첫 줄에 # 제목 1개 필요');
  // L2 문서 정보 표
  const top = lines.slice(0, 14).join('\n');
  for (const k of ['문서 ID', '상태', '대상 독자', '정본 범위', '최종 수정일'])
    if (!top.includes(`| ${k} |`)) add('L2', `문서 정보 표에 "${k}" 행 없음`);
  // L3~L5 필수 장
  if (!has(/^## 한눈에 보기\s*$/)) add('L3', '"## 한눈에 보기" 없음');
  if (!has(/^## 용어\s*$/)) add('L4', '"## 용어" 없음');
  if (!has(/^## 변경 이력\s*$/)) add('L5', '"## 변경 이력" 없음');
  // L6 제목 단계 건너뜀
  let prev = 0;
  for (const h of heads) {
    const lv = h.l.match(/^#+/)[0].length;
    if (prev && lv > prev + 1) add('L6', `제목 단계 건너뜀 (${prev} → ${lv})`, h.n);
    prev = lv;
  }
  // L7 가운뎃점·빗금 나열 (한 줄에 2개 이상)
  for (const x of body) {
    const s = x.l.replace(/`[^`]*`/g, '').replace(/\]\([^)]*\)/g, ']').replace(/https?:\S+/g, '');
    if ((s.match(/·/g) || []).length >= 2) add('L7', '가운뎃점 나열 → 번호 목록 또는 <br> 줄바꿈', x.n);
    else if ((s.match(/ \/ /g) || []).length >= 2) add('L7', '빗금 나열 → 번호 목록 또는 <br> 줄바꿈', x.n);
  }
  // L8 서술 문단 4줄 이상
  let run = 0;
  for (const x of body) {
    const prose = x.l.trim() && !/^(\s*([-*>|#]|\d+[.)]|[a-z][.)])|\s*<)/.test(x.l);
    run = prose ? run + 1 : 0;
    if (run === 4) add('L8', '서술 4줄 이상 연속 → 목록·표로 분해', x.n);
  }
  // L9 한 줄에 번호 항목 여러 개
  for (const x of body) {
    if (/^\s*\|/.test(x.l)) continue;
    if (/\b1\) .*\b2\) /.test(x.l)) add('L9', '번호 항목은 줄마다 1개', x.n);
  }
  // L10 한눈에 보기 3항목
  const idx = body.findIndex(x => /^## 한눈에 보기\s*$/.test(x.l));
  if (idx >= 0) {
    let c = 0;
    for (let i = idx + 1; i < body.length && !/^## /.test(body[i].l); i++) if (/^\d\) /.test(body[i].l)) c++;
    if (c < 3) add('L10', '한눈에 보기는 1) 무엇 2) 결론 3) 할 일 3항목');
  }
  // L11 용어 표 2행 이상
  const ti = body.findIndex(x => /^## 용어\s*$/.test(x.l));
  if (ti >= 0) {
    let rows = 0;
    for (let i = ti + 1; i < body.length && !/^## /.test(body[i].l); i++) if (/^\|/.test(body[i].l) && !/^\|[\s:|-]+\|$/.test(body[i].l)) rows++;
    if (rows < 3) add('L11', '용어 표에 낯선 단어 2개 이상 풀이');
  }
  // L12 흐름도 노드 9개 이내 (코드블록 안 mermaid 를 따로 읽음)
  let mer = null;
  lines.forEach((l, i) => {
    if (/^\s*```mermaid/.test(l)) { mer = { ids: new Set(), n: i + 1 }; return; }
    if (mer && /^\s*```/.test(l)) { if (mer.ids.size > 9) add('L12', `흐름도 노드 ${mer.ids.size}개 → 9개 이내로 분리`, mer.n); mer = null; return; }
    if (mer) for (const m of l.matchAll(/\b([A-Za-z][A-Za-z0-9_]*)\s*(?:\(\[|\[|\{)/g)) mer.ids.add(m[1]);
  });
  const total = 12;
  const failedIds = new Set(fails.map(f => f.id));
  return { score: total - failedIds.size, total, fails };
}

module.exports = { lint };

if (require.main === module) {
  let bad = 0;
  for (const f of process.argv.slice(2)) {
    let r;
    try { r = lint(fs.readFileSync(f, 'utf8')); } catch (e) { console.log(`SKIP ${f} (${e.code || e.message})`); continue; }
    console.log(`${r.fails.length ? 'FAIL' : 'PASS'} ${r.score}/${r.total} ${f}`);
    for (const x of r.fails.slice(0, 12)) console.log(`  ${x.id}${x.line ? ' L' + x.line : ''}: ${x.msg}`);
    if (r.fails.length) bad++;
  }
  process.exit(bad ? 1 : 0);
}
