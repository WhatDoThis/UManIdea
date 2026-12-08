# 9팀 1차 목표 EV·관문형 결정 나무·후회 계산 (검수 4회차 Q1·Q3·Q5·Q6·Q7·Q11 + 메인 D1~D7 + D12-2·D12-5·D12-8 반영). 표준 라이브러리만
#       python -I -B goal_ev.py --cash 45.98      → 현금 직접 지정 (기본 = 상한 80.15)
# 실행: python -I -B goal_ev.py                 → 표준 출력만 (파일 덮어쓰기 없음)
#       python -I -B goal_ev.py --save          → 같은 폴더 goal_ev_output_YYYY-MM-DD.txt
#       python -I -B goal_ev.py --pg1 0.7       → p(G1) 직접 지정 (G1 결과 반영 재판정용)
#       python -I -B goal_ev.py --j3 4          → E0-0 6명 중 J3 ≥ 4 인원 수 → p(G1) 변환 (부록 C 식)
# 입력 근거: docs/85_strategy/01_primary-goal.md 4.2 / 03 4.2 / tools/gate_schedule_output.txt
# 단일 h 정의 (3회차 치명 ①): A·B·C 모두 소유자 h = 검토·플레이·지시·외부 행위·보고 읽기, 에이전트 구현 = 0
# 4회차 치명 ①: V1 = 웹 포털 단가(메인 D2), 앱 포함 혼합 단가 = 민감도 행만. 2팀 import 실패 = 종료 코드 2 (조용한 대체 금지)
import os, sys, math, hashlib, importlib.util
from datetime import date, datetime

sys.dont_write_bytecode = True
sys.stdout.reconfigure(encoding="utf-8")

def _arg(name, cast):
    if name in sys.argv:
        i = sys.argv.index(name)
        try:
            return cast(sys.argv[i + 1])
        except (IndexError, ValueError):
            sys.stderr.write(f"인자 오류: {name} 값 필요\n"); sys.exit(3)
    return None

WAGE, WAGE27, FX = 10320, 10700, 1317      # 원/h 2026 / 2027(2027분만 적용) / 원/USD
R = WAGE / FX                               # 7.836 USD/h
DOMAIN, GCRB_EXP, GCRB_CAP = 11.81, round(45000 / FX, 2), round(90000 / FX, 2)   # baseline 3장: 도메인 / GCRB 45,000원 기대 / 90,000원 상한
CASH_CAP, CASH_EXP = round(DOMAIN + GCRB_CAP, 2), round(DOMAIN + GCRB_EXP, 2)    # 80.15 (D8) / 45.98
CASH = _arg("--cash", float) or CASH_CAP     # USD 현금 (2027-08-31까지 상한, D12-5 상한 기준 계상)
MON = 24
EUR_USD = 1.086645                          # x-rates 2026-12-07 15:48 UTC [확인: 열람 2026-12-08] → 100 EUR 임계 USD 환산

# V1 = DAU 1만 월 수령 수익 (USD/월). 2팀 4회차 판정 모델 portal_model.py 의 수령 비율 r(기준 0.5)을
#      revenue_model.ad_rev 웹 노출 구조(전면·보상형·배너, 채움률, 7일차 계수)에 적용 = 웹만·수령 후 단가
_T = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "20_business", "tools"))
def _load(name):
    path = os.path.join(_T, name + ".py")
    spec = importlib.util.spec_from_file_location("t2_" + name, path)
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
    with open(path, "rb") as fh:
        sha = hashlib.sha256(fh.read()).hexdigest()
    mt = datetime.fromtimestamp(os.path.getmtime(path)).strftime("%Y-%m-%d %H:%M:%S")
    return mod, sha, mt
