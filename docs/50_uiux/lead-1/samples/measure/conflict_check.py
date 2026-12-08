# 충돌 잔존 확인 (UI/UX 부서장 2회차 작성, 2026-12-08) / 검수 3회차 정정: 패턴 13 → 27, 기록 보존 판정(KEEP) 엄격화
# 옛 값·옛 문구가 "현행 값"으로 남았는지 검사. 줄에 폐기·옛·원문·금지 표시가 있으면 기록 보존 줄로 분류
# 실행: python -I conflict_check.py <docs/50_uiux 경로> [출력]
import os, re, sys
root = sys.argv[1]
files = ['_summary.md', '_adoption.md', '_adoption-checklist.md', 'adopted/01_grafts.md',
         'lead-1/user-flows.md', 'lead-1/screen-spec.md', 'lead-1/ux-copy.md', 'lead-1/usability-review.md',
         'lead-1/_summary.md', 'lead-1/samples/_index.md', 'lead-1/samples/wireframes/_gen_wireframes.py']
PAT = {
    'went off': r'went off', '깜빡이는 칸': r'깜빡이는 칸', 'err.save.broken': r'err\.save\.broken',
    'W2 L17 1회': r'L17 1회 "포털', '1,401ms': r'1,401', '옛 원자료 results-2026-12-08.txt': r'results-2026-12-08\.txt',
    '포트 8791': r'8791', '대조 모드': r'대조 모드', '45.16': r'45\.16', '화면 차이 0': r'화면 차이 0',
    '참 100% (조건 없음)': r'참 100%', 'E3 L17·L18': r'L17·L18', '360×700 옛 값 298': r'298 / 45\.5|298 \| 45\.5',
    # 검수 3회차 Q11-2 추가 패턴
    'D-1~D-31': r'D-1~D-31', 'D-1~D-43': r'D-1~D-43', 'W1~W7': r'W1~W7', 'M1~M10': r'M1~M10',
    '노란 테두리 (점선 없음)': r'(?<!점선 )노란 테두리', '오류 25': r'오류 25', '76.0 [확인': r'76\.0 \[확인',
    'err.load.fail 옛 문면': r'연결을 확인하고 새로 고침|판을 불러오지 못했어요', 'C군 1·2·4판': r'1·2·4판|CHAIN` 1~3판',
    '연쇄 칸 45.2 (C군)': r'연쇄[^|]*45\.2|알 판 6×6[^|]*45\.2', 'L17 = 네트워크 끊김만': r'네트워크 끊김만',
    '남은 위험 19건': r'위험 19|19건', '기기 공유 창': r'기기 공유 창|navigator\.share', 'D-21 해소 [확인-실측]': r'D-21[^|]*해소[^|]*129d622c7f15',
}
# 3회차: '→'·'조건'·'분포' 같은 넓은 낱말로 보존 판정하던 규칙 폐기 (미검출 원인, 검수 3회차 R3·R5) → 명시 표지만 인정
KEEP = re.compile(r'\[폐기|폐기→|\(폐기|\[구판|옛 값|옛 문구|옛 기록|옛 "|반증|사실 오류|금지어|원문 열|기록 보존|정정 전|\[폐기\]|당시|\[구판\]|\(옛\)|옛 552|이전 3\)')
out = []; live_total = 0; ALL_LIVE = []
for name, pat in PAT.items():
    live, kept = [], 0
    for f in files:
        p = os.path.join(root, f)
        skip = False
        for i, ln in enumerate(open(p, encoding='utf-8'), 1):
            # 옛→새 기록 표 구간 (01_grafts 2.11 M11 표 · M5 잔존 위치 전수표 · 4장 M1 삭제 위치 전수) = 기록 보존
            if re.match(r'^(### 2\.11|잔존 위치 전수표|## 4\. M1|## 8\. 검수 1회차|금지어 표)', ln): skip = True   # 3회차: _summary 8·9장 = 회차 기록, M5 금지어 표 = 금지 낱말 목록
            elif re.match(r'^(## 3\.|- 확인 방법|## 5\.|## 10\.|### 2\.6)', ln): skip = False
            if re.search(pat, ln):
                if skip: kept += 1; continue
                if KEEP.search(ln): kept += 1
                else: live.append(f'{f}:{i}')
    live_total += len(live); ALL_LIVE.extend(name + ' @ ' + x for x in live)
    out.append(f'{name}\t현행 잔존 {len(live)}\t기록 보존 {kept}\t' + ' '.join(live[:8]))
out.append(f'합계 현행 잔존 = {live_total}')
txt = '\n'.join(out)
if len(sys.argv) > 2:
    NL = chr(10)
    open(sys.argv[2], 'w', encoding='utf-8').write('# 충돌 잔존 확인 2026-12-08 (검수 3회차 정정 뒤, 패턴 27, 엄격 판정)' + NL + txt + NL + NL.join('LIVE ' + x for x in ALL_LIVE) + NL)
print(txt.encode('utf-8', 'replace').decode('utf-8'))
