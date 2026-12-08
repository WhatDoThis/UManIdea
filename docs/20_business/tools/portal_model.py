# -*- coding: utf-8 -*-
"""2팀 5회차 판정 모델: P1 웹 포털 수익 배분 (메인 D1·D2·D4 2026-12-07 / D12 반영 2026-12-08).

- 대상: A = 덧칠 순서+ (잠정 채택) / B = 연쇄 번짐 (실험 대조군). C1·V7(1팀 컨셉) = 메인 D4 제외
- 사업 모델: Poki → 거절 시 CrazyGames(CG) + GameDistribution(GD). 앱·iOS·유료 유입 = 보류 (D2)
- 상한: 현금 ≤ 80.15 USD (2027-08-31까지 = 도메인 11.81 USD/년 + 등급분류 ≤ 90,000원, baseline-values v2 3장, D8), 소유자 ≤ 88 h, 최종 관문 2027-08-31
- 5회차 D12-5: 현금 손익분기·2K6a·2K6b 에 등급분류(GCRB) 일회 실비를 AMORT_M 개월 균등 상각으로 반영 (M = 시간 포함과 같은 24 [추정: 2팀 정의])
- 5회차 D12-8: 구현 가용 = 2027-01-04 ~ 2027-02-22 = 7주 (구 G2 12주 = [구판]) / D12-4: P0 폴백 금지 (#17 종결)
- 공통 입력은 revenue_model.py(P0·앱 참고 모델)에서 import → 같은 웹 배율·앱 eCPM·환율·시급
- 표준 라이브러리만, 네트워크 호출 없음. 실행: python -I portal_model.py > portal_model_output.txt
"""
import importlib.util
import math
import os
import random
import sys

sys.stdout.reconfigure(encoding="utf-8")
_here = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("rm", os.path.join(_here, "revenue_model.py"))
rm = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(rm)

SCEN = rm.SCEN  # 비관 / 기준 / 낙관

# ---------------------------------------------------------------------------
# 1. 입력 (비관, 기준, 낙관)
# ---------------------------------------------------------------------------
APP_INT = rm.app_ecpm(1)["int"]           # 앱 전면 eCPM 기준 (E07·E08 가중 × 추세 0.9) [확인: 판독] × [추정: 추세]
F = (rm.F_LO, rm.F_GEO, rm.F_HI)          # 웹 배율 (T14, B3 사례 1건 보정) [추정]
ADBLOCK = (0.30, 0.0, 0.0)                # 01 E36 GWI 29.5% [확인·2차], 기준 0 = B3 실적에 포함 [추정]
A_PER_PLAY = (0.5, 1.0, 2.0)              # 플레이당 광고 노출(회) [추정] — Poki commercialBreak 판 사이 1회 가정
R_SHARE = (0.50, 0.50, 0.55)              # 수령 비율: Poki 유입 0.50 [확인: 9팀 W-P1b], 낙관 = 직접 유입 10% 가중 [추정]
E_9TEAM = 3.894 * 0.176                   # 9팀 3회차 R6 입력 0.685 [구판: 9팀 85 02 L342 폐기, 열람 2026-12-08] → 재현 대조 전용
CASH_YEAR = 11.81                         # 도메인 11.81 USD/년 [확인: baseline-values v2 3장, 01 7장]
GCRB_KRW_LO, GCRB_KRW = 45000, 90000      # 등급분류 수수료 최저 경로 / 상한 (일회) [확인: baseline-values v2 3장, 3팀 결정 17]
GCRB_KRW_U22 = (540000, 1080000)          # U-22 PC·온라인 구분 시 → 상한 초과 = G2 지출 금지 (D12-6) [미확인: 구분 미확정, 기한 2027-01-31]
AMORT_M = 24                              # 일회 비용 상각 개월 = 시간 포함 M 과 같음 [추정: 2팀 정의]
OWNER_H = 88                              # 소유자 시간 상한 단일값 (D3, 9팀 03 4.1) [확인]
CG_BASIC_MONTH = 500 / 21 * 30            # CG Basic Launch 500 플레이/21일 → 714.3/월 [확인: 9팀 W-C2 환산]
G2_WEEKS = 12                             # [구판] 구현 가용 = G2 2027-01-04 ~ 2027-03-29 = 12주 (구현 종료 03-01 전제, D12-8 폐기)
IMPL_WEEKS = 7                            # 구현 가용 2027-01-04 ~ 2027-02-22 = 49일 = 7주 [확인: baseline-values v2 2장, D12-8]
OWNER_FIXED_H = (55.80, 60.80)            # 9팀 확정 소유자 h 누계 (Poki 거절 분기, 구현 = 에이전트 0 h) [확인: 9팀 85 03 L219, 열람 2026-12-08]
OWNER_DIRECT_BASE = 81.8                  # 9팀 '소유자 직접 구현' 12 h/주 해석 141.8 − 덧칠+ 60 h (5.0주 × 12) [확인: 9팀 85 03 L228 역산, 열람 2026-12-08]
WAGE_2027_KRW = 10700                     # 2027 최저임금 민감도 (G1 8 h = 2026분, 나머지 80 h = 2027분) [확인: 9팀 85 03 L225~226]
G1_H = 8                                  # 9팀 G1 상한 8 h [확인: 9팀 85 03 L190]
WEEK_H = 12                               # 1팀 '1인 작업 주' 환산 (05 4.2 #2 '주 12 h 기준') [추정]
DIR_WEEKS = {"A": (5.0, 7.5), "B": (6.0, 11.0)}   # 1팀 04 6.1 [추정]
DIR_NAME = {"A": "덧칠 순서+", "B": "연쇄 번짐 (대조군)"}
WEEKLY_CV = 0.30                          # 주별 플레이당 수익 변동계수 [추정] (revenue_model 와 같은 값)
SEED = 20261207


