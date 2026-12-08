# 9팀 m6 레드팀: 소유자 시간 기회비용 반영 손익분기 재계산 (표준 라이브러리만)
# 2팀 revenue_model.py 를 읽기 전용으로 import (바이트코드 미기록 → 2팀 폴더 무변경)
# 실행: python -I -B opportunity_cost_recalc.py [2팀 tools 경로]  (인자 생략 시 이 파일 기준 ../../../20_business/tools)
# D12-5 (2026-12-08): R6 에 현금 80.15 USD 포함 (구 현금 0)
# 검수 3회차: 인자 없이 IndexError 정정, 166 h 행 삭제(소유자 상한 88 h 단일값, 메인 D3), 웹 eCPM 배율 = 2팀 현행 값 사용
import os, sys, math, copy
sys.dont_write_bytecode = True
TOOLS = sys.argv[1] if len(sys.argv) > 1 else os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "20_business", "tools"))
sys.path.insert(0, TOOLS)
sys.stdout.reconfigure(encoding="utf-8")
import revenue_model as rm  # noqa: E402

I = 1  # 기준 시나리오
FX = rm.FX_KRW_PER_USD
WEB_FIXED = rm.DOMAIN_YEAR / 12
WAGES = [("0 (취미 가정)", 0), ("10,320 (2026 최저임금)", 10320), ("15,000 (2팀 민감도 [추정])", 15000)]

def ceil_dau(month_cost, per_day):
    return math.ceil(month_cost / (per_day * rm.DAYS_PER_MONTH))

print("## R1 2팀 T8 (b) 재현 (함수 직접 호출)")
print("| 컨셉 | 시급(원/h) | (a) DAU | (b) DAU |")
print("|---|---:|---:|---:|")
for c in ("A", "B"):
    mix = rm.ad_rev(c, I)["mix"]
    for w in (10320, 15000):
        print(f"| {c} | {w:,} | {rm.breakeven(c, mix):,} | {rm.breakeven(c, mix, opp=True, wage=w):,} |")

print()
print("## R2 웹 단계 손익분기 + 소유자 시간 (P0 자체 광고 웹 단가 기준 참고값, 도메인 월 + 시간 ÷ 회수 개월)")
print("식: DAU = ceil((도메인 11.81/12 + h × 시급 ÷ 1,317 ÷ M) ÷ (웹 $/인/일 × 30))")
# 2026-12-07 검수 2회차 Q6: 라벨 정정 (구 'A 단독: X0 A 24 + 덧칠+ 90 + 실험 52' = 삭제된 X0 A 포함 오기)
# 단가 = P0 자체 웹 광고(2팀 A 웹 단가) 기준 → P1 포털 손익분기 아님 (참고값). P1 은 R6
paths = [("2팀 X0~X8 상한 108 h", {"A": 108, "B": 108}),
         ("9팀 G1~G3 누계 상한 88 h (에이전트 구현 = 소유자 h 0)", {"A": 88})]
print("| 경로 | 컨셉 | 소유자 h | 시급 | 회수 M(월) | 월 비용($) | 웹 단계 DAU | 무시간 대비(배) |")
print("|---|---|---:|---|---:|---:|---:|---:|")
for name, hs in paths:
    for c, h in hs.items():
        web = rm.ad_rev(c, I)["web"]
        base = ceil_dau(WEB_FIXED, web)
        for wl, w in WAGES:
            for M in (12, 24):
                mc = WEB_FIXED + h * w / FX / M
                d = ceil_dau(mc, web)
                print(f"| {name} | {c} | {h} | {wl} | {M} | {mc:,.2f} | {d:,} | {d / base:,.1f} |")

print()
print("## R3 전 단계(+iOS) (b): A 개발 h 에 덧칠+ 60~90 h 추가")
print("| 추가 h | 시급(원/h) | A 개발 h | A (b) DAU |")
print("|---:|---:|---:|---:|")
orig = copy.deepcopy(rm.CONCEPT["A"])
mixA = rm.ad_rev("A", I)["mix"]
for add in (0, 60, 90):
    rm.CONCEPT["A"]["dev_hours"] = orig["dev_hours"] + add
    for w in (10320, 15000):
        print(f"| {add} | {w:,} | {rm.CONCEPT['A']['dev_hours']} | {rm.breakeven('A', mixA, opp=True, wage=w):,} |")
rm.CONCEPT["A"] = orig

print()
print("## R4 소유자 시간의 현금 환산 (상한 검토용)")
print("| 구간 | h | 10,320원 기준($) | 15,000원 기준($) |")
print("|---|---:|---:|---:|")
for name, h in (("G1 관문 상한", 8), ("2팀 X0~X8 하한", 100), ("2팀 X0~X8 상한", 108),
                ("G1~G3 누계 상한 88 h", 88)):
    print(f"| {name} | {h} | {h * 10320 / FX:,.2f} | {h * 15000 / FX:,.2f} |")

print()
print("## R5 입력 확인")
for c in ("A", "B"):
    r = rm.ad_rev(c, I)
    print(f"- {c}: 웹 $/인/일 {r['web']:.7f}, 혼합 {r['mix']:.7f}, L {r['L']:.4f}, 웹 단계(무시간) DAU {ceil_dau(WEB_FIXED, r['web'])}")
print(f"- 도메인 월 {WEB_FIXED:.5f} $, 환율 {FX} 원/$")

print()
CASH = 80.15   # D8·D12-5: 도메인 11.81 + GCRB 90,000원 상한 68.34 (2027-08-31까지, baseline 3장)
print(f"## R6 P1 포털 식 기준 손익분기 [추정] (월 플레이 수 N, 현금 {CASH} USD 포함 = D12-5)")
print("식: N = ceil((h × 시급 ÷ 1,317 + 현금) ÷ M ÷ (a × e ÷ 1,000 × r))")
WM = rm.v(rm.COMMON, "web_ecpm_f", I)
print(f"입력: e = 2팀 앱 전면 eCPM(기준) × 웹 배율 {WM:.4f} (2팀 T14 현행) [추정], a = 노출/플레이 [추정], r = Poki 유입 0.50 / 직접 1.00 [확인: W-P1b]")
ecpm_app = rm.app_ecpm(I)["int"] if isinstance(rm.app_ecpm(I), dict) else None
print(f"- 앱 전면 eCPM(기준) = {ecpm_app:.3f}")
e_web = ecpm_app * WM
print(f"- 웹 eCPM = {ecpm_app:.3f} × {WM:.4f} = {e_web:.3f}")
print("| h | M | a | r | 월 비용($) | N(플레이/월) | 현금 0 대조 |")
print("|---:|---:|---:|---:|---:|---:|---:|")
res = {}
for h in (88,):
    for M in (12, 24):
        for a in (1, 2):
            for r in (0.5, 1.0):
                mc = (h * 10320 / FX + CASH) / M
                n = math.ceil(mc / (a * e_web / 1000 * r))
                n0 = math.ceil(h * 10320 / FX / M / (a * e_web / 1000 * r))
                res[(M, a, r)] = n
                print(f"| {h} | {M} | {a} | {r} | {mc:,.2f} | {n:,} | {n0:,} |")
for M in (24, 12):
    allv = [v for k, v in res.items() if k[0] == M]
    cons = [v for k, v in res.items() if k[0] == M and (k[1] == 1 or k[2] == 0.5)]
    print(f"- M={M}: a·r 전체 {min(allv):,}~{max(allv):,} / 보수(a 1 또는 r 0.50) {min(cons):,}~{max(cons):,} 플레이/월")