try:
    _pm, SHA_PM, MT_PM = _load("portal_model")
    _rm, SHA_RM, MT_RM = _load("revenue_model")
    R_PORTAL = _pm.R_SHARE[1]
    _web_r = {c: _rm.ad_rev(c, 1, {"web_payout": R_PORTAL})["web"] * 10000 * 30 for c in ("A", "B")}
    V1 = round(max(_web_r.values()), 2)
    V1_WEB = round(max(_rm.ad_rev(c, 1)["web"] for c in ("A", "B")) * 10000 * 30, 2)        # 웹만, 수령 0.68 (2팀 E30 가정)
    V1_MIX = round(max(_rm.ad_rev(c, 1)["mix"] for c in ("A", "B")) * 10000 * 30, 2)        # 혼합(앱 포함) = D2 위반, 민감도만
    V1_LOW = round(max(_rm.ad_rev(c, 0)["mix"] for c in ("A", "B")) * 10000 * 30, 2)        # 2팀 비관 시나리오 혼합 (하한 대용)
    V1_RPP = round(_pm.rpp(1) / 1000 * 10000 * 30, 2)                                         # portal RPP × 1 플레이/DAU/일 [추정] (상한 대용)
    M12_2T = _pm.need_plays(_pm.month_cost(months=12), _pm.rpp(1))                            # 2팀 P2 M=12 기준 189,628
    M12_9T = _pm.need_plays(_pm.month_cost(months=12, cash=False), _pm.rpp(1))                  # 도메인 제외 (9팀 R6 식)
except Exception as e:  # noqa
    sys.stderr.write(f"2팀 import 실패({type(e).__name__}: {e}) → 종료 코드 2, 3회차 값 대체 금지\n")
    sys.exit(2)
V1_SRC = (f"웹만·수령 후: revenue_model 웹 노출 구조 × portal_model r {R_PORTAL} (A {_web_r['A']:.2f} / B {_web_r['B']:.2f})")

P_A1, P_A10 = 0.10, 0.01                    # p(DAU 1만), p(DAU 10만) [추정: S1 90분위·S3 상위 1% 대용]
REVIEW_PER_AGENT_WEEK = 2.0                 # 에이전트 작업 주당 소유자 검토 h (03 4.2 덧칠+ 와 같은 환산)
H_A = 88                                    # A 직행 소유자 h = 2팀 4회차 단일값 88 h (portal_model OWNER_H)
H_A_SENS = (88, 104, 108, 200, 400, 624)    # 104 = 9팀 [추정] 624 ÷ 12 × 2 / 108 = 2팀 4회차 폐기값, 대조용 / 624 = 구 정의
H_C = 88                                    # C 상한 (G1 8 / G2 40 / G3 40), 단일값 (메인 D3)
H_B = H_C + (400 / 12 - 7.5) * REVIEW_PER_AGENT_WEEK   # B = C + 완성 범위 추가 에이전트 25.8주 × 2 h
# 관문 소유자 h (gate_schedule_output 1~2장, 조율 0.25 h/인·보고 0.25 h/주)
G1_H, G2_H, G3_H = 6.65, 35.60, 39.90       # G1 확정 (D12-2: E0-0 1인 14분) / G2 S2 포함 상한 / G3 Poki 거절 + E0 3차 상한
G_CONF_REJ = 61.00                          # 누계 확정 상한 (Poki 거절, gate_schedule 3장)
C_ONLY_H = G1_H + 7.05 + 7.05 + 7.05 + 14.10   # C 전용 h: G1 + E0 1차 + S2 + E0 2차 + 3차 = 41.90
OVERLAP_H = 15 + 2 + 3.0 + 1.5 + 3 + 6 + 1 + 5.5 + 3.25   # A 직행도 필요한 C 항목 = 40.25
# p(G1) = 0.5 [추정] / --pg1 직접 지정 / --j3 x: 사후 P(좋음 | 6명 중 x명 J3 ≥ 4), 좋음 0.7·나쁨 0.3, 사전 0.5 (부록 B 와 같은 가정)
def pg1_from_j3(x, n=6, good=0.7, bad=0.3):
    lg = good ** x * (1 - good) ** (n - x); lb = bad ** x * (1 - bad) ** (n - x)
    return lg / (lg + lb)
