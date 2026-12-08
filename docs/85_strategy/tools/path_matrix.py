# 9팀 경로 비교 가중 점수표 (팀장 작성, 검수 3회차 Q7 반영판: 66셀 구간표 재대조, 02 4.3 사유표). 표준 라이브러리만
# 점수 1~5: 구간표 = docs/85_strategy/02_business-paths.md 4.2, 셀별 적용 근거 = 02 4.3 '적용 근거' 표
# 실행: python -I path_matrix.py          → 표준 출력만 (파일 덮어쓰기 없음)
#       python -I path_matrix.py --save   → 같은 폴더 path_matrix_output_YYYY-MM-DD.txt
import os, sys
from datetime import date

CRIT = ["수익", "기간", "진입", "자산", "목표C", "유입"]
W = {
    "기본": [20, 10, 15, 15, 20, 20],
    "균등": [17, 17, 17, 17, 16, 16],
    "수익40": [40, 10, 10, 10, 15, 15],
    # 목표C 0 세트 재배분 규칙 2종 (2회차 Q7 공개)
    #  (가) 기존: 목표C 20 → 유입 +10 · 수익 +5 · 기간 +5 (2회차 사용, 근거 = 유입 부재가 2팀 근본 문제)
    #  (나) 비례: 목표C 20 → 나머지 5기준에 기존 가중 비례 (×1.25)
    "목표C0가": [25, 15, 15, 15, 0, 30],
    "목표C0나": [25, 12.5, 18.75, 18.75, 0, 25],
    "유입0": [25, 15, 20, 20, 20, 0],
}
DECISION_SETS = ["기본", "목표C0가", "목표C0나"]   # 판정 세트 3종
# 3회차 Q7: 셀 재대조 변경 = P1 유입 5→4(Poki 선별·CG 심사 = '선정 후 이용자 풀'), P1 목표C 5→3·P0 목표C 5→3
#           (공개 전 E0 선행 = '사람 검증 선행·지표 지연', 03 K5·메인 D6), P5b 수익 2→1 (2013 상위층 값 = 중간 아님 → [미확인])
# 2회차 Q7: 구간표 전 경로 일괄 적용. 변경 = P1 수익 2→1·기간 3→2, P3 수익 2→1, P4 자산 4→3·목표C 3→2·유입 4→3,
#           P5b 수익 1→2, P7 기간 1→2 (기간 [미확인] = 2)
P = {
 "P0 2팀 자체 웹 광고": [1, 4, 4, 5, 3, 1],
 "P1 포털 수익 배분": [1, 2, 3, 4, 3, 4],
 "P2 포털 라이선스": [2, 2, 2, 2, 2, 3],
 "P3 브랜드 후원": [1, 3, 2, 3, 2, 3],
 "P4 퍼즐 신디케이션": [3, 2, 3, 3, 2, 3],
 "P5a 워크북 KDP": [2, 4, 5, 4, 3, 2],
 "P5b 교사 마켓 TPT": [1, 4, 4, 4, 1, 2],
 "P6 프리미엄 Steam": [2, 2, 4, 2, 1, 2],
 "P7 구독 번들": [1, 2, 1, 1, 1, 4],
 "P8 하이브리드 IAP": [1, 1, 1, 2, 1, 1],
 "P9 장르 전환": [1, 1, 1, 1, 1, 1],
}
OLD_P1 = [1, 2, 3, 4, 5, 5]   # 3회차 P1 (유입·목표C 구간표 위반 채점)

def total(s, w): return sum(a * b for a, b in zip(s, w)) / 5
def key(item, w):
    name, s = item
    return (-round(total(s, w), 4), -s[5], -s[4], -s[2], name)
def ranked(Q, w): return sorted(Q.items(), key=lambda kv: key(kv, w))

L = []
def o(t=""): L.append(t)
o("# path_matrix 출력 (UTF-8, 검수 3회차 반영)")
o("- 동점 규칙: 총점 → 유입 → 목표C → 진입 → 경로 번호 오름차순")
o()
wins = {}
for wn, w in W.items():
    o(f"## 가중 {wn} {w}")
    r = ranked(P, w)
    for i, (k, s) in enumerate(r, 1):
        o(f"{i}. {k}: {total(s, w):.2f}")
    wins.setdefault(r[0][0], []).append(wn)
    o()

o("## 1위 횟수 (6세트)")
for k, v in wins.items():
    o(f"- {k}: {len(v)}회 ({', '.join(v)})")
o()

o("## 판정 세트 3종 상위 3개·1~2위 차")
for wn in DECISION_SETS:
    r = ranked(P, W[wn])
    top = [(k, total(s, W[wn])) for k, s in r[:3]]
    o(f"- {wn}: " + " / ".join(f"{k} {v:.2f}" for k, v in top) + f" → 1~2위 차 {top[0][1] - top[1][1]:.2f}")