def e_web(i):
    """웹 전면 eCPM(수령 전, 차단 반영) = 앱 전면 기준 × 웹 배율 × (1 − 차단)."""
    return APP_INT * F[i] * (1 - ADBLOCK[i])


def rpp(i, a=None, r=None, e=None):
    """플레이 1,000회당 수령 후 수익(USD) = a × e × r."""
    a = A_PER_PLAY[i] if a is None else a
    r = R_SHARE[i] if r is None else r
    e = e_web(i) if e is None else e
    return a * e * r


def fee_usd(krw=GCRB_KRW):
    return krw / rm.FX_KRW_PER_USD


def month_cost(h=OWNER_H, months=AMORT_M, cash=True, fee_krw=GCRB_KRW):
    """월 비용($) = [도메인 ÷ 12 + 등급분류 일회 ÷ months] (cash) + 소유자 h × 시급 ÷ 환율 ÷ months."""
    c = (CASH_YEAR / 12 + fee_usd(fee_krw) / months) if cash else 0.0
    return c + (h * rm.WAGE_KRW / rm.FX_KRW_PER_USD / months if h else 0.0)


def need_plays(cost, r):
    return math.ceil(cost / (r / 1000)) if r > 0 else None


G_UNIT = CG_BASIC_MONTH
BANDS_G = ((1, 5), (3, 4), (10, 3), (30, 2), (100, 1))


def band_g(plays):
    x = plays / G_UNIT
    for lim, sc in BANDS_G:
        if x <= lim:
            return sc
    return 0


def band_ratio(x):
    for lim, sc in ((0.50, 5), (0.65, 4), (0.80, 3), (1.00, 2)):
        if x <= lim:
            return sc
    return 0


def table(head, rows):
    print("| " + " | ".join(head) + " |")
    print("|" + "|".join("---" for _ in head) + "|")
    for r in rows:
        print("| " + " | ".join(str(x) for x in r) + " |")
    print()


