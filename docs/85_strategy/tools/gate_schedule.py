# 9팀 관문 소유자 시간 내역·버퍼·주당 시간별 기한표 (검수 3회차 Q5·Q8·Q9 + 메인 D3 + D12-2·D12-5·D12-8 반영). 표준 라이브러리만
# 실행: python -I gate_schedule.py            → 표준 출력(stdout)만, 파일 덮어쓰기 없음
#       python -I gate_schedule.py --save     → 같은 폴더 gate_schedule_output_YYYY-MM-DD.txt (실행일, UTF-8)
# 입력 근거: docs/85_strategy/03_strategy-verdict.md 4.2 (전부 [추정], 출처는 문서 표기)
# 단위 규칙 (2회차 Q9): 소유자 h = 소유자 본인 노동(검토·플레이·지시·외부 행위·보고 읽기)만.
#                       8팀·6부서 에이전트 구현 = 소유자 h 0 (별도 '에이전트 작업 주'로 기록)
import os, sys, math
from datetime import date, timedelta

L = []
def o(t=""): L.append(t)

CAP = {"G1": 8, "G2": 40, "G3": 40}          # 단독 상한 (h), 누계 88
CAP_TOTAL = sum(CAP.values())
WEEK_REPORT = 0.25                             # 주간 보고 읽기 h/주, 전 관문 단일값 [추정: CLAUDE.md 5장 15줄 요약 1건 = 15분]
COORD = 0.25                                   # 외부 참가자 1인당 일정 조율·이동 h 기준값 [추정: 연락 2~3회] → 6장 민감도 0/0.5/1.0
DEPT_REVIEW = 1.5                              # G2 4·5·6부서 사양·샘플 검토 3건 × 0.5 h [추정]
E0_MIN = 28                                    # E0 3군 1인 28분 (1팀 05_verdict 6.2)
E0_0_MIN = 14                                  # E0-0 1인 14분 (1팀 실측, D12-2: 9팀 12분 추정 대체)
OWNER_PER_AGENT_WEEK = 2.0                     # 덧칠+ 에이전트 작업 주당 소유자 검토·플레이·지시 h [추정]
AGENT_WEEKS = (5.0, 7.5)                       # 1팀 04 6.1 안1 '1인 작업 주' → 9팀 정의: 에이전트 작업 주

DOMAIN, GCRB_EXP, GCRB_CAP = 11.81, round(45000 / 1317, 2), round(90000 / 1317, 2)   # USD (baseline 3장)
CASH_CAP = round(DOMAIN + GCRB_CAP, 2)         # 80.15 (D8)
IMPL_END, FREEZE = date(2027, 2, 22), date(2027, 2, 23)   # D12-8: 구현 종료 = 동결 전날, 제출본 = 동결본
E0_1 = (date(2027, 2, 23), date(2027, 3, 9))   # D12-8: E0 1차 외부 (동결본 사용)
TAIL_DAYS = (date(2027, 3, 29) - IMPL_END).days   # 구현 종료 → G2 종료 = 35일 (E0 1차 15일 + S2 예비·GCRB 필증 03-16·제출 준비)

def e0(n, minutes, recruit, prep):
    return round(n * minutes / 60 + recruit + prep, 2)

rev = (AGENT_WEEKS[0] * OWNER_PER_AGENT_WEEK, AGENT_WEEKS[1] * OWNER_PER_AGENT_WEEK)