J3 = _arg("--j3", int)
PG1_ARG = _arg("--pg1", float)
PG1 = PG1_ARG if PG1_ARG is not None else (round(pg1_from_j3(J3), 4) if J3 is not None else 0.5)
PG2 = 0.6                                   # [추정]
P_IMPL, P_REC1 = 0.8, 0.9                   # p(G2) 분해: 구현 성공 × E0 1차 모집 × 재미 통과
P_FUN1 = PG2 / (P_IMPL * P_REC1)
AGENT_LAUNCH_W = 8                          # A 직행 포털 출시 = 착수 + 에이전트 8주
C_LAUNCH = date(2027, 3, 30)                # C 포털 제출 = G2 종료 2027-03-29 + 1일 (12 h/주)
START = date(2026, 12, 7)

L = []
def o(t=""): L.append(t)
def cost(h, r=R, cash=CASH): return h * r + cash
def months(d): return d / 30.4375

# p1·p10 = 무조건부 확률 (재미 통과 세계 안에서만 성공, f = 0) → p(G1) 변경 시 재미 통과 확률 비례 조정 (기준 p(G1) 0.5)
PG1_BASE = 0.5
def val_of(v1, pg1=None): return (P_A1 * v1 * MON + P_A10 * v1 * MON * 10) * ((PG1 if pg1 is None else pg1) / PG1_BASE)
valA = val_of(V1)
o("# goal_ev 출력 (UTF-8, 검수 4회차·메인 결정 D1~D7·D12-2·D12-5·D12-8 반영)")
o(f"- 현금 = {CASH} USD" + (" (상한: 도메인 11.81 + GCRB 90,000원 68.34, D8)" if CASH == CASH_CAP else " (--cash 지정)") + f" / 기대 {CASH_EXP} (GCRB 45,000원 {GCRB_EXP}) = 8장 민감도")
o(f"- 2팀 입력 파일: revenue_model.py 수정 {MT_RM} sha256 {SHA_RM}")
o(f"- 2팀 입력 파일: portal_model.py 수정 {MT_PM} sha256 {SHA_PM}")
o(f"- r = {WAGE} ÷ {FX} = {R:.4f} USD/h / 2027분 r27 = {WAGE27/FX:.4f} (G2·G3 h 에만 적용)")
o(f"- 단일 h 정의: 에이전트 구현 = 0 → A {H_A} h (2팀 4회차 단일값) / B {H_B:.2f} h / C 상한 {H_C} h")
o(f"- V1 = {V1} USD/월 @DAU 1만 ({V1_SRC})")
o(f"- p(G1) = {PG1}" + (f" (--j3 {J3}: 사후 P(좋음))" if J3 is not None and PG1_ARG is None else (" (--pg1 지정)" if PG1_ARG is not None else " (기준 [추정])")))
o()
o("## 1. 비용 (USD)")
for n, h in (("A 직행", H_A), ("B 직행", H_B), ("C 상한", H_C), ("C 확정 상한(Poki 거절)", G_CONF_REJ)):
    o(f"- {n}: {h:.2f} h × {R:.3f} + 현금 {CASH} = {cost(h):,.1f} (현금 제외 {h*R:,.2f})")
c27x = 8 * R + 80 * WAGE27 / FX
o(f"- 2027 최저임금(2027분만): C 상한 = 8 × {R:.3f} + 80 × {WAGE27/FX:.3f} = {c27x:,.2f} (현금 제외) / + {CASH} = {c27x + CASH:,.1f} (현금 포함)")
cf27 = G1_H * R + (G_CONF_REJ - G1_H) * WAGE27 / FX
o(f"- 2027 최저임금 확정 상한: {G1_H} × {R:.3f} + {G_CONF_REJ - G1_H:.2f} × {WAGE27/FX:.3f} = {cf27:,.2f} (현금 제외) / + {CASH} = {cf27 + CASH:,.1f} (현금 포함)")
o(f"- 100 EUR 임계 = 100 × {EUR_USD} = {100*EUR_USD:,.2f} USD (x-rates 2026-12-07 15:48 UTC)")
o()
o("## 2. A 직행 EV")
o(f"- A 가치 = {P_A1} × {V1}×{MON} ({V1*MON:,.1f}) + {P_A10} × {V1*MON*10:,.1f} = {valA:,.1f}")
evA = valA - cost(H_A)
o(f"- EV(A, {H_A} h) = {valA:,.1f} − {cost(H_A):,.1f} = {evA:,.1f}")
o(f"- EV(A | 성공 확정) = {V1*MON:,.1f} − {cost(H_A):,.1f} = {V1*MON - cost(H_A):,.1f} → A 부호 = 확률 가정 의존")
o(f"- A 직행 손익 0 배수 k (p 전체 × k) = {cost(H_A)/valA:.3f}")
o(f"- A 손익분기 DAU = ceil({cost(H_A):,.1f} ÷ {MON} ÷ ({V1} ÷ 10,000)) = {math.ceil(cost(H_A) / MON / (V1 / 10000)):,}")
o()