def main():
    print("# portal_model.py 출력 (2팀 5회차 판정 모델, P1 웹 포털, D12 반영 2026-12-08)")
    print(f"고정값: 환율 {rm.FX_KRW_PER_USD:,}원/$, 시급 {rm.WAGE_KRW:,}원, 소유자 상한 {OWNER_H} h, 도메인 {CASH_YEAR} $/년, "
          f"등급분류 {GCRB_KRW:,}원 = {fee_usd():.2f} $ (일회, {AMORT_M}개월 상각), 현금 상한 합 {CASH_YEAR + fee_usd():.2f} $, "
          f"구현 가용 {IMPL_WEEKS}주, G = CG Basic 714.3 플레이/월\n")

    print("## P0 입력 표")
    table(["기호", "단위", "비관", "기준", "낙관", "출처", "확인"], [
        ["앱 전면 eCPM 기준", "$/1,000회", "-", f"{APP_INT:.4f}", "-", "revenue_model T0a (E07·E08 가중 × 추세 0.9)", "[확인: 판독] × [추정]"],
        ["웹 배율 F", "웹 ÷ 앱", f"{F[0]:.4f}", f"{F[1]:.4f}", f"{F[2]:.4f}", "revenue_model T14 (B3 ÷ 자체)", "[추정: 사례 1건]"],
        ["차단", "비율", *[f"{x:g}" for x in ADBLOCK], "01 E36", "[확인·2차] / [추정]"],
        ["e 웹 eCPM", "$/1,000회", *[f"{e_web(i):.4f}" for i in range(3)], "앱 전면 기준 × F × (1 − 차단)", "[추정]"],
        ["a 노출/플레이", "회", *[f"{x:g}" for x in A_PER_PLAY], "판 사이 광고 1회 가정", "[추정]"],
        ["r 수령 비율", "비율", *[f"{x:g}" for x in R_SHARE], "9팀 W-P1b Poki 유입 50%", "[확인] 요율 / [추정] 유입 구성"],
    ])
    print(f"9팀 3회차 R6 입력 e = {E_9TEAM:.4f} [구판] (3.894 × 0.176, 추세 1.0·C1 포함 보정) → 4회차 e 기준 {e_web(1):.4f} ({e_web(1)/E_9TEAM - 1:+.1%})\n")

    print("## P1 플레이 1,000회당 수령 후 수익 RPP ($)")
    print("식: RPP = a × e × r. 노출 기준 RPM(수령 후) 환산: RPP = RPM × a\n")
    table(["시나리오", "a", "e", "r", "RPP($/1,000 플레이)", "노출 RPM 수령 후($)"],
          [[s, f"{A_PER_PLAY[i]:g}", f"{e_web(i):.4f}", f"{R_SHARE[i]:g}", f"{rpp(i):.4f}", f"{e_web(i)*R_SHARE[i]:.4f}"] for i, s in enumerate(SCEN)])

    print("## P2 손익분기 월 플레이 수 (월 비용 ÷ RPP × 1,000)")
    costs = [("현금 = 도메인 + 등급분류 90,000원 ÷ 24 (기준)", month_cost(h=0)),
             ("현금 = 도메인 + 등급분류 45,000원 ÷ 24 (최저 경로)", month_cost(h=0, fee_krw=GCRB_KRW_LO)),
             ("현금 = 도메인 + 등급분류 90,000원 ÷ 12", month_cost(h=0, months=12)),
             ("[구판] 현금 = 도메인만 (등급분류 미반영)", month_cost(h=0, fee_krw=0)),
             ("현금 0 (포털 호스팅, 도메인·등급분류 생략)", 0.0),
             (f"시간 포함 {OWNER_H} h, M=24 + 도메인 + 등급분류", month_cost()),
             (f"시간 포함 {OWNER_H} h, M=12 + 도메인 + 등급분류", month_cost(months=12)),
             (f"[구판] 시간 포함 {OWNER_H} h, M=24 + 도메인만", month_cost(fee_krw=0))]
    rows = []
    for lab, c in costs:
        r_ = [lab, f"{c:.4f}"]
        for i in range(3):
            n = need_plays(c, rpp(i)) if c > 0 else 0
            r_ += [f"{n:,}", f"{n / G_UNIT:,.1f}"]
        rows.append(r_)
    table(["비용", "월 비용($)", "비관 N", "÷G", "기준 N", "÷G", "낙관 N", "÷G"], rows)
    print("※ 등급분류 = 일회 실비, 월 비용 = 금액 ÷ 상각 개월 (24 = 시간 포함 M 과 같음 [추정: 2팀 정의]). 9팀 P1 손익분기(P2b·P9) = 도메인·등급분류 제외 정의 → 불변\n")
    print("### P2c 등급분류 U-22 (PC·온라인 구분) 시 참고 [미확인: 구분 미확정] → 상한 90,000원 초과 = G2 지출 금지 (D12-6), 판정 미사용")
    rows = []
    for krw in GCRB_KRW_U22:
        c = month_cost(h=0, fee_krw=krw)
        rows.append([f"{krw:,}원 = {fee_usd(krw):.2f} $", f"{c:.4f}", *[f"{need_plays(c, rpp(i)):,}" for i in range(3)],
                     f"{need_plays(c, rpp(1)) / G_UNIT:.1f}", f"{CASH_YEAR + fee_usd(krw):.2f}"])
    table(["등급분류 수수료", "월 현금($, M=24)", "비관 N", "기준 N", "낙관 N", "기준 ÷G", "현금 합($) ↔ 상한 80.15"], rows)

    print("### P2b 9팀 3회차 R6 [구판] 재현 (도메인 제외, e = 0.685) ↔ 4회차 입력 (= 9팀 현행 85 02 L336~337)")
    rows = []
    for M in (24, 12):
        c = month_cost(cash=False, months=M)
        for a, r in ((1, 0.5), (1, 1.0), (2, 0.5), (2, 1.0)):
            n9 = need_plays(c, rpp(1, a=a, r=r, e=E_9TEAM))
            n4 = need_plays(c, rpp(1, a=a, r=r))
            rows.append([M, a, r, f"{c:.2f}", f"{n9:,}", f"{n4:,}", f"{n4/n9 - 1:+.1%}"])
    table(["M(개월)", "a", "r", "월 비용($)", "9팀 3회차 e 0.685 N [구판]", "4회차 e N (9팀 현행)", "차이"], rows)

    print("## P3 플레이 규모별 월 수익 ($, 수령 후)")
    vols = [("G (CG Basic 714)", G_UNIT), ("1만", 1e4), ("10만", 1e5), ("100만", 1e6), ("Blumgi 평균 (1억 ÷ 24개월)", 1e8 / 24)]
    table(["월 플레이", "비관", "기준", "낙관", f"현금 {month_cost(h=0):.2f} $ 충당 (기준)", "시간 포함 M=24 충당 (기준)"],
          [[lab, *[f"{n * rpp(i) / 1000:,.2f}" for i in range(3)], "예" if n * rpp(1) / 1000 >= month_cost(h=0) else "아니오",
            "예" if n * rpp(1) / 1000 >= month_cost() else "아니오"] for lab, n in vols])
    print("Blumgi = 1인 포털 사례 (9팀 W-P4 [확인·자가보고]), 장르 다름(물리 퍼즐) → 도달 근거 아님\n")

    print("## P4 방향별 개발 시간·일정·상한 적합 (1팀 04 6.1, 05 4.2)")
    rows = []
    for c in ("A", "B"):
        lo, hi = DIR_WEEKS[c]
        rows.append([DIR_NAME[c], f"{lo:g}~{hi:g}", f"{lo*WEEK_H:g}~{hi*WEEK_H:g}", f"{lo/IMPL_WEEKS:.1%}~{hi/IMPL_WEEKS:.1%}", f"{hi/G2_WEEKS:.1%}",
                     f"{OWNER_DIRECT_BASE + lo*WEEK_H:.1f}~{OWNER_DIRECT_BASE + hi*WEEK_H:.1f}",
                     "K10 발동" if OWNER_DIRECT_BASE + lo * WEEK_H > OWNER_H else "상한 안",
                     f"{OWNER_FIXED_H[1]/OWNER_H:.1%}"])
    table(["방향", "에이전트 작업 주", "× 12 h 환산(h)", f"작업 주 ÷ 구현 {IMPL_WEEKS}주 (D12-8)", "[구판] 상한 주 ÷ 12주", "소유자 직접 구현 누계(h)", "88 h 대비", "확정 소유자 h ÷ 88"], rows)
    print("개발 h (수익 사업 승격 시 대체 비용, revenue_model dev_hours): A 400 + 90 = 490 / B 400 + 132 = 532 [추정]\n")

    print("## P5 5회차 채점 (P1 포털 기준, 10항목 × 0~5점)")
    print("V1 기준 현금 손익분기 / V2 비관 현금 / V3 기준 시간 포함(88 h, M=24) / V4 비관 시간 포함 → 구간 = 필요 플레이 ÷ G (≤1 5, ≤3 4, ≤10 3, ≤30 2, ≤100 1, >100 0)")
    print(f"V5 상한·일정 적합 = min(구간 점수) = 두 비율(확정 소유자 h ÷ 88, 상한 작업 주 ÷ 구현 가용 {IMPL_WEEKS}주) 중 큰 쪽의 구간 (≤50% 5, ≤65% 4, ≤80% 3, ≤100% 2, >100% 0)")
    print("5회차 변경: V1·V2 = 등급분류 반영 현금 (D12-5), V3·V4 = 시간 포함 + 등급분류, V5 분모 12주 → 7주 (D12-8)\n")
    v_cash = [need_plays(month_cost(h=0), rpp(i)) for i in range(3)]
    v_time = [need_plays(month_cost(), rpp(i)) for i in range(3)]
    fixed_scores = {  # V6~V10 (03 2.1 정의, 근거 = 03 2.2)
        "A": (1, 2, 4, 0, 3),
        "B": (1, 2, 4, 0, 2),
    }
    res = {}
    rows = []
    for c in ("A", "B"):
        v5 = min(band_ratio(OWNER_FIXED_H[1] / OWNER_H), band_ratio(DIR_WEEKS[c][1] / IMPL_WEEKS))
        sc = (band_g(v_cash[1]), band_g(v_cash[0]), band_g(v_time[1]), band_g(v_time[0]), v5) + fixed_scores[c]
        res[c] = sc
        rows.append([DIR_NAME[c], *sc, sum(sc)])
    table(["방향", "V1", "V2", "V3", "V4", "V5", "V6", "V7", "V8", "V9", "V10", "합(50)"], rows)
    print(f"V1~V4 값: 현금 기준 {v_cash[1]:,} ({v_cash[1]/G_UNIT:.1f}G) / 현금 비관 {v_cash[0]:,} ({v_cash[0]/G_UNIT:.1f}G) / "
          f"시간 기준 {v_time[1]:,} ({v_time[1]/G_UNIT:.1f}G) / 시간 비관 {v_time[0]:,} ({v_time[0]/G_UNIT:.1f}G)")
    print("판정 구간 (03 2.1): 35 이상 진행 / 25~34 조건부 / 15~24 수익 사업 보류·저비용 실험만 / 14 이하 중단, 동률 폭 ±5\n")

    print("### P5a 4회차 → 5회차 점수 분해 (원인 1개씩 적용)")
    o_cash = [need_plays(month_cost(h=0, fee_krw=0), rpp(i)) for i in range(3)]
    o_time = [need_plays(month_cost(fee_krw=0), rpp(i)) for i in range(3)]
    rows = []
    for c in ("A", "B"):
        o5 = min(band_ratio(OWNER_FIXED_H[1] / OWNER_H), band_ratio(DIR_WEEKS[c][1] / G2_WEEKS))
        s4 = (band_g(o_cash[1]), band_g(o_cash[0]), band_g(o_time[1]), band_g(o_time[0]), o5) + fixed_scores[c]
        s_fee = (band_g(v_cash[1]), band_g(v_cash[0]), band_g(v_time[1]), band_g(v_time[0]), o5) + fixed_scores[c]
        s_low = (band_g(need_plays(month_cost(h=0, fee_krw=GCRB_KRW_LO), rpp(1))), band_g(need_plays(month_cost(h=0, fee_krw=GCRB_KRW_LO), rpp(0))),
                 s_fee[2], s_fee[3], res[c][4]) + fixed_scores[c]
        rows.append([DIR_NAME[c], sum(s4), f"{sum(s_fee)} ({sum(s_fee) - sum(s4):+d})", f"{sum(res[c])} ({sum(res[c]) - sum(s_fee):+d})",
                     sum(res[c]), f"{sum(s_low)}"])
    table(["방향", "4회차 (도메인만, 12주)", "+ 등급분류 90,000원 (D12-5)", "+ 구현 7주 (D12-8)", "5회차 합", "참고: 등급분류 45,000원 + 7주"], rows)


    print("### P5b 낙관·하방 1개씩 바꿀 때 V1~V4 합 (A·B 같음)")
    rows = []
    for lab, kw in (("a 2 (노출 2회/플레이)", {"a": 2}), ("a 0.5", {"a": 0.5}), ("r 1.00 (직접 유입만)", {"r": 1.0}),
                    ("e 9팀 0.685", {"e": E_9TEAM}), ("e 비관 배율·차단", {"e": e_web(0)}), ("e 낙관 배율", {"e": e_web(2)})):
        r1 = rpp(1, **kw)
        nc, nt = need_plays(month_cost(h=0), r1), need_plays(month_cost(), r1)
        rows.append([lab, f"{r1:.4f}", f"{nc:,}", band_g(nc), f"{nt:,}", band_g(nt)])
    table(["입력 변경 (나머지 기준)", "RPP", "현금 N", "V1", "시간 N", "V3"], rows)

    print("## P6 구 채점(P0·앱 참고 모델, +iOS 기준) 재채점: V7 경로 귀속 규칙 통일 + V6·V10 분리 전·후")
    rows = []
    old_fixed = {"A": (1, 2, 4, 0, 3), "B": (1, 2, 4, 0, 2)}
    for c in ("A", "B"):
        s = rm.scores(c)
        sc = tuple(s["sc"]) + old_fixed[c]
        pre = sc[:9]   # 분리 전 = V10 없음 (V6 에 콘텐츠 포함, 두 방향 모두 치명 미해소 → 1)
        rows.append([DIR_NAME[c], *[f"{x}" for x in sc], sum(sc), f"{sum(pre)}/45 ({sum(pre)*50/45:.1f}/50)"])
    table(["방향", "V1", "V2", "V3", "V4", "V5", "V6", "V7", "V8", "V9", "V10", "분리 후 합(50)", "분리 전 합"], rows)
    print("V1~V5 값 = revenue_model T18 기준 행 (P0 자체 도메인 + 앱, D2 보류 경로)\n")

    print(f"## P7 K3 작동성 모의 (포털 RPP, 시드 {SEED}, 10,000회)")
    t3 = rpp(0)
    print(f"K3 임계 = 비관 RPP {t3:.4f} $/1,000 플레이. 규칙: 주별 RPP n값 95% 신뢰구간 상한 < 임계 → 발동 / 하한 ≥ 임계 → 통과 / 그 사이 = 판별 불가 → **발동 처리(보수 기본값)**\n")
    rnd = random.Random(SEED)
    T95 = {4: 3.182, 8: 2.365, 12: 2.201}

    def sim(true, n, thr):
        fire = ind = ok = 0
        for _ in range(10000):
            xs = [true * (1 + WEEKLY_CV * rnd.gauss(0, 1)) for _ in range(n)]
            m = sum(xs) / n
            sd = math.sqrt(sum((x - m) ** 2 for x in xs) / (n - 1))
            lo, hi = m - T95[n] * sd / math.sqrt(n), m + T95[n] * sd / math.sqrt(n)
            if hi < thr:
                fire += 1
            elif lo >= thr:
                ok += 1
            else:
                ind += 1
        return fire / 100, ind / 100, ok / 100
    rows = []
    for lab, true in (("참값 = 기준", rpp(1)), ("참값 = 기준 × 0.5", rpp(1) * 0.5), ("참값 = 비관 × 1.5", t3 * 1.5), ("참값 = 비관", t3), ("참값 = 비관 × 0.5", t3 * 0.5)):
        for n in (4, 8, 12):
            f_, i_, o_ = sim(true, n, t3)
            rows.append([lab, f"{true:.4f}", n, f"{f_:.1f}%", f"{i_:.1f}%", f"{f_ + i_:.1f}%", f"{o_:.1f}%"])
    table(["가정", "참 RPP", "주 수", "발동(확정)", "판별 불가", "발동 처리 합", "통과"], rows)
    print("※ 주별 CV 0.30 [추정]. 실측 CV 가 크면 판별 불가 ↑ → 발동 처리 ↑ (보수 방향)\n")

    print("## P8 K6 작동성: 28일 3구간(84일) 임계")
    k6a = month_cost(h=0) * 12 * 28 / 365
    k6b = month_cost() * 12 * 28 / 365
    rows = []
    for lab, thr in (("K6a 현금 (도메인 + 등급분류 90,000원 ÷ 24)", k6a),
                     ("K6a 현금 (도메인 + 등급분류 45,000원 ÷ 24, 최저 경로)", month_cost(h=0, fee_krw=GCRB_KRW_LO) * 12 * 28 / 365),
                     ("K6b 시간 포함 88 h, M=24 + 등급분류", k6b),
                     ("[구판] K6a 도메인만", CASH_YEAR * 28 / 365), ("[구판] K6b 도메인만", month_cost(fee_krw=0) * 12 * 28 / 365)):
        rows.append([lab, f"{thr:.4f}", *[f"{need_plays(thr, rpp(i)):,}" for i in range(3)], f"{thr * 92 / 28:.2f}"])
    table(["기준", "28일 임계($)", "비관 필요 플레이/28일", "기준", "낙관", "92일 환산($)"], rows)
    print("9팀 K6P(b) = 게재 + 92일 적립 수익 < 100 EUR [추정 임계] ↔ K6b 92일 환산 (EUR 환율 미열람 [미확인])\n")

    print("## P9 9팀 공유 수치 대조 (9팀 85_strategy 현행판, 열람 2026-12-08)")
    w26 = OWNER_H * rm.WAGE_KRW / rm.FX_KRW_PER_USD
    w27 = (G1_H * rm.WAGE_KRW + (OWNER_H - G1_H) * WAGE_2027_KRW) / rm.FX_KRW_PER_USD
    n93 = need_plays(month_cost(cash=False), rpp(1, a=1, r=0.5))
    n46 = need_plays(month_cost(cash=False), rpp(1, a=2, r=0.5))
    n23 = need_plays(month_cost(cash=False), rpp(1, a=2, r=1.0))
    da = (OWNER_DIRECT_BASE + DIR_WEEKS["A"][0] * WEEK_H, OWNER_DIRECT_BASE + DIR_WEEKS["A"][1] * WEEK_H)
    table(["수치", "9팀 현행 값 (위치)", "2팀 5회차 값", "일치"], [
        ["소유자 상한", "88 h (85 03 L192)", f"{OWNER_H} h", "○"],
        ["현금 상한", "11.81 USD (85 03 L152) [구판: D8 개정 전]", f"{CASH_YEAR + fee_usd():.2f} USD (baseline-values v2 3장)", "기준값 추종 (9팀 재실행 대기, D12-5)"],
        ["88 h 현금 환산", "689.57 USD (85 03 L224)", f"{w26:.2f} USD", "○" if abs(w26 - 689.57) < 0.01 else "✕"],
        ["88 h 2027 최저임금 민감도 (G1 8 h 2026분 + 80 h 2027분)", "712.65 USD (85 03 L226)", f"{w27:.2f} USD", "○" if abs(w27 - 712.65) < 0.01 else "✕"],
        ["확정 소유자 h 누계 (Poki 거절 분기)", "55.80~60.80 (85 03 L219)", f"{OWNER_FIXED_H[0]:.2f}~{OWNER_FIXED_H[1]:.2f}", "○"],
        ["소유자 직접 구현 (A, 12 h/주 해석)", "141.8~171.8 (85 03 L228)", f"{da[0]:.1f}~{da[1]:.1f}", "○" if abs(da[0] - 141.8) < 0.01 and abs(da[1] - 171.8) < 0.01 else "✕"],
        ["P1 손익분기 a1·r0.5·M24 (도메인 제외)", "93,218 (85 02 L336~337)", f"{n93:,}", "○" if n93 == 93218 else "✕"],
        ["P1 손익분기 a2 또는 r1 (도메인 제외)", "46,609 (85 02 L337)", f"{n46:,}", "○" if n46 == 46609 else "✕"],
        ["P1 손익분기 a2·r1 (도메인 제외)", "23,305 (85 02 L336)", f"{n23:,}", "○" if n23 == 23305 else "✕"],
        ["참고: 9팀 3회차 83,847 / 41,924 [구판]", "폐기 (85 02 L342)", f"{need_plays(month_cost(cash=False), rpp(1, a=1, r=0.5, e=E_9TEAM)):,} / {need_plays(month_cost(cash=False), rpp(1, a=2, r=0.5, e=E_9TEAM)):,} (e 0.685 재현)", "재현 ○ (구판)"],
        ["CG Basic 월 환산", "714 (85 02 L341)", f"{G_UNIT:.1f}", "○"],
    ])
    c27 = month_cost(h=0) + w27 / 24
    n27 = need_plays(c27, rpp(1))
    print(f"2027 최저임금 민감도: 시간 포함 월 비용 {c27:.4f} $ → 기준 N {n27:,} 플레이/월 = {n27 / G_UNIT:.1f} G "
          f"(2026 기준 {need_plays(month_cost(), rpp(1)):,}), V3 구간 {band_g(n27)} (불변)\n")


if __name__ == "__main__":
    main()