def build(coord):
    G1 = [(f"E0-0 진행 6명 × {E0_0_MIN}분", 6 * E0_0_MIN / 60, 6 * E0_0_MIN / 60), ("E0-0 모집 6명(비중복)", 2.0, 2.0),
          ("E0-0 준비·기록", 0.75, 0.75), (f"E0-0 참가자 조율 6명 × {coord}", 6 * coord, 6 * coord),
          (f"보고 읽기 4주 × {WEEK_REPORT}", 4 * WEEK_REPORT, 4 * WEEK_REPORT)]
    E0_6 = e0(6, E0_MIN, 2.0, 0.75) + 6 * coord
    G2 = [("덧칠+ 소유자 검토·플레이·지시 (에이전트 작업 5.0~7.5주 × 2 h)", rev[0], rev[1]),
          ("포털 SDK(Poki)·연속 판·로딩: 소유자 연동 확인 (구현 = 8팀 에이전트)", 2, 2),
          (f"E0 1차 6명 (6 × 28분 + 모집 2.0 + 준비 0.75 + 조율 6 × {coord})", E0_6, E0_6),
          (f"관리(보고 읽기 12주 × {WEEK_REPORT})", 12 * WEEK_REPORT, 12 * WEEK_REPORT),
          ("4·5·6부서 사양·샘플 검토 3건 × 0.5", DEPT_REVIEW, DEPT_REVIEW)]
    G2_COND = [("S2 재검사 새 6명 (S2 1차 실패 시만, 조율 포함)", E0_6, E0_6)]
    G3_REJ = [("Poki 계정·제출·대응", 2, 2), ("Poki 플레이테스트 녹화 10개 시청 + Player Fit 확인", 1, 1),
              ("CG·GD SDK 소유자 연동 확인 (구현 = 8팀)", 2, 2), ("CG·GD 계정·제출 2 × 2", 4, 4),
              ("지급 수단·세금 정보 등록", 1, 1), ("E0 2차 6명(누적 12명, 조율 포함)", E0_6, E0_6),
              (f"지표 확인·보고 22주 × {WEEK_REPORT} (2027-03-29~08-31)", 22 * WEEK_REPORT, 22 * WEEK_REPORT),
              (f"K9 감시 13주 × {WEEK_REPORT} (2027-09-01~11-30)", 13 * WEEK_REPORT, 13 * WEEK_REPORT)]
    G3_ACC = [("Poki 계정·제출·대응", 2, 2), ("Poki 플레이테스트 녹화 10개 시청 + Player Fit 확인", 1, 1),
              ("지급 수단·세금 정보 등록", 1, 1), ("E0 2차 6명(누적 12명, 조율 포함)", E0_6, E0_6),
              (f"지표 확인·보고 22주 × {WEEK_REPORT} (2027-03-29~08-31)", 22 * WEEK_REPORT, 22 * WEEK_REPORT),
              (f"K6P 감시 13주 × {WEEK_REPORT} (2027-09-01~11-30)", 13 * WEEK_REPORT, 13 * WEEK_REPORT)]
    E0_3 = e0(12, E0_MIN, 4.0, 1.5) + 12 * coord   # E0 3차 12명(누적 24명): K-C 경계 시만
    return G1, G2, G2_COND, G3_REJ, G3_ACC, E0_3

def s(items, i): return round(sum(x[i] for x in items), 2)
G1, G2, G2_COND, G3_REJ, G3_ACC, E0_3 = build(COORD)
o("# gate_schedule 출력 (UTF-8, 검수 3회차·메인 결정 D3·D12-2·D12-5·D12-8 반영)")
o(f"- 단위: 소유자 h (에이전트 구현 = 0). 상한 G1 {CAP['G1']} / G2 {CAP['G2']} / G3 {CAP['G3']} / 누계 {CAP_TOTAL} (단일값)")
o(f"- 단일 단가: 보고 읽기 {WEEK_REPORT} h/주 (전 관문), 참가자 조율 {COORD} h/인 (기준), 부서 검토 {DEPT_REVIEW} h (G2)")
o(f"- 현금 (D8·D12-5): 상한 {CASH_CAP} USD = 도메인 {DOMAIN} + GCRB 수수료 상한 90,000원 ({GCRB_CAP}) / 기대 {DOMAIN + GCRB_EXP:.2f} = 도메인 + 45,000원 ({GCRB_EXP}), 환율 1,317원/USD. 지출 시점 = G2 (GCRB 신청 = 빌드 동결 {FREEZE})")
o()
o("## 1. 시간 내역 (소유자 h)")
for name, items in (("G1", G1), ("G2", G2), ("G2 조건부", G2_COND), ("G3 Poki 거절 분기", G3_REJ),
                    ("G3 Poki 채택 분기", G3_ACC)):
    o(f"### {name}: {s(items,1):.2f}~{s(items,2):.2f}")
    for n, a, b in items:
        o(f"- {n}: {a}" + (f"~{b}" if a != b else ""))
o(f"### G3 조건부: E0 3차 12명 (12 × 28분 + 모집 4.0 + 준비 1.5 + 조율 12 × {COORD}) = {E0_3:.2f}")
o()

o("## 2. 관문별 버퍼 (단독 상한 기준)")
g1 = (s(G1, 1), s(G1, 2)); g2 = (s(G2, 1), s(G2, 2)); g2c = s(G2_COND, 2)
o(f"- G1: {g1[1]:.2f} / {CAP['G1']} → 버퍼 {CAP['G1'] - g1[1]:.2f}")
o(f"- G2: 확정 {g2[0]:.2f}~{g2[1]:.2f}, S2 재검사 포함 {g2[0]+g2c:.2f}~{g2[1]+g2c:.2f} / {CAP['G2']}"
  f" → 버퍼 {CAP['G2'] - g2[1] - g2c:.2f}~{CAP['G2'] - g2[0]:.2f}")