g1, g2, g3 = G1_H * R, G2_H * R + CASH, G3_H * R
def exp_cost(p1, p2, g3x=g3): return g1 + p1 * g2 + p1 * p2 * g3x
ec = exp_cost(PG1, PG2)
o("## 3. C 단독 (승격 가치 0) 대 중단")
o(f"- 단계 입력: G1 {G1_H} h = {g1:,.1f} / G2 {G2_H} h + 현금 {CASH} = {g2:,.1f} / G3 {G3_H} h = {g3:,.1f}")
o(f"- 단계 기대 비용 = {g1:,.1f} + {PG1} × {g2:,.1f} + {PG1}×{PG2} × {g3:,.1f} = {ec:,.1f}")
vth = ec / (PG1 * PG2)
o(f"- C 단독 > 중단 ⇔ {PG1*PG2:.2f} × V > {ec:,.1f} → V > {vth:,.1f}")
o("| V(USD) | p(G1)·p(G2) × V − 기대 비용 | 판정 |")
for V in sorted((201.5, 500, round(vth, 1), 1000, 2000)):
    net = PG1 * PG2 * V - ec
    o(f"| {V:,} | {net:,.1f} | {'C' if net > 0.05 else ('동률' if abs(net) <= 0.05 else '중단')} |")
inkh = 15 / 7 * 12
o(f"- V 대용 (InkGrid 2026-06-22~07-07 15일 ÷ 7 × 12 h/주 = {inkh:.1f} h × {R:.3f}) = {inkh*R:,.1f} USD [추정: 실측 h 0건]")
o()
o("### 3.1 확률 민감도 → V 임계 (p(G2) = p(구현) × p(모집) × p(재미))")
o(f"- 기준 분해: p(G2) {PG2} = {P_IMPL} × {P_REC1} × {P_FUN1:.3f}")
o("| p(E0-0 모집) | p(G1 재미) | p(구현) | p(G2) | 기대 비용 | V 임계 |")
rows = [(1.0, 0.5, P_IMPL), (1.0, 0.5, 0.5), (1.0, 0.5, 1.0), (1.0, 0.3, P_IMPL), (1.0, 0.7, P_IMPL),
        (0.8, 0.5, P_IMPL), (0.5, 0.5, P_IMPL), (0.5, 0.5, 0.5)]
vmax = 0
for pr, pa, pi in rows:
    p1 = pr * pa; p2 = pi * P_REC1 * P_FUN1
    e = exp_cost(p1, p2); vt = e / (p1 * p2); vmax = max(vmax, vt)
    o(f"| {pr} | {pa} | {pi} | {p2:.3f} | {e:,.1f} | {vt:,.1f} |")
o(f"- V 임계 범위 최댓값 {vmax:,.1f} (모집 실패 = G1 전액 계상, 보수)")
o()

