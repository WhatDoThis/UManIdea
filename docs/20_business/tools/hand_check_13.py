# -*- coding: utf-8 -*-
"""팀장 손 재계산 13행 + 포털 3행 (검수 3회차·메인 결정 반영판, 2026-12-07).

- revenue_model.py·portal_model.py 를 import 하지 않는 독립 식. 입력은 02 3장 가정 표 값을 직접 기입
- 실행: python -I hand_check_13.py > hand_check_13_output.txt
- '스크립트 값' 열 = revenue_model_output.txt·portal_model_output.txt 에서 옮긴 값. 판정: 상대 차 0.5% 이내 또는 정수 ±1 = 일치
- 4회차 변경: 추세 0.9, 광고 제거율 기하 중앙 0.001004, B = 연쇄 번짐(수익 입력 A 와 같음), 개발 h 490 + 공통·자기 84 h,
  +Android = 앱 부분만 E07 Android eCPM, 포털 RPP·손익분기 3행(14~16) 추가
- 검수 4회차: 13행 21,335 ↔ 21,334 = 정수 ±1 → '±1 허용 일치' 별도 표기, 16행에 9팀 현행 93,218 추가(83,847 = 9팀 3회차 [구판]),
  손 계산 93,213 ↔ 93,218 = 손 입력 배율 유효 자리 차(0.005%) → '0.5% 허용 일치' 별도 표기
- 한계: 팀장 본인 손 계산 → 독립 재계산 아님 (외부 독립 재계산 0건, 03 9장 F01)
"""
import math
import sys

sys.stdout.reconfigure(encoding="utf-8")

# 기준 입력 (02 3장)
L = 1 + 0.22 + 0.50778 + 0.04 + 0.41217 + 0.007 + 0.08892     # 2.27587 (02 3.3 손 검산 7구간 합)
S7 = 0.2408
FILL = 0.7
a = 0.7                                                       # Android 비중
TREND = 0.9                                                   # eCPM 추세 기준 (4회차)
E_INT = (a * 2.34 + (1 - a) * 7.52) * TREND                   # 3.5046
E_REW = (a * 3.02 + (1 - a) * 9.76) * TREND                   # 4.5378
E_BAN = (a * 0.18 + (1 - a) * 0.19) * TREND                   # 0.1647
E_AND = (2.34 * TREND, 3.02 * TREND, 0.18 * TREND)            # +Android 단계 앱 eCPM (E07 만)
IMP = (1.0, 0.2, 1.0)                                         # A·B 기준 노출 (전면·보상형·배너)
PAY, W = 0.68, 0.8                                            # A·B 같음 (4회차)
FIX_WEB, FIX_AND, FIX_IOS = 11.81 / 12, 36.81 / 12, 135.81 / 12
CONV, PRICE, FEE = 0.001004, 2.99, 0.15
WAGE, FX = 10320, 1317
B3 = (20000 / 60e6, 20000 / 50e6)

rows = []


def add(no, what, formula, mine, script):
    if isinstance(script, (int, float)) and script:
        ok = abs(mine - script) <= max(abs(script) * 0.005, 1.0 if float(script).is_integer() and abs(script) >= 10 else 0)
    else:
        ok = False
    label = "일치"
    if ok and float(script).is_integer() and abs(script) >= 10 and mine != script:
        label = "±1 허용 일치" if abs(mine - script) <= 1 else "0.5% 허용 일치"
    rows.append((no, what, formula, mine, script, label if ok else "불일치"))


app_int = IMP[0] * S7 * E_INT / 1000 * FILL
app_rew = IMP[1] * E_REW / 1000 * FILL
app_ban = IMP[2] * E_BAN / 1000 * FILL
APP = app_int + app_rew + app_ban
lw1 = L * APP * PAY                                           # 웹 1인 수명 수익 @배율 1.0
F_LO, F_HI = B3[0] / lw1, B3[1] / lw1
F = math.sqrt(F_LO * F_HI)                                    # 기하 중앙
web = APP * F * PAY
mix = W * web + (1 - W) * APP