o()

o("## 수익 하한 열 세트 (수익 = 2.2 하한 열 → 전 경로 1) — 기본 가중")
Q = {k: [1] + v[1:] for k, v in P.items()}
for i, (k, s) in enumerate(ranked(Q, W["기본"])[:5], 1):
    o(f"{i}. {k}: {total(s, W['기본']):.2f}")
o("수익 하한 + 목표C0나:")
for i, (k, s) in enumerate(ranked(Q, W["목표C0나"])[:5], 1):
    o(f"{i}. {k}: {total(s, W['목표C0나']):.2f}")
o()

o("## 참고: 3회차 P1 점수(유입 5·목표C 5, 구간표 위반) 유지 시")
Q = dict(P); Q["P1 포털 수익 배분"] = OLD_P1
for wn in DECISION_SETS:
    r = ranked(Q, W[wn])
    o(f"- {wn}: " + " / ".join(f"{k} {total(s, W[wn]):.2f}" for k, s in r[:3]))
o()

def rank_with(changes, w):
    Q = {k: v.copy() for k, v in P.items()}
    for (k, idx, d) in changes:
        Q[k][idx] = max(1, min(5, Q[k][idx] + d))
    return [(k, total(s, w)) for k, s in ranked(Q, w)[:3]]

cases = [
    ("기준", []),
    ("P1 유입 4→5 (3회차 값 복원)", [("P1 포털 수익 배분", 5, 1)]),
    ("P1 목표C 3→5 (3회차 값 복원)", [("P1 포털 수익 배분", 4, 2)]),
    ("P1 진입 −1", [("P1 포털 수익 배분", 2, -1)]),
    ("P5a 수익 +1", [("P5a 워크북 KDP", 0, 1)]),
    ("P4 자산 3→4 (주간 납품 자동화 인정)", [("P4 퍼즐 신디케이션", 3, 1)]),
    ("P5b·P6 진입 상한 초과 → 조건부 (P5b 4→2, P6 4→3)", [("P5b 교사 마켓 TPT", 2, -2), ("P6 프리미엄 Steam", 2, -1)]),
    ("P1 수익 +2 (G3 실측 100~499 USD/월 확인 시 1→3)", [("P1 포털 수익 배분", 0, 2)]),
    ("P5a 수익 −1 (부수 10부 [추정] → 대용값 처리)", [("P5a 워크북 KDP", 0, -1)]),
]
for wn in DECISION_SETS:
    o(f"## 민감도: {wn} 가중, 상위 3개")
    for label, ch in cases:
        top = rank_with(ch, W[wn])
        o(f"{label}: " + " / ".join(f"{k} {v:.2f}" for k, v in top))
    o()

o("## 사전 필터 (채점 전 적용, 3회차 Q7 재설계 — 사후 도입 명시): 2027-08-31 전 외부 이용자 행동 지표(플레이 시간·D1) 획득 + 상한 안")
FILTER = {"P0 2팀 자체 웹 광고": "✕ 유입 0 → 지표 없음", "P1 포털 수익 배분": "○ Poki Player Fit·CG Basic 500 플레이·D1",
          "P2 포털 라이선스": "✕ 구매자 계약만", "P3 브랜드 후원": "✕ 수주만", "P4 퍼즐 신디케이션": "✕ 계약만",
          "P5a 워크북 KDP": "✕ 판매 수만 (재방문·시간 없음)", "P5b 교사 마켓 TPT": "✕ 판매 수만·상한 초과",
          "P6 프리미엄 Steam": "✕ 상한 초과", "P7 구독 번들": "✕ 초청제", "P8 하이브리드 IAP": "✕ 상한 초과",
          "P9 장르 전환": "✕ 상한 초과"}
for k in P:
    o(f"- {k}: {FILTER[k]}")
o("- 필터 통과 = P1 1개 → C 측정 채널 = P1 (점수 비교 대상 아님), 점수표 = A 재채점용 수익 경로 순위")
o()
o("## 역전 조건 (판정 세트별, P1 − 2위)")
for wn in DECISION_SETS:
    w = W[wn]
    r = ranked(P, w)
    p1 = total(P["P1 포털 수익 배분"], w)
    second = [(k, total(s, w)) for k, s in r if k != "P1 포털 수익 배분"][0]
    gap = p1 - second[1]
    o(f"- {wn}: P1 {p1:.2f} − {second[0]} {second[1]:.2f} = {gap:+.2f} → P1 유입(가중 {w[5]}) 기준 {gap / (w[5]/5):.2f}단계"
      if w[5] else f"- {wn}: gap {gap:+.2f}")

text = "\n".join(L) + "\n"
sys.stdout.reconfigure(encoding="utf-8")
print(text, end="")
if "--save" in sys.argv:
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), f"path_matrix_output_{date.today()}.txt")
    with open(p, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