for name, g3 in (("거절", G3_REJ), ("채택", G3_ACC)):
    v = s(g3, 2)
    o(f"- G3 Poki {name}: 확정 {v:.2f}, E0 3차 포함 {v + E0_3:.2f} / {CAP['G3']} → 버퍼 {CAP['G3'] - v - E0_3:.2f}~{CAP['G3'] - v:.2f}")
o()
o("## 3. 누계 (상한 88 h)")
for name, g3 in (("Poki 거절", G3_REJ), ("Poki 채택", G3_ACC)):
    lo = g1[0] + g2[0] + s(g3, 1); hi = g1[1] + g2[1] + s(g3, 2)
    full = hi + g2c + E0_3
    o(f"- {name}: 확정 {lo:.2f}~{hi:.2f} → 버퍼 {CAP_TOTAL-hi:.2f}~{CAP_TOTAL-lo:.2f} / 조건부 전부 포함 최대 {full:.2f} → 버퍼 {CAP_TOTAL-full:.2f}")
o()

o("## 4. 민감도: 에이전트 구현 실패 → 소유자 직접 구현 (1팀 '1인 작업 주' 해석)")
for hpw in (12, 40):
    a, b = AGENT_WEEKS[0] * hpw, AGENT_WEEKS[1] * hpw
    tot_lo = g1[1] + (g2[1] - rev[1]) + a + 20 + s(G3_REJ, 2) + 16
    tot_hi = g1[1] + (g2[1] - rev[1]) + b + 20 + s(G3_REJ, 2) + 16
    o(f"- 주당 {hpw} h 해석: 덧칠+ {a:.0f}~{b:.0f} h + SDK 20 + 16 → 누계 {tot_lo:.1f}~{tot_hi:.1f} h > 88 → K10 발동(중단)")
o()

o("## 5. 주당 시간별 기한표")
o(f"- 소유자 h 기한 식: 착수일 + ceil(누계 소유자 h ÷ (주당 h − {WEEK_REPORT})) 주  ({WEEK_REPORT} = 주간 보고 읽기, 관리 행)")
o(f"- G2 구현 종료 = 2027-01-04 + max(에이전트 구현 7주 (D12-8 고정 {IMPL_END}), ceil(G2 상한 40 ÷ (주당 h − {WEEK_REPORT}))) 주 → 다음 날 빌드 동결·GCRB 신청")
o(f"- G2 종료 = 구현 종료 + {TAIL_DAYS}일 (D12-8 기준: 동결 {FREEZE} → E0 1차 {E0_1[0]}~{E0_1[1]} → S2 예비·GCRB 필증 2027-03-16 → G2 종료 2027-03-29). 구현 종료가 밀리면 같은 간격 평행 이동 [추정]")
o("- K5 최종 = G2 종료일 (E0 1차·S2 재검사 = G2 안), Poki 제출 = K5 미발동 확정 다음 날 (K5 판정 전 제출 금지)")
o("- K6P(a) = Poki 제출 + 7일 / K6 = Poki 제출 + 30일")
o("- K4a = G2 시작 + 5주(에이전트 작업 하한 5.0) / K4b = 구현 종료일 (D12-8: 7주, 에이전트 상한 7.5주보다 0.5주 짧음) / K4c = 덧칠+ 소유자 검토 누계 > 15 h")
o("- K7·K8 = K6 + CG 심사 30일 [추정] + CG·GD SDK 에이전트 구현 7일 [추정] + Basic 21일 + 확인 3일")
o("- K9 = K7·K8 + Full Launch 선정 대기 30일 [추정] + 92일")
G2S = date(2027, 1, 4)
def add_w(d, w): return d + timedelta(weeks=w)
o()
o("| 주당 h | K4a | K4b = 구현 종료 | 동결·GCRB 신청 | K4c 도달(주) | G2 종료 = K5 최종 | K6P(a) | K6 | K7·K8 최종 | K9 최종 |")
o("|---:|---|---|---|---:|---|---|---|---|---|")
rows = {}
for hpw in (4, 8, 10, 12):
    eff = hpw - WEEK_REPORT
    impl_w = max(7, math.ceil(CAP["G2"] / eff))
    impl_end = add_w(G2S, impl_w)                       # 2027-01-04 + 7주 = 2027-02-22 (D12-8)
    k4a, k4b = add_w(G2S, 5), impl_end
    k4c = math.ceil(rev[1] / eff)
    g2e = impl_end + timedelta(days=TAIL_DAYS)
    k6 = g2e + timedelta(days=1 + 30)
    k78 = k6 + timedelta(days=30 + 7 + 21 + 3)
    k9 = k78 + timedelta(days=30 + 92)
    rows[hpw] = (g2e, k6, k78, k9)
    k6pa = g2e + timedelta(days=1 + 7)
    o(f"| {hpw} | {k4a} | {k4b} | {k4b + timedelta(days=1)} | {k4c} | {g2e} | {k6pa} | {k6} | {k78} | {k9} |")