o("## 4. C→A 관문형 (메인 D1: 수익 사업 = 관문 통과 후, 통과 후 주목표 = A 집행) 대 A 직행 대 중단")
o(f"- A 잔여 h (C 통과 후) = A {H_A} − 중복 {OVERLAP_H:.2f} (덧칠+ 검토·SDK·관리·부서·포털 제출·지급·지표·감시) = {H_A - OVERLAP_H:.2f} (88 h 상한 밖, A 재채점 때 별도 상한)")
o(f"- A 잔여 현금 = 0 계상: 현금 {CASH} USD (도메인 + GCRB, D8) = G2 에 1회 계상 (GCRB 신청 = 동결 2027-02-23), A 잔여 기간(2027-08-31~11-30) = 같은 연도·같은 빌드 → 이중 계상 제외")
o(f"- C 전용 h (A 직행엔 없음) = {C_ONLY_H:.2f} (G1·E0 1·2·3차·S2)")
o("- 가정: p(수익 성공 | E0 재미 실패) = 0 → 관문이 성공 세계를 버리지 않음 (f = 버리는 비율, 4.2 민감도)")
def gated(ha, k=1.0, f=0.0, va=None, pg1=None):
    p1 = PG1 if pg1 is None else pg1
    va = (valA if pg1 is None else val_of(V1, pg1)) if va is None else va
    rem = max(0.0, ha - OVERLAP_H) * R
    c = g1 + p1 * g2 + p1 * PG2 * (g3 + rem)
    return va * k * (1 - f) - c, c
o("| A h | A 직행 비용 | A 직행 EV | C→A 기대 비용 | C→A EV | C→A − A 직행 | 비고 |")
for ha in H_A_SENS:
    ev_g, c_g = gated(ha)
    ev_a = valA - cost(ha)
    note = {88: "기준 (2팀 단일값)", 104: "9팀 [추정]", 108: "2팀 폐기값, 대조용", 624: "구 정의(구현 포함), 대조용"}.get(ha, "민감도")
    o(f"| {ha} | {cost(ha):,.1f} | {ev_a:,.1f} | {c_g:,.1f} | {ev_g:,.1f} | {ev_g - ev_a:+,.1f} | {note} |")
evg, cg = gated(H_A)
gap = cost(H_A) - cg
o(f"- C→A > 중단 ⇔ k × {valA:,.1f} > {cg:,.1f} → k > {cg/valA:.3f} (p(DAU 1만) > {P_A1*cg/valA:.3f})")
o(f"- C→A > A 직행 ⇔ C→A − A 직행 = {gap:,.1f} − f × {valA:,.1f} × k > 0 → **f < {gap/valA:.3f} ÷ k** (k 무관 아님)")
o(f"  - k = 1 → f < {gap/valA:.3f} / k = 2 → f < {gap/valA/2:.3f} / k = {cg/valA:.3f}(C→A 손익 0) → f < {gap/cg:.3f}")
o()
# B: p1·p10 = 무조건부 확률(재미 통과 세계 포함, f = 0 가정) → B 직행에 p(E0 통과) 0.30 추가 곱 = 이중 곱 → 제거
evB = valA - cost(H_B)
o("### 4.1 판정표 (기준 입력, A 88 h)")
o("| 선택 | 기대 비용 | 금전 EV | 비고 |")
o("| 중단 | 0.0 | 0.0 | 기준선 |")
o(f"| A 직행 | {cost(H_A):,.1f} | {evA:,.1f} | k > {cost(H_A)/valA:.3f} 이어야 양수 |")
o(f"| B 직행 | {cost(H_B):,.1f} | {evB:,.1f} | A 가치 × k − 비용 (4회차 재정의: 0.30 이중 곱 제거), k > {cost(H_B)/valA:.3f} 이어야 양수 |")
o(f"| C 단독 | {ec:,.1f} | {-ec:,.1f} | 승격 가치 0 (보수 하한) |")
o(f"| C→A 관문형 | {cg:,.1f} | {evg:,.1f} | k > {cg/valA:.3f} 이면 양수, A 직행 대비 {evg - evA:+,.1f} |")
hb_rem = H_B - H_C
cB = g1 + PG1 * g2 + PG1 * PG2 * (g3 + hb_rem * R)
evCB = valA - cB
o(f"| C→B 승격 (미채택 가지) | {cB:,.1f} | {evCB:,.1f} | B 잔여 {hb_rem:.2f} h, 비금전 V 별도, k > {cB/valA:.3f} 이면 양수, C→A 대비 {evCB - evg:+,.1f} |")
o(f"- C→B > C→A ⇔ 0.30 × V_B > {cB - cg:,.1f} → V_B > {(cB - cg)/(PG1*PG2):,.1f} USD (B 비금전 가치) [추정: 근거 0건]")
o()
o("### 4.2 k (성공 확률 배수)·f (관문이 버리는 성공 비율) 민감도: C→A EV / A 직행 EV")
o("| k | f 0 | f 0.3 | f 0.6 | A 직행 | f 경계 (C→A > A 직행) |")
for k in sorted((0.25, 0.5, 1.0, 1.5, round(cg / valA, 3), 2.0, 3.0)):
    o(f"| {k} | {gated(H_A, k, 0)[0]:,.1f} | {gated(H_A, k, 0.3)[0]:,.1f} | {gated(H_A, k, 0.6)[0]:,.1f} | {valA*k - cost(H_A):,.1f} | {gap/(valA*k):.3f} |")