add(1, "A·B 기준 앱 $/인/일", f"{app_int:.7f} + {app_rew:.7f} + {app_ban:.7f}", APP, 0.001341)
add(1, "A·B 기준 웹 $/인/일", f"{APP:.7f} × {F:.6f} × 0.68", web, 0.0001604)
add(1, "A·B 기준 혼합 $/인/일", f"0.8 × {web:.7f} + 0.2 × {APP:.7f}", mix, 0.000397)
add(2, "A·B DAU 1만 월 $", f"{mix:.7f} × 300,000", mix * 300000, 118.99)
be_a = math.ceil(FIX_IOS / (mix * 30))
add(3, "A·B +iOS (가)(a) DAU", f"⌈{FIX_IOS:.4f} ÷ ({mix:.7f} × 30)⌉", be_a, 952)
add(3, "A·B +iOS (가)(a) N", f"⌈{be_a} × 30 ÷ {L:.5f}⌉", math.ceil(be_a * 30 / L), 12550)
add(4, "웹 배율 기준(기하 중앙)", f"√({F_LO:.6f} × {F_HI:.6f})", F, 0.1759)
add(5, "A·B 웹 단계 DAU", f"⌈{FIX_WEB:.5f} ÷ ({web:.7f} × 30)⌉", math.ceil(FIX_WEB / (web * 30)), 205)
app_and = IMP[0] * S7 * E_AND[0] / 1000 * FILL + IMP[1] * E_AND[1] / 1000 * FILL + IMP[2] * E_AND[2] / 1000 * FILL
mix_and = W * web + (1 - W) * app_and
add(6, "A·B +Android (가) DAU (E07 만)", f"⌈{FIX_AND:.4f} ÷ ((0.8 × {web:.7f} + 0.2 × {app_and:.7f}) × 30)⌉", math.ceil(FIX_AND / (mix_and * 30)), 343)
add(7, "구 C1 KV 첫 유료 DAU", "1,000 // 3 + 1", 1000 // 3 + 1, 334)
add(7, "Sentry 첫 유료 DAU", "5,000 ÷ (0.01 × 30) → ⌊⌋ + 1", math.floor(5000 / 0.3) + 1, 16667)
net = CONV * PRICE * (1 - FEE) - CONV * L * APP
na_day = 0.2 * net / L
add(8, "A·B 광고 제거 순수익 $/앱 신규", f"{CONV} × {PRICE} × 0.85 − {CONV} × {L:.5f} × {APP:.7f}", net, 0.002549)
add(8, "A·B (나) $/인/일", f"{mix:.7f} + 0.2 × {net:.7f} ÷ {L:.5f}", mix + na_day, 0.000621)
add(8, "A·B (나) +iOS DAU", "⌈11.3175 ÷ ($/인/일 × 30)⌉", math.ceil(FIX_IOS / ((mix + na_day) * 30)), 608)
add(9, "함의 배율 하단", f"{B3[0]:.7f} ÷ ({L:.5f} × {APP:.7f} × 0.68)", F_LO, 0.1606)
ltv = L * APP + net
add(10, "A·B 앱 LTV $", f"{L:.5f} × {APP:.7f} + {net:.7f}", ltv, 0.005601)
add(10, "CPI 0.22 ÷ 앱 LTV", f"0.22 ÷ {ltv:.6f}", 0.22 / ltv, 39.28)
add(10, "CPI 4.81 ÷ 앱 LTV", f"4.81 ÷ {ltv:.6f}", 4.81 / ltv, 858.7)
h5 = W * (app_ban * F * PAY) + (1 - W) * APP
add(11, "H5 실패 기준 DAU", f"0.8 × {app_ban*F*PAY:.8f} + 0.2 × {APP:.7f} → ⌈11.3175 ÷ (× 30)⌉", math.ceil(FIX_IOS / (h5 * 30)), 1351)
m7 = 1 * S7 * E_INT / 1000 * FILL * F * PAY
add(12, "M7 기준 1회 +iOS DAU", f"{S7} × {E_INT:.4f} ÷ 1,000 × 0.7 × {F:.4f} × 0.68 = {m7:.8f}", math.ceil(FIX_IOS / (m7 * 30)), 5339)
opp = (490 + 84) * WAGE / FX / 24 + 40 * WAGE / FX / 12
sentry = 29.0                                                 # DAU > 16,667 → Sentry 유료 29 $/월
add(13, "A (b) 기준 DAU", f"⌈(11.3175 + 29 + {opp:.3f}) ÷ ({mix:.7f} × 30)⌉", math.ceil((FIX_IOS + sentry + opp) / (mix * 30)), 21334)
# 포털 (portal_model) — e = 앱 전면 기준 × 배율 기준, a 1, r 0.5
e_web = E_INT * F
rpp = 1 * e_web * 0.5
add(14, "포털 RPP 기준 ($/1,000 플레이)", f"1 × {E_INT:.4f} × {F:.4f} × 0.5", rpp, 0.3082)
add(15, "[구판] 포털 현금 손익분기 도메인만 (플레이/월)", f"⌈0.98417 ÷ ({rpp:.5f} ÷ 1,000)⌉", math.ceil(FIX_WEB / (rpp / 1000)), 3193)
# 5회차 (D12-5): 등급분류 90,000원 일회 ÷ 24개월 상각 (baseline-values v2 3장)
fee_m = 90000 / FX / 24
add(15, "포털 현금 손익분기 도메인 + 등급분류 90,000원 ÷ 24 (D12-5)", f"⌈(0.98417 + {fee_m:.5f}) ÷ ({rpp:.5f} ÷ 1,000)⌉", math.ceil((FIX_WEB + fee_m) / (rpp / 1000)), 12431)
add(15, "2K6a 28일 현금 임계 ($, D12-5)", f"(11.81 + 90,000 ÷ 1,317 ÷ 2) × 28 ÷ 365", (11.81 + 90000 / FX / 2) * 28 / 365, 3.5271)
add(15, "2K6a 기준 필요 플레이/28일 (D12-5)", f"⌈3.5271 ÷ ({rpp:.5f} ÷ 1,000)⌉", math.ceil((11.81 + 90000 / FX / 2) * 28 / 365 / (rpp / 1000)), 11444)
c88 = 88 * WAGE / FX / 24
add(16, "9팀 3회차 R6 [구판] 재현 a1·r0.5·M24", f"⌈{c88:.4f} ÷ (3.894 × 0.176 × 0.5 ÷ 1,000)⌉", math.ceil(c88 / (3.894 * 0.176 * 0.5 / 1000)), 83847)
add(16, "9팀 현행 P1 손익분기 a1·r0.5·M24 (85 02 L336, 열람 2026-12-08)", f"⌈{c88:.4f} ÷ ({rpp:.5f} ÷ 1,000)⌉", math.ceil(c88 / (rpp / 1000)), 93218)

print("# 팀장 손 재계산 16행 (검수 4회차 반영판 + 5회차 D12-5 3건, 2026-12-08)\n")
print("| # | 대상 | 식·중간값 | 손 계산 | 스크립트 값 | 결과 |")
print("|---|---|---|---|---|---|")
for no, what, f_, mine, sc, res in rows:
    print(f"| {no} | {what} | {f_} | {mine:,.7g} | {sc:,} | {res} |")
bad = sum(1 for r in rows if r[5] == "불일치")
tol1 = sum(1 for r in rows if r[5] == "±1 허용 일치")
tolp = sum(1 for r in rows if r[5] == "0.5% 허용 일치")
print(f"\n세부 {len(rows)}건 중 불일치 {bad}건 / 그중 ±1 허용 일치 {tol1}건(정수 올림 경계)·0.5% 허용 일치 {tolp}건(배율 유효 자리 차) (16행 = 번호 기준)")
