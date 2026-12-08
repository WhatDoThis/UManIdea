# -*- coding: utf-8 -*-
"""ux-copy.md 키 재계수 + 시안 COPY 대조 (UI/UX 5부서, 검수 2회차 Q4·Q8)
사용: python -I copy_keys.py <ux-copy.md> <single-screen-flow.html> [출력 txt]
- 표 머리에 '한국어'와 '영어'가 있는 표만 읽음. 첫 열 = `키` (백틱)
- 폐기 = 첫 열에 ~~ 또는 [폐기 / 시험용 = 행에 '출시 제외' / 오류 키 = err.*
- 같은 키가 여러 표에 있으면 1개로 셈 (중복 목록 별도 출력)
외부 요청 0, 표준 라이브러리만
"""
import json, re, sys, hashlib

def rows(md):
    head = None
    for ln_no, line in enumerate(md.splitlines(), 1):
        if not line.startswith('|'):
            head = None; continue
        cells = [c.strip() for c in line.strip().strip('|').split('|')]
        if head is None:
            head = cells; continue
        if set(''.join(cells)) <= set('-: '):
            continue
        if '한국어' not in ' '.join(head) or '영어' not in head:
            continue
        ko_i = next((i for i, h in enumerate(head) if h.startswith('한국어')), None)
        en_i = head.index('영어')
        m = re.search(r'`([a-z][A-Za-z0-9_]*(?:\.[A-Za-z0-9_*]+)+)`', cells[0])
        if not m or ko_i is None:
            continue
        yield ln_no, m.group(1), cells, ko_i, en_i, len(head)

def main():
    md_path, html_path = sys.argv[1], sys.argv[2]
    out = open(sys.argv[3], 'w', encoding='utf-8') if len(sys.argv) > 3 else sys.stdout
    md = open(md_path, encoding='utf-8').read()
    html = open(html_path, encoding='utf-8').read()
    keys, dup = {}, []
    for ln, k, cells, ko_i, en_i, nh in rows(md):
        line = '|'.join(cells)
        dead = '~~' in cells[0] or '[폐기' in cells[0]
        test = '출시 제외' in line
        ko = cells[ko_i] if ko_i < len(cells) else ''
        en = cells[en_i] if en_i < len(cells) else ''
        if k in keys:
            dup.append((k, keys[k]['ln'], ln)); continue
        keys[k] = dict(ln=ln, dead=dead, test=test, ko=ko, en=en, ncol=len(cells), nh=nh)
    live = [k for k, v in keys.items() if not v['dead']]
    dead = [k for k, v in keys.items() if v['dead']]
    test = [k for k in live if keys[k]['test']]
    ship = [k for k in live if not keys[k]['test']]
    err = [k for k in live if k.startswith('err.')]
    m = re.search(r'var COPY = (\{.*?\});\n', html)
    copy = json.loads(m.group(1))
    p = lambda *a: print(*a, file=out)
    p('# ux-copy 키 재계수 + 시안 COPY 대조')
    p('# ux-copy sha256 앞 12자', hashlib.sha256(md.encode('utf-8')).hexdigest()[:12],
      '/ 시안 sha256 앞 12자', hashlib.sha256(open(html_path, 'rb').read()).hexdigest()[:12])
    p('## 1. 계수')
    p('표 행 키(중복 제외) =', len(keys))
    p('폐기 키 =', len(dead), '→', ', '.join(sorted(dead)))
    p('유효 키 =', len(live), '(출시 키', len(ship), '+ 시험용 출시 제외', len(test), ')')
    p('유효 키 중 오류 키 err.* =', len(err))
    p('중복 행 =', len(dup), dup)
    short = [k for k, v in keys.items() if v['ncol'] < v['nh']]
    p('열 누락 행 (머리 열 수 미만) =', len(short), short)
    p('## 2. 시안 COPY 대조 (유효 키 기준, 한·영 원문 비교)')
    p('시안 COPY 키 수 =', len(copy))
    miss = [k for k in live if k not in copy and not k.startswith(('proto.', 'key.'))]
    extra = [k for k in copy if k not in keys]
    deadused = [k for k in copy if k in keys and keys[k]['dead']]
    def norm(s):
        s = re.sub(r'\s*\((?:M\d|해요체|D-\d+)[^)]*\)\s*$', '', s)   # 표 안 주석 제거
        return s.replace('~~', '').strip()
    diff = []
    for k in live:
        if k in copy:
            ko, en = norm(keys[k]['ko']), norm(keys[k]['en'])
            if ko.startswith('`') or ko in ('같음', ''):
                continue
            if copy[k][0] != ko or copy[k][1] != en:
                diff.append((k, copy[k], (ko, en)))
    p('ux-copy 유효 키 중 시안 COPY 없음 (proto.·key. 제외) =', len(miss))
    for k in miss: p('  -', k)
    p('시안 COPY 에만 있음 =', len(extra))
    for k in extra: p('  -', k)
    p('시안이 쓰는 폐기 키 =', len(deadused), deadused)
    p('문구 불일치 =', len(diff))
    for k, a, b in diff:
        p('  -', k, '| 시안', a, '| ux-copy', list(b))

if __name__ == '__main__':
    main()