o("- f 경계 ≥ 1 = f 전 범위(0~1)에서 C→A > A 직행 / < 1 = 조건부")
o()
o("### 4.3 V1 민감도 (A 88 h, k = 1, f = 0)")
o("| V1 정의 | V1(USD/월) | A 가치 | A 직행 EV | C→A EV | k 임계 (C→A) | f 경계 (k = 1) |")
for lab, v in (("2팀 비관 혼합 (하한 대용)", V1_LOW), ("기준: 웹만·수령 r 0.5", V1), ("웹만·수령 0.68 (2팀 E30)", V1_WEB),
               ("portal RPP × 1 플레이/DAU/일 [추정]", V1_RPP), ("혼합(앱 포함, D2 위반) 3회차 값", V1_MIX)):
    va = val_of(v); e1, c1 = gated(H_A, va=va)
    o(f"| {lab} | {v:,.2f} | {va:,.1f} | {va - cost(H_A):,.1f} | {e1:,.1f} | {c1/va:.3f} | {(cost(H_A) - c1)/va:.3f} |")
o(f"- C→A EV = 0 이 되는 V1 = {cg / val_of(1):,.2f} USD/월 (k = 1)")
o()
o("### 4.4 출시 지연 비용 반영 (C→A, 24개월 창 고정, 지연분 수익 상실)")
a_launch0 = date.fromordinal(START.toordinal() + AGENT_LAUNCH_W * 7)
dl = (C_LAUNCH - a_launch0).days / 30.4375
for lab, dm in ((f"출시 지연 {dl:.2f}개월", dl), ("A 전용 작업 지연 8.77개월 (상한)", (date(2027, 8, 31) - START).days / 30.4375)):
    evd = valA * (1 - dm / MON) - cg
    o(f"- {lab}: C→A EV = {valA:,.1f} × (1 − {dm:.2f} ÷ {MON}) − {cg:,.1f} = {evd:,.1f}")
o()
o("### 4.5 2팀 대조 (portal_model P2)")
o(f"- 시간 포함 88 h·M=12·기준 RPP: 2팀 {M12_2T:,} 플레이/월 (도메인 + 등급분류 90,000원, 2팀 5회차) ↔ 같은 식 현금 제외 {M12_9T:,} / 9팀 R6 M=12 a1·r0.5 (현금 80.15 포함, D12-5) = members/tools/opportunity_cost_recalc_output.txt")
o()

o("## 5. 지연 (관문 달력, 12 h/주)")
a_launch = date.fromordinal(START.toordinal() + AGENT_LAUNCH_W * 7)
d_launch = months((C_LAUNCH - a_launch).days)
d_c = months((date(2027, 8, 31) - START).days); d_a = months((date(2027, 11, 30) - START).days)
o(f"- 출시 지연: A 직행 출시 {a_launch} (착수 + 에이전트 {AGENT_LAUNCH_W}주) → C 포털 제출 {C_LAUNCH} = {d_launch:.2f}개월")
o(f"- A 전용 작업 지연: C 판정 2027-08-31 = {d_c:.2f}개월 / A 재채점 2027-11-30 = {d_a:.2f}개월")
b_delay = months((400 / 12 - AGENT_LAUNCH_W) * 7)
o(f"- B 직행 출시 지연(대 A): (400 ÷ 12 − {AGENT_LAUNCH_W}) 주 × 7 ÷ 30.4375 = {b_delay:.2f}개월")
o()