o()
mx78 = max(r[2] for r in rows.values()); mx9 = max(r[3] for r in rows.values())
o(f"- K6P(a) 최댓값 {max(r[0] for r in rows.values()) + timedelta(days=8)} / K5 최댓값 = G2 종료 최댓값 {max(r[0] for r in rows.values())}")
o(f"- K7·K8 최댓값 {mx78} ≤ C 판정 상한 2027-08-31: {'성립' if mx78 <= date(2027, 8, 31) else '불성립'}")
o(f"- K9 최댓값 {mx9} ≤ 2027-11-30: {'성립' if mx9 <= date(2027, 11, 30) else '불성립'}")
o("- K1 연장 1주 시: 모든 이벤트 날짜 +7일, 최종 상한일(2027-08-31·2027-11-30)은 고정")
for hpw, r in rows.items():
    o(f"  - {hpw} h/주 + 연장: K7·K8 {r[2] + timedelta(days=7)} / K9 {r[3] + timedelta(days=7)}"
      + ("  → K9 최종 상한 초과 = 2027-11-30 에 미달로 판정" if r[3] + timedelta(days=7) > date(2027, 11, 30) else ""))
o()
o("## 6. 2027 최저임금 민감도 — 단일 정의: G1 h = 2026분(10,320 원), G2·G3 h = 2027분(10,700 원)")
FX = 1317
def wage_usd(h26, h27, w27): return h26 * 10320 / FX + h27 * w27 / FX
for name, a26, a27 in (("상한 88 h (G1 8 / G2+G3 80)", CAP["G1"], CAP["G2"] + CAP["G3"]),
                       ("Poki 거절 확정 상한", g1[1], g2[1] + s(G3_REJ, 2)),
                       ("Poki 거절 조건부 포함 최대", g1[1], g2[1] + g2c + s(G3_REJ, 2) + E0_3)):
    b = wage_usd(a26, a27, 10320); a = wage_usd(a26, a27, 10700)
    o(f"- {name}: 2026 {a26:.2f} h + 2027 {a27:.2f} h → 10,320 일괄 {b:,.2f} USD / 2027분 10,700 {a:,.2f} USD (+{a-b:,.2f})")
o()

o("## 7. 참가자 조율 h 민감도 (h/인) → 관문 상한·누계 88 h 초과 여부")
o("| 조율 h/인 | G1 (상한 8) | G2 확정 최대 / S2 포함 (상한 40) | G3 거절 확정 / 3차 포함 (상한 40) | 누계 거절 조건부 전부 | 초과 처리 |")
o("|---:|---:|---|---|---:|---|")
for c in (0, 0.25, 0.5, 1.0):
    a1, a2, a2c, a3, _, a3c = build(c)
    x1 = s(a1, 2); x2 = s(a2, 2); x2c = x2 + s(a2c, 2); x3 = s(a3, 2); x3c = x3 + a3c
    tot = x1 + x2c + x3c
    act = []
    if x1 > CAP["G1"]: act.append("G1 초과 → K3 발동")
    if x2c > CAP["G2"]: act.append(f"G2 S2 포함 {x2c - CAP['G2']:.2f} h 초과 → 메인 보고, G3 상한에서 차감")
    if x3c > CAP["G3"]: act.append("G3 3차 포함 초과 → E0 3차 미실행(K-C 경계 = 판정 보류)")
    if x1 + x2 + x3 > CAP_TOTAL: act.append("확정만으로 88 초과 → K10")
    o(f"| {c} | {x1:.2f} | {x2:.2f} / {x2c:.2f} | {x3:.2f} / {x3c:.2f} | {tot:.2f} | {'; '.join(act) if act else '초과 없음'} |")

text = "\n".join(L) + "\n"
sys.stdout.reconfigure(encoding="utf-8")
print(text, end="")
if "--save" in sys.argv:
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), f"gate_schedule_output_{date.today()}.txt")
    with open(p, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
