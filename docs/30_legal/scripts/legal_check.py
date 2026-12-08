"""3팀 법률 문서 일관성 검사 (읽기 전용). 사용: python -I legal_check.py <docs/30_legal 경로>
검사: 위험 대장 집계(등급·상태·범위), 관문 통과 불가 목록, 금지 문자열(단독 [확인] 태그 포함), 문서 머리 최종 반영일, 요약 수치 대조.
인자 생략 시 이 스크립트 상위 폴더(docs/30_legal)를 사용."""
import re, sys, os, collections
sys.stdout.reconfigure(encoding='utf-8')
root = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
reg = open(os.path.join(root, '04_risk-register.md'), encoding='utf-8').read().split('\n')

STATES = ['제거', '이행 필요', '결정 대기(내부)', '닫힘', '수용', '보류']
PAYMENT = {'CON-01','CON-02','CON-03','CON-08','CON-10','CON-11','BIZ-02','BIZ-03','PAY-02','PAY-03','PAY-05'}

rows = []
for l in reg:
    m = re.match(r'\| ((?:IP|TM|LIC|PRV|CON|RAT|PRB|BIZ|STR|PAY|PTL)-\d+[ab]?) \|', l)
    c = l.split('|')
    if m and len(c) >= 12 and re.search(r'\d×\d=\d', c[4]):
        rid = m.group(1); cc = c[3].strip(); score = c[4]; res = c[8].strip(); st = c[9].strip()
        val = int(re.search(r'=(\d)', score).group(1))
        grade = 'A' if val >= 6 else ('B' if val >= 3 else 'C')
        state = next((s for s in STATES if st.startswith(s)), '??' + st)
        rv = re.search(r'=(\d)', res); rval = int(rv.group(1)) if rv else int(res) if res.isdigit() else -1
        concept, chan = (cc.split('·', 1) + [''])[:2]
        if concept.startswith('C1'): scope = 'C1 제외 (D4)'
        elif rid in PAYMENT: scope = '결제 범위 밖 (D2)'
        elif not re.search(r'전|웹|해외|저장소', chan): scope = '앱 보류 (D2)'
        else: scope = '현행'
        rows.append(dict(id=rid, val=val, grade=grade, state=state, res=rval, scope=scope,
                         block='**차단**' in score, tentative='잠정 잔여' in st))

ids = [r['id'] for r in rows]
dup = [k for k, v in collections.Counter(ids).items() if v > 1]
print('== 1. 위험 대장 집계')
print('행 수:', len(rows), '/ 중복 ID:', dup or '없음')
print('등급:', dict(collections.Counter(r['grade'] for r in rows)))
print('상태:', {s: sum(r['state'] == s for r in rows) for s in STATES}, '/ 미정의 상태:', [r['id'] for r in rows if r['state'].startswith('??')] or '없음')
print('차단급:', sum(r['block'] for r in rows), '=', '·'.join(r['id'] for r in rows if r['block']))
print('잠정 잔여 표기:', '·'.join(r['id'] for r in rows if r['tentative']))
print('범위:', dict(collections.Counter(r['scope'] for r in rows)))
for sc in ['C1 제외 (D4)', '앱 보류 (D2)', '결제 범위 밖 (D2)']:
    print(' ', sc, ':', '·'.join(r['id'] for r in rows if r['scope'] == sc))
for s in STATES:
    print('  상태', s, ':', '·'.join(r['id'] for r in rows if r['state'] == s))

def gate_fail(r):
    return (r['state'] in ('이행 필요', '결정 대기(내부)') and r['res'] >= 6) or (r['state'] == '보류' and r['res'] >= 6)
print('== 2. 관문 통과 불가 (잔여 6 이상 미해소)')
allf = [r for r in rows if gate_fail(r)]
print('전체:', len(allf), '=', '·'.join(f"{r['id']}({r['res']},{r['state']})" for r in allf))
cur = [r for r in allf if r['scope'] == '현행']
print('현행 범위:', len(cur), '=', '·'.join(f"{r['id']}({r['res']})" for r in cur))
print('차단급 수용 (메인 수용 기록 필요):', '·'.join(r['id'] for r in rows if r['block'] and r['state'] == '수용'))
print('현행 범위 차단급:', '·'.join(r['id'] for r in rows if r['block'] and r['scope'] == '현행'))

print('== 3. 금지 문자열 (5개 문서 + 요약·채점표)')
docs = ['01_ip-review.md','02_privacy-and-consumer.md','03_distribution-compliance.md','04_risk-register.md','05_web-portal-and-similarity.md','_summary.md']
pats = {'→ 없음': r'→ 없음', '미닫힘 상태행': r'^\| 미닫힘 \|', '변형 태그': r'\[확인-원문: 팀원·팀장\]|\[확인-원문: 팀장 재열람\]|\[확인·2차', '"2차 개정"': r'2차 개정', '비공개 링크(대안)': r'또는 비공개 링크|비공개 설정 시 0|비공개 링크 \|',
        # 검수 4회차 C3: 6종 밖 단독 [확인] 태그 (정의 줄 '[확인] = ' 은 제외)
        '단독 [확인]': r'\[확인\](?! =)'}
for d in docs:
    t = open(os.path.join(root, d), encoding='utf-8').read().split('\n')
    res = {k: sum(1 for l in t if re.search(p, l)) for k, p in pats.items()}
    print(f'{d}: ' + ', '.join(f'{k}={v}' for k, v in res.items()))
print('== 4. 문서 머리 최종 반영일')
for d in docs:
    head = '\n'.join(open(os.path.join(root, d), encoding='utf-8').read().split('\n')[:8])
    m = re.findall(r'최종 반영일 (\d{4}-\d{2}-\d{2})', head)
    print(f'{d}: {m or "없음"}')

print('== 5. 요약 수치 ↔ 대장 계산 대조 (04 0.4·_summary 결론)')
g = collections.Counter(r['grade'] for r in rows); s = {x: sum(r['state'] == x for r in rows) for x in STATES}
cur_block = sum(r['block'] and r['scope'] == '현행' for r in rows)
claims = {'위험 %d건' % len(rows): [r'위험 \*\*%d건\*\*' % len(rows), r'위험 %d건' % len(rows)],
          'A %d' % g['A']: [r'A %d(?!\d)' % g['A']], '차단급 %d' % sum(r['block'] for r in rows): [r'차단급 %d' % sum(r['block'] for r in rows)],
          '현행 차단급 %d' % cur_block: [r'현행 차단급 %d|차단급 %d건 \(현행 %d\)' % (cur_block, sum(r['block'] for r in rows), cur_block)],
          '관문 통과 불가 %d' % len(cur): [r'관문 통과 불가 %d건' % len(cur)],
          '제거 %d' % s['제거']: [r'제거 %d(?!\d)' % s['제거']], '보류 %d' % s['보류']: [r'보류 %d(?!\d)' % s['보류']]}
for d in ['04_risk-register.md', '_summary.md']:
    t = open(os.path.join(root, d), encoding='utf-8').read()
    print(d + ': ' + ', '.join(f"{k}={'있음' if any(re.search(p, t) for p in v) else '없음'}" for k, v in claims.items()))