def show(title, m, cols=(0, 1, 2)):
    o(f"### {title}")
    o("| 택함 | " + " | ".join("ABC"[c] for c in cols) + " | 최대 |")
    best = None
    for kk, v in m.items():
        mx = max(v[c] for c in cols)
        o(f"| {kk} | " + " | ".join(f"{v[c]:,.1f}" for c in cols) + f" | {mx:,.1f} |")
        if best is None or mx < best[1]: best = (kk, mx)
    o(f"- 최소최대 → {best[0]} ({best[1]:,.1f})")
    return best[0]
o(f"## 6. 후회 행렬 (USD, 단일 h 정의, 지연 = 개월 × V1 {V1})")
B_REUSE = 15 + G1_H + 7.05 + 7.05
a_b = (H_A - OVERLAP_H) * R
base = {"A": [0, a_b, cost(H_A) - cost(H_C)], "B": [b_delay * V1, 0, cost(H_B) - cost(H_C)],
        "C": [d_launch * V1, H_C * R, 0]}
res = []
res.append(show(f"6.1 C→A = 출시 지연 {d_launch:.2f}개월, C→B = 전 시간", base))
m2 = {k: v.copy() for k, v in base.items()}; m2["C"][1] = (H_C - B_REUSE) * R
res.append(show(f"6.2 C→B = B 재사용 {B_REUSE:.2f} h 제외", m2))
m3 = {k: v.copy() for k, v in base.items()}; m3["C"][0] = d_c * V1
res.append(show(f"6.3 C→A = A 전용 작업 지연 {d_c:.2f}개월", m3))
res.append(show("6.4 6.2 + C 열 제외", m2, (0, 1)))
o(f"- 4변형 최소최대: " + " / ".join(res) + " → 후회 분석 = C 우위 근거 아님 (가정 의존)")
o()

o("## 7. 목적 오판 (메인 D4 '덧칠 순서+' 잠정 채택이 틀린 경우)")
rv = 15 * R
o(f"- 덧칠+ 소유자 검토 상한 15 h = {rv:,.1f} USD 추가 / 유지안 C 상한 {cost(H_C - 15):,.1f} / 덧칠+ {cost(H_C):,.1f}")
o(f"- 유지안 단계 기대 비용 = {g1 + PG1 * (g2 - rv) + PG1*PG2*g3:,.1f} (덧칠+ {ec:,.1f})")
o("- 탐지: E0 3군(A 현행·B 덧칠+·C 연쇄 번짐 대조군) K-C·R0, 추가 질의 없음")
o()

def key_vals(cash):
    c2 = G2_H * R + cash
    e = g1 + PG1 * c2 + PG1 * PG2 * g3
    cgx = g1 + PG1 * c2 + PG1 * PG2 * (g3 + max(0.0, H_A - OVERLAP_H) * R)
    ca = H_A * R + cash
    return ca, valA - ca, e, e / (PG1 * PG2), cgx, valA - cgx, cgx / valA, (ca - cgx) / valA, math.ceil(ca / MON / (V1 / 10000))
o("## 8. 현금 민감도 (D12-5: 상한 80.15 기준 = 판정값, 기대 45.98·구 11.81 = 대조)")
o("| 현금(USD) | A 직행 비용 | A 직행 EV | C 단독 기대 비용 | V 임계 | C→A 기대 비용 | C→A EV | k 임계 | f 경계(k=1) | A 손익분기 DAU |")
for lab, cs in ((f"상한 {CASH_CAP}", CASH_CAP), (f"기대 {CASH_EXP}", CASH_EXP), ("구 11.81 (D3, 폐기)", 11.81)):
    v = key_vals(cs)
    o(f"| {lab} | {v[0]:,.1f} | {v[1]:,.1f} | {v[2]:,.1f} | {v[3]:,.1f} | {v[4]:,.1f} | {v[5]:,.1f} | {v[6]:.3f} | {v[7]:.3f} | {v[8]:,} |")
_neg = all(key_vals(cs)[5] < 0 for cs in (CASH_CAP, CASH_EXP, 11.81))
o(f"- 판정 부호: 세 현금 값 C→A EV {'모두 < 0 → 중단 우위 불변 (현금 = 부호 무관, 크기만 변경)' if _neg else '부호 상이 → 판정 현금 의존'}")
o()

o("## 부록 A. 정보 가치 (구식, 기각된 A 기본 진행 대비) — 단일 h 정의 재계산")
def voi(d, p, ca): return d * p * (ca - cost(H_C)) - cost(H_C)
for ha in (H_A, 624):
    o(f"- A {ha} h: d 0.68·P 0.9 → {voi(0.68, 0.9, cost(ha)):,.1f} USD")
o("- 3회차 이전 +1,869.1 = A 624 h(구현 포함) ↔ C 88 h(구현 0) 정의 불일치 산물 → 폐기, 4장 관문형 비교로 대체")
o()
o("## 부록 B. 포털 판별력 d [추정] (D1 기준선 10% = K8 임계, CG 벤치마크 하한 W-C2)")
D1 = 0.10
se = math.sqrt(D1 * (1 - D1) / 500); band = 1.96 * se
def binom_le(n, k, p): return sum(math.comb(n, i) * p**i * (1-p)**(n-i) for i in range(k+1))
acc = (binom_le(6, 2, 0.3) + 1 - binom_le(6, 2, 0.7)) / 2
o(f"- 500 플레이 D1 {D1:.0%} 95% 폭 ±{band*100:.2f}%p")
o(f"- E0-0 K2 정확도 {acc:.3f} (가정: 참 J3 ≥ 4 비율 = 나쁨 0.3 / 좋음 0.7 두 상태, 사전 0.5 대 0.5, K2 = 6명 중 ≤ 2명)")
for nm, lo, hi in (("사전 A: D1 0~30% 균등", 0, 0.30), ("사전 B: D1 5~15% 균등", 0.05, 0.15)):
    d = (1 - 2 * band / (hi - lo)) * acc
    o(f"- {nm} → d = {d:.3f}")
o()
o("## 부록 C. G1 결과 → p(G1) 변환 (--j3, 부록 B 와 같은 두 상태 가정)")
o("- 식: p(G1) = 0.7^x·0.3^(6−x) ÷ (0.7^x·0.3^(6−x) + 0.3^x·0.7^(6−x)), x = E0-0 6명 중 b2·f1 1판 이상 J3 ≥ 4 인원")
o("- 지위: G1 후 재실행 = 기록·공개만, G2 착수 조건 = K1~K3 미발동 단일 (03 1.1). k 는 G1 로 갱신 불가 → G3 포털 실측(K6P(a) 2027-04-06~05-04)에서 해소")
o("| x (J3 ≥ 4 인원) | K2 | p(G1) | C→A EV (k = 1, f = 0) |")
for x in range(7):
    pg = pg1_from_j3(x)
    o(f"| {x} | {'발동(중단)' if x <= 2 else '미발동'} | {pg:.3f} | {gated(H_A, pg1=pg)[0]:,.1f} |")
o("- 해석: x ≤ 2 = K2 발동 → 실손 G1 만 / x ≥ 3 에서 p(G1) ↑ → C→A EV ↓ (k = 1 이면 승격 후 비용 > A 가치) → 금전 부호 반전 = G1 불가, k(G3) 만 가능")

text ="\n".join(L) + "\n"
sys.stdout.reconfigure(encoding="utf-8")
print(text, end="")
if "--save" in sys.argv:
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), f"goal_ev_output_{date.today()}.txt")
    with open(p, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
