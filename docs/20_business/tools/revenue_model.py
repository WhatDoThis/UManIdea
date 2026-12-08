# -*- coding: utf-8 -*-
"""2팀 수익·비용 모델 재계산 스크립트 (검수 3회차·메인 결정 반영판, 2026-12-07).

- 지위 (메인 D2, 2026-12-07): 이 모델 = P0 자체 도메인 웹 + 앱(+Android·+iOS) 경로 **참고 모델** (앱·iOS 보류)
  4회차 판정 모델 = tools/portal_model.py (P1 웹 포털, 덧칠 순서+ ↔ 연쇄 번짐 대조군)
  컨셉 B = C1 염색 주문소 (메인 D4 제외) → 비교 참고 열로만 유지
- 검수 3회차 변경 (round-3.md 6.1):
  Q5  광고 제거율 기준 = 기하 중앙 0.001004 (웹 배율과 같은 규칙), V10 포함 → [미확인 유도] 표기
      eCPM 추세 기준 0.9 (S03 −11% 근거) / 비관 0.8 / 낙관 1.0, 잔존 생존 편향 할인 × 0.8 민감도 행, 비관 재정의 행(T24)
  Q3  T8s +Android = E07 Android eCPM 만, 배율 무반올림 저장(출력만 반올림), 잔존 합산 = 0~365일 366항
  Q6  (b) 시간 = 공통 52 h + 자기 시제품 h + 테스터 6 h + CMP 2 h (공통비 배분 규칙), Mac·부가세·종합소득세 민감도 행

- 표준 라이브러리만 사용, 네트워크 호출 없음
- 입력값은 상단 상수 표에만 둠. 출처 열 = 기호(문서 ID) 형식 → 줄 번호 어긋남 방지
  예: "01 E07" = 01_market-and-benchmarks.md 의 E07 행, "m02 F18" = members/02 의 F18 행
- 실행: python -I revenue_model.py > revenue_model_output.txt
- 02_monetisation-model.md · 03_viability-verdict.md 의 결과 표는 이 출력에서 옮김
- 검수 2회차 변경 (round-2.md):
  Q3  T12·V5 LTV = 앱 설치자 기준(L × 앱 단가 + 광고 제거 순수익), 웹 후원 × 웹 비중,
      배율 범위 = 현행 T14(B3 ÷ 자체) 에서 실행 시 산출, 원천징수 라벨 '전 광고 수익 × 0.7'
  Q5  광고 제거율 기준 0.002362(V03×V10 ~ 0.0045 중앙), 앱 eCPM = 해외 전체(E07 Android·E08 iOS)
      Android 비중 가중, B 노출 기준 = A 와 같은 값(구 기준 → 낙관), 비관 D7 0.02 [추정]
  Q6  시급 10,320 원(2026 최저임금), 환율 1,317 원/$, (b) 에 X0 56 h + 실험 52 h 포함, 복합 하방 행
  Q7  T13 에 V1~V5 합 변화 열, Android 비중·가격·수수료·eCPM 지역·노출·Poki 거절 행, 웹 단계 민감도(T19)
  Q8  경계 근접 표(T20), Q9 K3 임계 재산출(T21)·판별 불가 확률(T22)
- 일수 규약: 월 = 30일 고정. 연 고정비는 ÷ 12 로 월 환산. 월 수익 = $/인/일 × DAU × 30
  (12 × 30 = 360일 < 365일 → 연 수익 1.4% 과소 = 보수 쪽)
"""
import math
import random
import sys

sys.stdout.reconfigure(encoding="utf-8")  # Windows 콘솔 cp949 회피

# ---------------------------------------------------------------------------
# 0. 고정값
# ---------------------------------------------------------------------------
DAYS_PER_MONTH = 30          # 월 일수 [고정 규약]
# 환율: x-rates 2026-12-05 02:48 UTC 1 USD = 1,316.92 KRW [확인] https://www.x-rates.com/calculator/?from=USD&to=KRW&amount=1
FX_KRW_PER_USD = 1317
HORIZON_DAYS = 365           # 잔존 곡선 합산 기간 = 0~365일(366항: 0일 1.0 + 1~365일) [추정]
SCEN = ["비관", "기준", "낙관"]

# 앱 eCPM 플랫폼별 (01 E07 해외 전체 Android / 01 E08 해외 전체 iOS, S03 2025 상반기) [확인]
ECPM_AND = {"int": 2.34, "rew": 3.02, "ban": 0.18}
ECPM_IOS = {"int": 7.52, "rew": 9.76, "ban": 0.19}
# 지역 민감도 전용: 01 E01 한·일 Android (배너는 판독 불가 → E07 0.18)
ECPM_E01 = {"int": 3.90, "rew": 6.87, "ban": 0.18}
# US proxy: 01 E03 Europe+North America Android (S03 2025 H1) [confirmed] -> T12c (review r3 Q12)
ECPM_E03 = {"int": 4.36, "rew": 8.90, "ban": 1.05}

# ---------------------------------------------------------------------------
# 1. 공통 입력 (두 컨셉 같은 값) : (비관, 기준, 낙관), 단위, 출처(기호), 확인
# ---------------------------------------------------------------------------
COMMON = {
    "D1":        ((0.10, 0.22, 0.30), "비율", "01 R03 / R01 / R02", "[확인·2차]"),
    # 비관 D7: 2025 하위 25% 원문 부재 → 기준 0.04 × (D1 하위 25% ÷ 중앙값 ≈ 0.5) = 0.02 [추정] (검수 2회차 Q5)
    "D7":        ((0.02, 0.04, 0.06), "비율", "[추정] 0.04 × 0.5 / 01 R04 / R05", "비관 [추정], 기준·낙관 [확인·2차]"),
    "D30":       ((0.0035, 0.007, 0.016), "비율", "[추정] 0.007 × 0.5 / 01 R07 / R08", "비관 [추정], 기준·낙관 [확인·2차]"),
    # Android 비중: StatCounter 2026-11 세계 72.06% / 한국 55.66% / 미국 43.27% [확인]
    #   비관 0.8 (eCPM 낮은 Android 쪽) / 기준 0.7 (세계 0.72 이하) / 낙관 0.5 (한국 0.56 이하)
    "and_share": ((0.8, 0.7, 0.5), "비율", "01 M1 StatCounter 세계·한국", "[확인] 점유율, 설치 비중 대용 [추정]"),
    # eCPM 추세 (검수 3회차 Q5): S03 해외 Android 전면 2.63 → 2.34 (−11%) → 기준 × 0.9 (1회 하락 지속),
    #   비관 × 0.8 (같은 폭 2회), 낙관 × 1.0 (하락 정지) [추정]
    "ecpm_trend": ((0.8, 0.9, 1.0), "배수", "01 3.1 추세 (−11%)", "[추정]"),
    "fill":      ((0.50, 0.70, 0.85), "비율", "01 E32 범위 참고(홍보)", "[추정]"),
    # Google: 첫 100만 USD 10% + 결제 수수료(출시 시장 5%, 한국 미발표) → 기준 15% [추정]
    "gp_fee":    ((0.25, 0.15, 0.10), "비율", "01 S2 (일반 표, 한국 적용 추정)", "요율 [확인: 일반 표], 결제 5%·한국 적용 [추정]"),
    "ap_fee":    ((0.15, 0.15, 0.15), "비율", "01 S3", "[확인]"),
    # 광고 제거 구매율 (검수 2회차 Q5): 비관 V03 0.32% × V10 7% = 0.000224 / 기준 = (0.000224 + 0.0045) ÷ 2 = 0.002362
    #   낙관 = 0.0045 (V03 전 상품 결제자 하단 = 상한 쪽 대용). 구 낙관 0.010(1팀 '1% 안팎')은 근거 없음 → 폐기
    # 검수 3회차 Q1·Q5: 기준 = 기하 중앙 √(0.000224 × 0.0045) = 0.001004 (웹 배율과 같은 대표값 규칙). 비관·기준 = V10 [미확인] 유도
    "conv_na":   ((0.000224, 0.001004, 0.0045), "비율(앱 신규 1인)", "01 V03×V10 / 기하 중앙 / V03 대용", "비관·기준 [미확인 유도: V10], 낙관 [확인: 대용 상한]"),
    "price_na":  ((1.99, 2.99, 4.99), "$/건", "URL 없음 (m01 V14 표본 1 사용 금지)", "[추정]"),
    # 웹 eCPM 배율: 실행 시 T14(B3 ÷ 자체 웹 수명 수익)에서 산출 → 아래 _calibrate() 가 채움
    "web_ecpm_f": ((None, None, None), "배율(웹 ÷ 앱)", "01 B3 / T14 실행 시 산출", "[추정: 사례 1건 보정]"),
    "adblock":   ((0.30, 0.0, 0.0), "비율(웹 노출 중 차단)", "01 E36 (GWI 29.5%, 2차)", "[확인·2차] 사용률, 노출 차단율 대용 [추정]"),
}
OLD_LOW_F = 0.066          # 구판 비관 배율 → '[추정: 보수 하한]' 민감도 행 전용
APP_PROXY_F = 1.0          # '앱 대용 상단' 배율 (참고 열 전용)
APP_PROXY_ADBLOCK = 0.20   # 앱 대용 상단 열에만 차단 적용 [추정]

# 고정비 (01 7장 S1·S3, 01 7장 도메인)
APPLE_YEAR = 99.0          # 01 S3 [확인]
DOMAIN_YEAR = 11.81        # 01 7장 Porkbun 등록가 [확인]
DOMAIN_RENEW_UPPER = 20.0  # 갱신가 [추정 상한] → 민감도 전용
GPLAY_ONCE = 25.0          # 01 S1 [확인]

STAGES = {
    "웹": DOMAIN_YEAR / 12,
    "+Android": (DOMAIN_YEAR + GPLAY_ONCE) / 12,
    "+iOS": (DOMAIN_YEAR + GPLAY_ONCE + APPLE_YEAR) / 12,
}
FIXED_YEAR = APPLE_YEAR + DOMAIN_YEAR            # 110.81 $/년 (2년차 이후)
FIXED_YEAR1 = FIXED_YEAR + GPLAY_ONCE            # 135.81 $/첫해
FIXED_MONTH_Y1 = FIXED_YEAR1 / 12
FIXED_MONTH_Y2 = FIXED_YEAR / 12

# 기회비용: 2026 최저임금 10,320 원/h [확인] 고용노동부 고시 제2025-47호 https://www.bokjiro.go.kr/ssis-tbu/cms/pc/news/news/1308402_1114.html
WAGE_KRW = 10320
RECOVERY_MONTHS = 24       # 개발비 회수 목표 기간(월) [추정]
EXPERIMENT_H = (44, 52)    # 실험 X1~X7 합계 h (03 5장, 구판) → 공통비
PROTO_H = {"A": 24, "B": 24}  # X0 시제품 h [추정] (B = 연쇄 번짐 샘플 존재 → A 와 같은 값)
TESTER_H = 6               # 테스터 모집·관찰 6 h (검수 3회차 Q6, 47.02 $) [추정]
CMP_H = 2                  # CMP(동의 관리) 설정 2 h, 비용 0 $ (Google 인증 CMP 무료 [미확인]) [추정]
# 공통비 배분 규칙 (검수 3회차 Q6): 컨셉별 = 공통(실험 상한 52 + 테스터 6 + CMP 2) + 자기 시제품 h
COMMON_EXTRA_H = EXPERIMENT_H[1] + TESTER_H + CMP_H
OPP_EXTRA = {c: COMMON_EXTRA_H + h for c, h in PROTO_H.items()}   # A 84 / B 92 h
OPP_EXTRA_H = OPP_EXTRA["A"]   # 하위 호환 (출력 표시용)
MAC_LOWER = 599.0          # Mac 구매 하한 [추정: 가격 미열람] → +iOS 민감도 전용, ÷ 24개월
VAT = 0.10                 # 부가세 10% (가격 ÷ 1.1) 민감도 [확인: 세율 일반], 앱 마켓 대리 징수 범위 [미확인]
INCOME_TAX_LOW = 0.06      # 종합소득세 최저 구간 6% 민감도 [확인: 세율표 일반, 적용 여부 3팀]
WITHHOLD = 0.30            # 원천징수 최대 30% (m02, 세금 정보 미제출 시) → 민감도

# 운영 한도 (m02 F6·F7·F8·F18), 2026-12-05 재열람 [확인]
#   Cloudflare https://developers.cloudflare.com/workers/platform/pricing/ (Workers·KV·D1 같은 페이지)
#   Sentry https://sentry.io/pricing/ (Developer 5,000 오류, Team 29 $/월 월 결제)
SENTRY_FREE = 5000
SENTRY_PAID = 29.0
ERR_PER_USER_DAY = 0.01    # 오류/인/일 [추정]
WORKERS_FREE_DAY = 100000
D1_WRITE_FREE_DAY = 100000
D1_READ_FREE_DAY = 5000000
KV_WRITE_FREE_DAY = 1000
PAID_BASE = 5.0
WORKERS_INCL_MONTH = 10_000_000; WORKERS_OVER = 0.30
D1_WRITE_INCL_MONTH = 50_000_000; D1_WRITE_OVER = 1.00
KV_WRITE_INCL_MONTH = 1_000_000; KV_WRITE_OVER = 5.00

# ---------------------------------------------------------------------------
# 2. 컨셉별 입력 : (비관, 기준, 낙관)
# ---------------------------------------------------------------------------
CONCEPT = {
    "A": {
        "name": "덧칠 순서+",
        "web_share":  ((0.9, 0.8, 0.6), "비율", "1팀 질문 3 '웹 먼저'", "[추정]"),
        "web_payout": ((0.50, 0.68, 0.80), "비율", "[추정] / 01 E30 / E29", "[추정: E30 가정값], H5 배분 [미확인]"),
        "imp_int":    ((0.5, 1.0, 2.0), "회/인/일(7일차 이후)", "m03 #4 결과 화면 1곳", "[추정]"),
        "imp_rew":    ((0.1, 0.2, 0.5), "회/인/일", "m03 #5 힌트 1곳(M5)", "[추정]"),
        "imp_ban":    ((1.0, 1.0, 2.0), "회/인/일", "m03 M6 결과 화면 배너만", "[추정]"),
        # 개발 h (4회차): 구 A 400 + 덧칠+ 보완 7항목 상한 90 (1팀 05 4.2: 5.0~7.5 작업 주 × 12 h = 60~90 h) [추정]
        "dev_hours": 490, "maint_hours_year": 40,
        "dev_parts": (("핵심 규칙·판 생성기", 120), ("365판 + 60판 검수", 100), ("UI·첫 60초", 80),
                      ("웹 광고·분석 연동", 40), ("앱 포장·스토어 제출", 40), ("시험·버그", 20),
                      ("덧칠+ 보완 7항목 (1팀 05 4.2, 7.5주 × 12 h)", 90)),
        "maint_parts": (("콘텐츠(2년차 묶음 생성 포함)", 40),),
        "server": None,
    },
}
# B = 연쇄 번짐 (메인 D4 실험 대조군). 수익 입력 = A 와 같은 값 (실측 0건, 차등 근거 없음 → 동일 처리 [추정])
#   개발 h: 구 A 400 + 1팀 04 6.1 안2 상한 11.0 작업 주 × 12 h = 132 → 532 (규칙 엔진 신규 → 공통부 차감 없음 = 보수) [추정]
CONCEPT["B"] = {k: v_ for k, v_ in CONCEPT["A"].items()}
CONCEPT["B"].update({
    "name": "연쇄 번짐 (대조군)",
    "dev_hours": 532, "maint_hours_year": 40,
    "dev_parts": (("공통 껍데기·판 묶음·UI·광고·포장·시험 (구 A 견적)", 400),
                  ("연쇄 규칙·생성기 연구·난이도 60판 (1팀 04 6.1 안2, 11.0주 × 12 h)", 132)),
    "maint_parts": (("콘텐츠(판 묶음 생성)", 40),),
    "server": None,
})
# 구 C1 염색 주문소 순위표 설계 (메인 D4 제외) → T7 서버 한도 참고 전용
C1_SERVER = {"s": 3, "k": 2, "q": 2, "rows": 100}
B_OLD_IMP = {"imp_int": 2.0, "imp_rew": 0.3, "imp_ban": 3.0}   # 구 C1 노출 기준 (4회차 미사용, 기록용)

REF = {
    "cos_conv": 0.003, "cos_price": 1.99,
    "sub_conv": 0.002, "sub_price": 1.99, "sub_months": 3,
    "don_conv": 0.001, "don_amount": 3.0, "don_fee": 0.0,
    "lic_price": 500.0, "lic_count": 2,
}

REACH = {
    "비관": ("N", 1000, "01 A5 누적 1,000명을 월 유입으로 간주(유리한 해석)"),
    "기준": ("DAU", 350, "01 A4 하루 완료 약 350명(표본 1)"),
    "낙관": ("DAU", 1000, "[추정] 근거 없음 (A4 의 약 3배)"),
}

REDTEAM = {"A": (0.000421, 896), "B": (0.000310, 1757)}   # m05 8.3
ADSENSE_MIN = 100.0
PAYOUT_MONTHS = 12
# 01 B3: 웹 수입(사용권료+광고, 총·순 불명) 2만 $ ÷ 이용자 5천만~6천만(모바일 포함, 두 값 상충) [확인·자가보고]
B3_PER_USER = (20000 / 60e6, 20000 / 50e6)
CTR_ASSUMED = 0.01          # K3 표본 산출용 광고 반응률 [추정]
WEEKLY_CV = 0.30            # K3 주별 eCPM 변동계수 [추정]

CPI = [
    ("01 C01", "퍼즐 미국 Android", 4.81),
    ("01 C02", "퍼즐 일본 Android", 2.40),
    ("01 C05", "하이퍼캐주얼 미국 Android", 1.55),
    ("01 C08", "전 게임 세계 평균", 0.56),
    ("01 C03", "퍼즐 베트남 Android", 0.22),
]


# ---------------------------------------------------------------------------
# 3. 계산 함수
# ---------------------------------------------------------------------------
def v(d, key, i):
    return d[key][0][i]


def first_over(limit, use):
    return math.floor(limit / use) + 1


def retention_curve(d1, d7, d30):
    r = [1.0]
    for t in range(1, HORIZON_DAYS + 1):
        if t <= 7:
            r.append(d1 * (d7 / d1) ** ((t - 1) / 6))
        elif t <= 30:
            r.append(d7 * (d30 / d7) ** ((t - 7) / 23))
        else:
            r.append(d30 * (d30 / d7) ** ((t - 30) / 23))
    return r


def curve_from(d1, d7, d30):
    r = retention_curve(d1, d7, d30)
    L = sum(r)
    parts = {"0일": r[0], "1일": r[1], "2~6일": sum(r[2:7]), "7일": r[7],
             "8~29일": sum(r[8:30]), "30일": r[30], "31~365일": sum(r[31:])}
    return {"L": L, "s7": sum(r[7:]) / L, "parts": parts, "d": (d1, d7, d30)}


def curve_stats(i):
    return curve_from(*(v(COMMON, k, i) for k in ("D1", "D7", "D30")))


def getter(c, i, ov):
    def g(key):
        if ov and key in ov:
            return ov[key]
        if c and key in CONCEPT[c]:
            return v(CONCEPT[c], key, i)
        return v(COMMON, key, i)
    return g


def app_ecpm(i, ov=None):
    g = getter(None, i, ov)
    if ov and "ecpm" in ov:
        base = ov["ecpm"]
    else:
        a = g("and_share")
        base = {k: a * ECPM_AND[k] + (1 - a) * ECPM_IOS[k] for k in ECPM_AND}
    sc = g("ecpm_trend") * (ov.get("ecpm_scale", 1.0) if ov else 1.0)
    return {k: x * sc for k, x in base.items()}


def store_fee(i, stage="+iOS", ov=None):
    g = getter(None, i, ov)
    gp = g("gp_fee")
    if stage == "+Android":
        return gp
    a = g("and_share")
    return a * gp + (1 - a) * g("ap_fee")


def ad_rev(c, i, ov=None):
    """1인당 일 광고 수익. ov 로 입력을 바꿔 민감도·분기 계산."""
    g = getter(c, i, ov)
    st = ov["curve"] if ov and "curve" in ov else curve_stats(i)
    fill = g("fill")
    ec = app_ecpm(i, ov)
    wf = g("web_ecpm_f") * (1 - g("adblock")) * g("web_payout")
    h5_fail = bool(ov and ov.get("h5_fail"))
    rm = ov.get("rev_mult", 1.0) if ov else 1.0
    rows = []
    for fmt, ik, ek, use_s7 in (("전면", "imp_int", "int", True), ("보상형", "imp_rew", "rew", False), ("배너", "imp_ban", "ban", False)):
        imp = g(ik)
        eff = imp * (st["s7"] if use_s7 and not (ov and ov.get("no_m2")) else 1.0)
        e = ec[ek]
        app = eff * e / 1000 * fill * rm
        web = 0.0 if (h5_fail and fmt != "배너") else app * wf
        rows.append((fmt, imp, eff, e, fill, app, web))
    app_t = sum(x[5] for x in rows)
    web_t = sum(x[6] for x in rows)
    w = g("web_share")
    mix = w * web_t + (1 - w) * app_t
    return {"rows": rows, "app": app_t, "web": web_t, "w": w, "mix": mix, "L": st["L"], "s7": st["s7"], "wf": wf, "ecpm": ec}


def _calibrate():
    """웹 배율 = B3 1인 웹 수입 ÷ 자체 웹 1인 수명 수익(배율 1.0, 차단 0). 두 컨셉 범위의 합집합."""
    COMMON["web_ecpm_f"] = ((1.0, 1.0, 1.0),) + COMMON["web_ecpm_f"][1:]
    out = {}
    for c in CONCEPT:
        a1 = ad_rev(c, 1, {"web_ecpm_f": 1.0, "adblock": 0.0})
        lw1 = a1["L"] * a1["web"]
        out[c] = (lw1, B3_PER_USER[0] / lw1, B3_PER_USER[1] / lw1)
    lo = min(x[1] for x in out.values())
    hi = max(x[2] for x in out.values())
    geo = math.sqrt(lo * hi)
    COMMON["web_ecpm_f"] = ((lo, geo, hi),) + COMMON["web_ecpm_f"][1:]   # 무반올림 저장 (검수 3회차 Q3)
    return out, lo, geo, hi


CALIB, F_LO, F_GEO, F_HI = _calibrate()


def iap(c, i, ov=None, ad=None, stage="+iOS"):
    """광고 제거 일회 구매. 앱 신규 1인당 순수익 → DAU 1인·1일 환산."""
    g = getter(c, i, ov)
    ad = ad or ad_rev(c, i, ov)
    w = ad["w"]
    fee = store_fee(i, stage, ov)
    conv, price = g("conv_na"), g("price_na")
    gross = conv * price / (1 + VAT) if (ov and ov.get("vat")) else conv * price
    net_fee = gross * (1 - fee)
    lost = conv * ad["L"] * ad["app"]
    per_app_user = net_fee - lost
    per_dau_day = (1 - w) * per_app_user / ad["L"]
    return {"conv": conv, "price": price, "fee": fee, "gross": gross, "net_fee": net_fee,
            "lost": lost, "per_app_user": per_app_user, "per_dau_day": per_dau_day}


def ltv_app(c, i, ov=None):
    """앱 설치자 LTV (검수 2회차 Q3·Q12): L × 앱 광고 $/인/일 + 광고 제거 순수익($/앱 신규)."""
    a = ad_rev(c, i, ov)
    p = iap(c, i, ov, ad=a)
    return a["L"] * a["app"] + p["per_app_user"], a, p


def server_cost(c, dau, design="D1", sv_override=None):
    sv = sv_override if sv_override else CONCEPT[c]["server"]
    cost = 0.0
    if dau * ERR_PER_USER_DAY * DAYS_PER_MONTH > SENTRY_FREE:
        cost += SENTRY_PAID
    if sv is None:
        return cost
    s, k, q, rows = sv["s"], sv["k"], sv["q"], sv["rows"]
    paid = False
    over = 0.0
    if design == "D1":
        if dau * s * k > D1_WRITE_FREE_DAY or dau * (s + q) > WORKERS_FREE_DAY or dau * q * rows > D1_READ_FREE_DAY:
            paid = True
            over += max(0, dau * (s + q) * DAYS_PER_MONTH - WORKERS_INCL_MONTH) * WORKERS_OVER / 1e6
            over += max(0, dau * s * k * DAYS_PER_MONTH - D1_WRITE_INCL_MONTH) * D1_WRITE_OVER / 1e6
    else:
        if dau * s > KV_WRITE_FREE_DAY or dau * (s + q) > WORKERS_FREE_DAY:
            paid = True
            over += max(0, dau * s * DAYS_PER_MONTH - KV_WRITE_INCL_MONTH) * KV_WRITE_OVER / 1e6
            over += max(0, dau * (s + q) * DAYS_PER_MONTH - WORKERS_INCL_MONTH) * WORKERS_OVER / 1e6
    return cost + (PAID_BASE + over if paid else 0.0)


def dev_cost_usd(c, wage=WAGE_KRW, extra=True):
    return (CONCEPT[c]["dev_hours"] + (OPP_EXTRA[c] if extra else 0)) * wage / FX_KRW_PER_USD


def maint_month_usd(c, wage=WAGE_KRW):
    return CONCEPT[c]["maint_hours_year"] * wage / FX_KRW_PER_USD / 12


def monthly_cost(c, dau, opp=False, fixed=FIXED_MONTH_Y1, wage=WAGE_KRW):
    m = fixed + server_cost(c, dau)
    if opp:
        m += dev_cost_usd(c, wage) / RECOVERY_MONTHS + maint_month_usd(c, wage)
    return m


def breakeven(c, arpdau, opp=False, fixed=FIXED_MONTH_Y1, wage=WAGE_KRW):
    if arpdau <= 0:
        return None
    d = 0
    for _ in range(200):
        need = math.ceil(monthly_cost(c, d, opp, fixed, wage) / (arpdau * DAYS_PER_MONTH))
        if need == d:
            return d
        if need > 10_000_000:
            return None
        d = need
    return None


def need_n(dau, L):
    return math.ceil(dau * DAYS_PER_MONTH / L)


BANDS = ((50, 5), (150, 4), (350, 3), (1000, 2), (5000, 1))
CPI_BANDS = ((1, 5), (2, 4), (3, 3), (5, 2), (10, 1))


def band(dau):
    if dau is None:
        return 0
    for lim, sc in BANDS:
        if dau <= lim:
            return sc
    return 0


def band_cpi(x):
    for lim, sc in CPI_BANDS:
        if x < lim:
            return sc
    return 0


def scores(c, ov=None, branch="가"):
    """V1~V5 (03 2.1). V2 = 비관 고정. ov 의 fixed·wage 키 반영."""
    ov = ov or {}
    fixed = ov.get("fixed", FIXED_MONTH_Y1)
    wage = ov.get("wage", WAGE_KRW)
    a = ad_rev(c, 1, ov)
    arp = a["mix"] + (iap(c, 1, ov, ad=a)["per_dau_day"] if branch == "나" else 0.0)
    v1 = breakeven(c, arp, fixed=fixed)
    ah = ad_rev(c, 1, {**ov, "h5_fail": True})
    v3 = breakeven(c, ah["mix"], fixed=fixed)
    v4 = breakeven(c, arp, opp=True, fixed=fixed, wage=wage)
    v2 = breakeven(c, ad_rev(c, 0)["mix"])
    ltv, _, _ = ltv_app(c, 1, ov)
    v5 = 0.22 / ltv if ltv > 0 else float("inf")
    sc = (band(v1), band(v2), band(v3), band(v4), band_cpi(v5))
    return {"v": (v1, v2, v3, v4, v5), "sc": sc, "sum": sum(sc), "arp": arp, "L": a["L"]}


# ---------------------------------------------------------------------------
# 4. 출력 도우미
# ---------------------------------------------------------------------------
def usd(x, n=2):
    return f"{x:,.{n}f}"


def krw(x):
    return f"{round(x * FX_KRW_PER_USD):,}"


def table(head, rows):
    print("| " + " | ".join(head) + " |")
    print("|" + "|".join(["---"] * len(head)) + "|")
    for r in rows:
        print("| " + " | ".join(str(x) for x in r) + " |")
    print()


def fmt_be(x):
    return "도달 불가" if x is None else f"{x:,}"


# ---------------------------------------------------------------------------
# 5. 출력
# ---------------------------------------------------------------------------
def main():
    print("# revenue_model.py 출력 (2팀, 검수 3회차·메인 결정 반영판, 참고 모델: P0·앱 경로 = D2 보류, A = 덧칠 순서+, B = 연쇄 번짐 대조군)")
    print(f"고정값: 월 {DAYS_PER_MONTH}일(연 고정비 ÷ 12, 360 < 365 → 연 수익 1.4% 과소), 환율 {FX_KRW_PER_USD:,}원/$ (x-rates 2026-12-05), 시급 {WAGE_KRW:,}원 (2026 최저임금), 잔존 합산 0~{HORIZON_DAYS}일({HORIZON_DAYS+1}항)\n")

    print("## T0 입력 표 (공통)")
    table(["기호", "단위", "비관", "기준", "낙관", "출처", "확인"],
          [[k, u, *[f"{x:g}" for x in vals], src, lv] for k, (vals, u, src, lv) in COMMON.items()])
    print("### T0a 앱 eCPM (Android 비중 가중: a × E07 + (1 − a) × E08, × 추세)")
    table(["시나리오", "Android 비중", "추세", "전면", "보상형", "배너"],
          [[s, f"{v(COMMON,'and_share',i):g}", f"{v(COMMON,'ecpm_trend',i):g}"] + [f"{app_ecpm(i)[k]:.4f}" for k in ("int", "rew", "ban")] for i, s in enumerate(SCEN)])
    print(f"참고 열: 앱 대용 상단 배율 {APP_PROXY_F:g} (차단 {APP_PROXY_ADBLOCK:g}), 구판 보수 하한 {OLD_LOW_F:g}, 기준 입력 아님\n")
    print("## T0b 입력 표 (컨셉별)")
    rows = []
    for c in CONCEPT:
        for k in ("web_share", "web_payout", "imp_int", "imp_rew", "imp_ban"):
            vals, u, src, lv = CONCEPT[c][k]
            rows.append([c, k, u, *[f"{x:g}" for x in vals], src, lv])
    table(["컨셉", "기호", "단위", "비관", "기준", "낙관", "출처", "확인"], rows)

    print("## T1 잔존 곡선 → 1인 수명 활동일 L, 7일차 이후 비중 s7")
    rows = []
    for i, s in enumerate(SCEN):
        st = curve_stats(i)
        p = st["parts"]
        rows.append([s, f"{st['d'][0]:g}/{st['d'][1]:g}/{st['d'][2]:g}"] + [f"{p[k]:.4f}" for k in p] + [f"{st['L']:.4f}", f"{st['s7']:.4f}"])
    table(["시나리오", "D1/D7/D30", "0일", "1일", "2~6일", "7일", "8~29일", "30일", "31~365일", "L(일)", "s7"], rows)

    print("## T2 광고 형식별 1인당 일 수익 ($/인/일)")
    print("식: 유효 노출 = 노출 × (전면만 s7) → 앱 = 유효 노출 × eCPM ÷ 1,000 × 채움률 → 웹 = 앱 × 웹 eCPM 배율 × (1 − 차단) × 웹 수령\n")
    rows = []
    for c in CONCEPT:
        for i, s in enumerate(SCEN):
            a = ad_rev(c, i)
            for fmt, imp, eff, e, fill, app, web in a["rows"]:
                rows.append([c, s, fmt, f"{imp:g}", f"{eff:.4f}", f"{e:.4f}", f"{fill:g}", f"{app:.6f}", f"{web:.7f}"])
    table(["컨셉", "시나리오", "형식", "노출(회/인/일)", "유효 노출", "eCPM($/1,000회)", "채움률", "앱($/인/일)", "웹($/인/일)"], rows)

    print("## T3 1인당 일 광고 수익 합계와 DAU 1,000 / 10,000 수익")
    print("식: 혼합 = 웹 비중 × 웹 + (1 − 웹 비중) × 앱 → 월 = 혼합 × DAU × 30\n")
    rows = []
    for c in CONCEPT:
        for i, s in enumerate(SCEN):
            a = ad_rev(c, i)
            m = a["mix"]
            rows.append([c, s, f"{a['app']:.6f}", f"{a['web']:.7f}", f"{a['wf']:.4f}", f"{a['w']:g}", f"{m:.6f}",
                         usd(m * 1000 * 30), usd(m * 10000 * 30), krw(m * 10000 * 30)])
        a = ad_rev(c, 1, {"web_ecpm_f": APP_PROXY_F, "adblock": APP_PROXY_ADBLOCK})
        m = a["mix"]
        rows.append([c, "참고: 앱 대용 상단(배율 1.0)", f"{a['app']:.6f}", f"{a['web']:.7f}", f"{a['wf']:.4f}", f"{a['w']:g}", f"{m:.6f}",
                     usd(m * 1000 * 30), usd(m * 10000 * 30), krw(m * 10000 * 30)])
    table(["컨셉", "시나리오", "앱 합계", "웹 합계", "웹 계수", "웹 비중", "혼합($/인/일)", "DAU1천 월($)", "DAU1만 월($)", "DAU1만 월(원)"], rows)

    print("## T4 광고 제거 일회 구매 (앱 한정, 서버 불필요)")
    print("식: 신규 앱 1인당 순수익 = 전환율 × 가격 × (1 − 수수료) − 전환율 × L × 앱 광고 수익 → DAU 환산 = (1 − 웹 비중) × 순수익 ÷ L\n")
    rows = []
    for c in CONCEPT:
        for i, s in enumerate(SCEN):
            a = ad_rev(c, i)
            p = iap(c, i, ad=a)
            rows.append([c, s, f"{p['conv']:g}", f"{p['price']:g}", f"{p['fee']:.3f}", f"{p['gross']:.6f}", f"{p['net_fee']:.6f}", f"{p['lost']:.6f}",
                         f"{p['per_app_user']:.6f}", f"{p['per_dau_day']:.6f}", usd(p['per_dau_day'] * 1000 * 30)])
    table(["컨셉", "시나리오", "전환율", "가격($)", "수수료", "총액($/앱 신규)", "수수료 후", "잃는 광고", "순수익($/앱 신규)", "$/DAU/일", "DAU1천 월($)"], rows)

    print("## T4b 스토어 수수료 혼합")
    print("식: +iOS 단계 = Android 비중 × Google + (1 − Android 비중) × Apple / +Android 단계 = Google\n")
    table(["시나리오", "Android 비중", "Google(결제 포함)", "Apple", "+Android", "+iOS 혼합"],
          [[s, f"{v(COMMON,'and_share',i):g}", f"{v(COMMON,'gp_fee',i):g}", f"{v(COMMON,'ap_fee',i):g}", f"{store_fee(i,'+Android'):.3f}", f"{store_fee(i):.3f}"] for i, s in enumerate(SCEN)])

    print("## T5 나머지 수단 참고 계산 (기준, 합계 미산입, 입력 전부 [추정])")
    print("식: 꾸밈·구독 = (1 − 웹 비중) × … ÷ L / 웹 후원 = 웹 비중 × 후원율 × 금액 × (1 − 수수료) ÷ L (검수 2회차 Q3: × w 추가)\n")
    rows = []
    for c in CONCEPT:
        a = ad_rev(c, 1)
        L, w, fee = a["L"], a["w"], store_fee(1)
        cos = (1 - w) * REF["cos_conv"] * REF["cos_price"] * (1 - fee) / L
        sub = (1 - w) * REF["sub_conv"] * REF["sub_price"] * REF["sub_months"] * (1 - fee) / L
        don = w * REF["don_conv"] * REF["don_amount"] * (1 - REF["don_fee"]) / L
        for lab, x in (("꾸밈", cos), ("구독", sub), ("웹 후원", don)):
            rows.append([c, lab, f"{x:.6f}", usd(x * 30000)])
    table(["컨셉", "수단", "$/DAU/일", "DAU1천 월($)"], rows)
    print(f"라이선스(일회): {REF['lic_price']:g} × {REF['lic_count']}건 = {REF['lic_price']*REF['lic_count']:,.0f} $, 반복 수익 아님\n")

    print("## T6 비용: 단계별 고정비")
    table(["단계", "식(첫해)", "첫해($)", "첫해 월($)", "2년차 이후 월($)"], [
        ["웹", f"도메인 {DOMAIN_YEAR:g}", usd(DOMAIN_YEAR), usd(STAGES['웹'], 4), usd(DOMAIN_YEAR / 12, 4)],
        ["+Android", f"{DOMAIN_YEAR:g} + {GPLAY_ONCE:g}", usd(DOMAIN_YEAR + GPLAY_ONCE), usd(STAGES['+Android'], 4), usd(DOMAIN_YEAR / 12, 4)],
        ["+iOS", f"{DOMAIN_YEAR:g} + {GPLAY_ONCE:g} + {APPLE_YEAR:g}", usd(FIXED_YEAR1), usd(STAGES['+iOS'], 4), usd(FIXED_MONTH_Y2, 4)],
        ["참고: 도메인 갱신 상한", f"{DOMAIN_RENEW_UPPER:g} [추정 상한]", usd(DOMAIN_RENEW_UPPER), usd(DOMAIN_RENEW_UPPER / 12, 4), "-"],
    ])

    print("## T7 유료 전환 지점 (첫 유료 DAU = ⌊한도 ÷ 1인 사용량⌋ + 1)")
    print("A·B(연쇄 번짐) = 서버 없음 → Sentry 행만 해당. 'C1' 행 = 구 C1 순위표 설계 참고 (메인 D4 제외)\n")
    sv = C1_SERVER
    s, k, q, rows_ = sv["s"], sv["k"], sv["q"], sv["rows"]
    th = [
        ["A·B", "Sentry 오류 5,000/월", f"DAU × {ERR_PER_USER_DAY} × 30 > 5,000", f"{first_over(SENTRY_FREE, ERR_PER_USER_DAY*30):,}", "29 $/월 (표본 축소로 0)"],
        ["C1 (KV 설계)", "KV 쓰기 1,000/일", f"DAU × s({s}) > 1,000", f"{first_over(KV_WRITE_FREE_DAY, s):,}", "5 $/월"],
        ["C1 (D1 설계)", "D1 행 쓰기 100,000/일", f"DAU × s × k({s*k}) > 100,000", f"{first_over(D1_WRITE_FREE_DAY, s*k):,}", "5 $/월"],
        ["C1", "Workers 요청 100,000/일", f"DAU × (s + q)({s+q}) > 100,000", f"{first_over(WORKERS_FREE_DAY, s+q):,}", "5 $/월"],
        ["C1 (D1 설계)", "D1 행 읽기 500만/일", f"DAU × q × 행({q*rows_}) > 5,000,000", f"{first_over(D1_READ_FREE_DAY, q*rows_):,}", "5 $/월에 포함"],
        ["C1 (D1 설계)", "Workers 포함량 1,000만/월", f"DAU × {s+q} × 30 > 10,000,000", f"{first_over(WORKERS_INCL_MONTH, (s+q)*30):,}", "+0.30 $/100만"],
        ["C1 (KV 설계)", "KV 포함량 100만/월", f"DAU × {s} × 30 > 1,000,000", f"{first_over(KV_WRITE_INCL_MONTH, s*30):,}", "+5.00 $/100만"],
    ]
    table(["컨셉", "한도", "넘는 조건(식)", "첫 유료 DAU", "전환 후"], th)
    print("### T7b 제출 수 s 별 구 C1 첫 유료 DAU (k=2, q=2, 참고)")
    table(["s(회/인/일)", "KV 설계", "D1 쓰기", "Workers"],
          [[ss, f"{first_over(KV_WRITE_FREE_DAY, ss):,}", f"{first_over(D1_WRITE_FREE_DAY, ss*2):,}", f"{first_over(WORKERS_FREE_DAY, ss+2):,}"] for ss in (1, 3, 5)])
    print("### T7c 월 비용 (DAU 별, +iOS 첫해 고정비, D1 설계)")
    table(["DAU", "A·B 월($)", "구 C1 D1 설계 월($, 참고)", "구 C1 KV 설계 서버·오류 수집만($)"],
          [[f"{d:,}", usd(monthly_cost('A', d)), usd(FIXED_MONTH_Y1 + server_cost('B', d, 'D1', C1_SERVER)), usd(server_cost('B', d, 'KV', C1_SERVER))] for d in (1000, 10000, 16667, 20001, 50000, 100000)])

    print("## T8 손익분기 DAU 와 필요 월 신규 유입 (+iOS 단계 첫해 고정비 = 전 단계)")
    print(f"식: (a) DAU = ⌈월 비용 ÷ ($/인/일 × 30)⌉, (b) 월 비용 + (개발 h + 공통 {COMMON_EXTRA_H} h + 자기 시제품 h: A {OPP_EXTRA['A']} / B {OPP_EXTRA['B']} h) × 시급 ÷ 환율 ÷ 24 + 유지비 / N = ⌈DAU × 30 ÷ L⌉\n")
    rows = []
    results = {}
    for c in CONCEPT:
        for br in ("가", "나"):
            for i, s in enumerate(SCEN):
                a = ad_rev(c, i)
                arp = a["mix"] + (iap(c, i, ad=a)["per_dau_day"] if br == "나" else 0.0)
                bea = breakeven(c, arp)
                beb = breakeven(c, arp, opp=True)
                results[(c, br, s)] = (arp, bea, beb, a["L"])
                rows.append([c, br, s, f"{arp:.6f}", fmt_be(bea), f"{need_n(bea, a['L']):,}", fmt_be(beb), f"{need_n(beb, a['L']):,}"])
    table(["컨셉", "갈래", "시나리오", "$/인/일", "(a) DAU", "(a) 월 신규 N", "(b) DAU", "(b) 월 신규 N"], rows)

    print("### T8s 단계별 손익분기 (a) DAU")
    print("식: 웹 단계 = ⌈도메인 월 ÷ (웹 $/인/일 × 30)⌉ (웹 단가) / +Android = (도메인 + 25) ÷ 12, 웹(기준 웹 단가) + 앱(E07 Android eCPM 만 × 추세), Google 수수료만 / +iOS = 전 고정비, 혼합 단가\n")
    rows = []
    for c in CONCEPT:
        for i, s in enumerate(SCEN):
            a = ad_rev(c, i)
            web_be = breakeven(c, a["web"], fixed=STAGES["웹"])
            # +Android = 앱 부분만 E07 Android eCPM (검수 3회차 Q3). 웹 부분 = 기준 웹 단가 유지 (배율은 기준 앱 eCPM 대비 보정값)
            aa = ad_rev(c, i, {"ecpm": ECPM_AND})
            mix_and = a["w"] * a["web"] + (1 - a["w"]) * aa["app"]
            aa_mix = dict(aa, mix=mix_and)
            and_ga = breakeven(c, mix_and, fixed=STAGES["+Android"])
            and_na = breakeven(c, mix_and + iap(c, i, {"ecpm": ECPM_AND}, ad=aa_mix, stage="+Android")["per_dau_day"], fixed=STAGES["+Android"])
            rows.append([c, s, f"{a['web']:.7f}", fmt_be(web_be), fmt_be(and_ga), fmt_be(and_na), fmt_be(results[(c, '가', s)][1]), fmt_be(results[(c, '나', s)][1])])
        a = ad_rev(c, 1, {"web_ecpm_f": APP_PROXY_F, "adblock": APP_PROXY_ADBLOCK})
        rows.append([c, "참고: 앱 대용 상단", f"{a['web']:.7f}", fmt_be(breakeven(c, a['web'], fixed=STAGES['웹'])), fmt_be(breakeven(c, a['mix'], fixed=STAGES['+Android'])), "-", fmt_be(breakeven(c, a['mix'])), "-"])
    table(["컨셉", "시나리오", "웹 $/인/일", "웹 단계", "+Android (가)", "+Android (나)", "+iOS (가)", "+iOS (나)"], rows)

    print("## T8b 기회비용 입력과 회수 기간")
    table(["컨셉", "개발 h", "X0·실험 h", "시급(원/h)", "개발비($)", "÷24개월($/월)", "유지(h/년)", "유지($/월)"],
          [[c, CONCEPT[c]["dev_hours"], OPP_EXTRA[c], f"{WAGE_KRW:,}", usd(dev_cost_usd(c)), usd(dev_cost_usd(c)/RECOVERY_MONTHS), CONCEPT[c]["maint_hours_year"], usd(maint_month_usd(c))] for c in CONCEPT])
    print("### T8c 개발·유지 시간 내역 [전부 추정]")
    rows = []
    for c in CONCEPT:
        for lab, h in CONCEPT[c]["dev_parts"]:
            rows.append([c, "개발", lab, h, usd(h * WAGE_KRW / FX_KRW_PER_USD)])
        rows.append([c, "개발", "합계", sum(h for _, h in CONCEPT[c]["dev_parts"]), usd(dev_cost_usd(c, extra=False))])
        rows.append([c, "X0·실험", f"자기 시제품 {PROTO_H[c]} + 실험 상한 {EXPERIMENT_H[1]} + 테스터 {TESTER_H} + CMP {CMP_H}", OPP_EXTRA[c], usd(OPP_EXTRA[c] * WAGE_KRW / FX_KRW_PER_USD)])
        for lab, h in CONCEPT[c]["maint_parts"]:
            rows.append([c, "유지(h/년)", lab, h, usd(h * WAGE_KRW / FX_KRW_PER_USD / 12) + " /월"])
    table(["컨셉", "구분", "항목", "h", "$"], rows)
    rows = []
    for c in CONCEPT:
        for br in ("가", "나"):
            for i, s in enumerate(SCEN):
                arp = results[(c, br, s)][0]
                for d in (1000, 10000):
                    profit = arp * d * 30 - monthly_cost(c, d) - maint_month_usd(c)
                    pb = f"{dev_cost_usd(c)/profit:,.1f}" if profit > 0 else "회수 불가"
                    rows.append([c, br, s, f"{d:,}", usd(arp*d*30), usd(monthly_cost(c, d)+maint_month_usd(c)), usd(profit), pb])
    table(["컨셉", "갈래", "시나리오", "DAU", "월 수익($)", "월 운영+유지($)", "월 잉여($)", "회수 기간(월)"], rows)

    print("## T9 1팀 질문 1 의 4칸 표 + D7 7% 상단 (+iOS 첫해, (a) DAU / N)")
    for c in CONCEPT:
        st_hi = curve_from(v(COMMON, "D1", 1), 0.07, v(COMMON, "D30", 1))
        rows = []
        for br, lab in (("가", "(가) 광고만·서버 없음"), ("나", "(나) 광고 + 광고 제거")):
            r = [lab]
            for s in ("비관", "기준"):
                arp, bea, beb, L = results[(c, br, s)]
                r.append(f"DAU {fmt_be(bea)} / N {need_n(bea, L):,}")
            # 검수 3회차 Q11: 1팀 전제 'D7 3.4% 단독(나머지 기준)' 열 추가
            for cv in (curve_from(v(COMMON, "D1", 1), 0.034, v(COMMON, "D30", 1)), st_hi):
                a = ad_rev(c, 1, {"curve": cv})
                arp = a["mix"] + (iap(c, 1, {"curve": cv}, ad=a)["per_dau_day"] if br == "나" else 0.0)
                be = breakeven(c, arp)
                r.append(f"DAU {be:,} / N {need_n(be, a['L']):,}")
            if br == "나":
                a = ad_rev(c, 1)
                arp = a["mix"] + iap(c, 1, {"conv_na": 0.002362}, ad=a)["per_dau_day"]
                be = breakeven(c, arp)
                r.append(f"DAU {be:,} / N {need_n(be, a['L']):,}")
            else:
                r.append("-")
            rows.append(r)
        print(f"### T9-{c} (D7 3.4% 단독 곡선 L {curve_from(v(COMMON, 'D1', 1), 0.034, v(COMMON, 'D30', 1))['L']:.4f} / D7 상단 곡선 L {st_hi['L']:.4f}, s7 {st_hi['s7']:.4f})")
        table(["갈래", "하단(비관)", "기본(기준)", "D7 3.4% 단독", "상단(D7 7%)", "(나) 구 기준 구매율 0.002362"], rows)
    print("### T9c 2년차 이후 고정비(110.81 $/년) 기준 (a) DAU")
    rows = []
    for c in CONCEPT:
        for br in ("가", "나"):
            rows.append([c, br] + [fmt_be(breakeven(c, results[(c, br, s)][0], fixed=FIXED_MONTH_Y2)) for s in SCEN])
    table(["컨셉", "갈래", "비관", "기준", "낙관"], rows)

    print("## T10 시나리오별 도달 참고와 손익 (+iOS 첫해)")
    rows = []
    for c in CONCEPT:
        for i, s in enumerate(SCEN):
            kind, val, src = REACH[s]
            L = curve_stats(i)["L"]
            dau = val / 30 * L if kind == "N" else val
            arp = results[(c, "가", s)][0]
            rev = arp * dau * 30
            cost = monthly_cost(c, dau)
            be = results[(c, '가', s)][1]
            rows.append([c, s, f"{kind} {val:,}", f"{dau:,.1f}", f"{be:,}", usd(rev), usd(cost), usd(rev - cost), "사례 규모 이상" if dau >= be else "사례 규모 미만", src])
    table(["컨셉", "시나리오", "도달 참고", "DAU", "(a) 손익분기", "월 수익($)", "월 비용($)", "월 손익($)", "판정", "근거"], rows)
    print("### T10b 레드팀 8.3 손익분기와 교정값 대조")
    rows = []
    for c in CONCEPT:
        rt_arp, rt_be = REDTEAM[c]
        rows.append([c, "레드팀 8.3 (m05)" + (" (구 C1 값)" if c == "B" else ""), f"{rt_arp:.6f}", f"{rt_be:,}", f"{rt_be/350:.1f}"])
        rows.append([c, "교정 기준 (가)(a)", f"{results[(c,'가','기준')][0]:.6f}", f"{results[(c,'가','기준')][1]:,}", f"{results[(c,'가','기준')][1]/350:.1f}"])
        rows.append([c, "교정 비관 (가)(a)", f"{results[(c,'가','비관')][0]:.6f}", f"{results[(c,'가','비관')][1]:,}", f"{results[(c,'가','비관')][1]/350:.1f}"])
    table(["컨셉", "출처", "$/인/일", "손익분기 DAU", "÷ 사례 350"], rows)

    print("## T11 1팀 질문 7: 1순위 세그먼트(웹, 결과 화면 전면 1~2회)만의 수익 범위 (A·B)")
    print("식: $/인/일 = 회수 × s7 × 전면 eCPM ÷ 1,000 × 채움 × 배율 × (1 − 차단) × 웹 수령\n")
    rows = []
    for c in CONCEPT:
        for lab, n_imp, i, f, ab in (("하한(비관, 1회)", 1, 0, None, None), ("기준(기준, 1회)", 1, 1, None, None), (f"상한(기준 + 배율 상단 {F_HI:.4f}, 2회)", 2, 1, F_HI, 0.0),
                                     ("참고: 앱 대용 상단 2회", 2, 1, APP_PROXY_F, APP_PROXY_ADBLOCK)):
            st = curve_stats(i)
            ff = v(COMMON, "web_ecpm_f", i) if f is None else f
            abk = v(COMMON, "adblock", i) if ab is None else ab
            pay = v(CONCEPT[c], "web_payout", i)
            e = app_ecpm(i)["int"]
            x = n_imp * st["s7"] * e / 1000 * v(COMMON, "fill", i) * ff * (1 - abk) * pay
            rows.append([c, lab, f"{n_imp} × {st['s7']:.4f} × {e:.4f} ÷ 1,000 × {v(COMMON,'fill',i)} × {ff:g} × (1 − {abk:g}) × {pay:g}",
                         f"{x:.7f}", usd(x*1000*30), usd(x*10000*30), fmt_be(breakeven(c, x)), fmt_be(breakeven(c, x, fixed=STAGES['웹']))])
    table(["컨셉", "구분", "식", "$/인/일", "DAU1천 월($)", "DAU1만 월($)", "+iOS 손익분기", "웹 단계 손익분기"], rows)

    print("## T12 유료 설치 광고 회수 확인: 앱 설치자 LTV vs CPI (검수 2회차 Q3·Q12)")
    print("식: 앱 LTV = L × 앱 광고 $/인/일 + 광고 제거 순수익($/앱 신규) / 회수 배수 = CPI ÷ 앱 LTV (구판 혼합 LTV = 단위 오류)\n")
    rows = []
    ltvs = {}
    for c in CONCEPT:
        for i, s in enumerate(SCEN):
            ltv, a, p = ltv_app(c, i)
            old = a["L"] * a["mix"] + (1 - a["w"]) * p["per_app_user"]
            ltvs[(c, s)] = ltv
            rows.append([c, s, f"{a['L']:.4f}", f"{a['app']:.6f}", f"{a['L']*a['app']:.6f}", f"{p['per_app_user']:.6f}", f"{ltv:.6f}", f"{old:.6f}"])
    table(["컨셉", "시나리오", "L(일)", "앱 광고 $/인/일", "광고분 LTV($)", "광고 제거분 LTV($)", "앱 LTV($)", "참고: 구판 혼합 LTV($)"], rows)
    print("### T12b CPI ÷ 앱 LTV (배)\n")
    table(["컨셉", "시나리오", "앱 LTV($)"] + [f"{d} {x:g}$" for _, d, x in CPI],
          [[c, s, f"{ltv:.6f}"] + [f"{x/ltv:,.1f}" for _, d, x in CPI] for (c, s), ltv in ltvs.items()])
    allm = [x / ltv for ltv in ltvs.values() for _, _, x in CPI]
    print(f"전 조합 배수 범위: {min(allm):,.1f} ~ {max(allm):,.0f}배\n")
    print("### T12c 지역 일치: 미국 CPI ÷ 미국 대용 앱 LTV (E03 유럽·북미 Android eCPM, Android 비중 1.0, Google 수수료)")
    rows = []
    for i, sname in enumerate(SCEN):
        ltv_us, _, _ = ltv_app("A", i, {"ecpm": ECPM_E03, "and_share": 1.0})
        rows.append(["A·B", sname, f"{ltv_us:.6f}", f"{4.81/ltv_us:,.1f}", f"{1.55/ltv_us:,.1f}", f"{1.71/ltv_us:,.1f}"])
    table(["컨셉", "시나리오", "미국 대용 앱 LTV($)", "퍼즐 미국 Android 4.81$", "하이퍼캐주얼 미국 Android 1.55$", "전 게임 미국 1.71$"], rows)


    print("## T13 민감도 (입력 1개만 바꿈, 나머지 기준) → (가) (a) 손익분기 DAU·N + V1~V5 합 (+iOS 첫해)")
    print("정렬: DAU 폭 내림차순. V 합 = V1~V5 점수 합 (V2 = 비관 고정)\n")
    sens_keys = [("잔존 D1·D7·D30", "curve"), ("Android 비중(eCPM·수수료)", "and_share"), ("eCPM 추세(비관 0.8 / 낙관 1.0)", "ecpm_trend"),
                 ("채움률", "fill"), ("웹 수령 비율", "web_payout"), ("웹 비중", "web_share"), ("전면 노출", "imp_int"),
                 ("보상형 노출", "imp_rew"), ("배너 노출", "imp_ban"), ("웹 eCPM 배율", "web_ecpm_f"), ("광고 차단(비관 0.30)", "adblock")]
    for c in CONCEPT:
        base = scores(c)
        b_be = base["v"][0]; b_n = need_n(b_be, base["L"])
        print(f"### {c} 기준: DAU {b_be:,}, N {b_n:,}, V1~V5 {base['sc']} 합 {base['sum']}\n")
        rows = []
        for lab, key in sens_keys:
            out = []
            for i in (0, 2):
                if key == "curve":
                    ov = {"curve": curve_stats(i)}
                else:
                    src = CONCEPT[c] if key in CONCEPT[c] else COMMON
                    ov = {key: v(src, key, i)}
                sc = scores(c, ov)
                out.append((sc["v"][0], need_n(sc["v"][0], sc["L"]), sc["sum"]))
            lvl = (CONCEPT[c][key][3] if key in CONCEPT[c] else COMMON[key][3]) if key != "curve" else COMMON["D1"][3]
            rows.append([lab, f"{out[0][0]:,}", f"{out[1][0]:,}", f"{abs(out[0][0]-out[1][0]):,}", f"{out[0][1]:,}", f"{out[1][1]:,}",
                         f"{out[0][2]} / {out[1][2]} ({out[0][2]-base['sum']:+d} / {out[1][2]-base['sum']:+d})", lvl])
        rows.sort(key=lambda r: -int(r[3].replace(",", "")))
        table(["입력", "비관 값 DAU", "낙관 값 DAU", "DAU 폭", "비관 값 N", "낙관 값 N", "V 합 비관/낙관 (Δ)", "확인 수준"], rows)
        lo_all = results[(c, "가", "비관")][1]; hi_all = results[(c, "가", "낙관")][1]
        print(f"{c} 전 입력 동시: 비관 DAU {lo_all:,} ~ 낙관 DAU {hi_all:,}\n")

        print(f"### T13b-{c} 추가 점·분기\n")
        rows = []
        def add(lab, ov, br="가", note="[추정]"):
            sc = scores(c, ov, br)
            be = sc["v"][0]
            ref = scores(c, None, br)["v"][0]
            rows.append([lab, br, f"{sc['arp']:.6f}", fmt_be(be), f"{need_n(be, sc['L']):,}" if be else "-", f"{be/ref:.2f}" if be else "-",
                         f"{sc['sum']} ({sc['sum']-base['sum']:+d})", note])
        for pv in (0.50, 0.68, 0.80):
            add(f"웹 수령 {pv:g}", {"web_payout": pv}, note="[미확인: H5 배분]")
        for ab in (0.1, 0.25, 0.3, 0.4):
            add(f"광고 차단 {ab:g}", {"adblock": ab}, note="[확인·2차] GWI 29.5%")
        add(f"웹 배율 {OLD_LOW_F:g} (구판 보수 하한)", {"web_ecpm_f": OLD_LOW_F}, note="[추정: 보수 하한]")
        add("웹 배율 1.0 (앱 대용 상단, 차단 0.2)", {"web_ecpm_f": APP_PROXY_F, "adblock": APP_PROXY_ADBLOCK}, note="참고 열")
        for f in (F_LO, F_GEO, F_HI):
            add(f"H5 승인 실패 × 배율 {f:.4f}", {"h5_fail": True, "web_ecpm_f": f})
        for a_ in (0.5, 0.9):
            add(f"Android 비중 {a_:g}", {"and_share": a_}, note="[확인] StatCounter 범위 밖 포함")
        add("eCPM 지역 E01 (한·일 Android)", {"ecpm": ECPM_E01}, note="구판 기준 = 낙관 쪽")
        add("eCPM 지역 E07 Android 만", {"ecpm": ECPM_AND}, note="[확인] 해외 전체")
        for yrs, sc_ in ((1, 0.9), (2, 0.81)):
            add(f"eCPM 연 −10% × {yrs}년 (× {sc_:g})", {"ecpm_scale": sc_}, note="[추정] 01 3.1 추세")
        add("정책: 첫 7일 전면 허용", {"no_m2": True})
        add("원천징수 30% (전 광고 수익 × 0.7)", {"rev_mult": 1 - WITHHOLD}, note="[추정] 최악, 3팀")
        renew_fixed = (DOMAIN_RENEW_UPPER + GPLAY_ONCE + APPLE_YEAR) / 12
        add("도메인 갱신 상한 20 $/년", {"fixed": renew_fixed}, note="[추정 상한]")
        add("복합 하방: 원천징수 + 갱신 20 $ + eCPM 2년", {"rev_mult": 1 - WITHHOLD, "fixed": renew_fixed, "ecpm_scale": 0.81}, note="[추정] 동시 발생")
        st0 = curve_stats(1)
        add("잔존 생존 편향 할인 × 0.8 (D1·D7·D30)", {"curve": curve_from(*(x * 0.8 for x in st0["d"]))}, note="[추정] 01 2.1 MAU ≥ 1,000 표본")
        add(f"Mac 구매 하한 {MAC_LOWER:g} $ ÷ 24개월 (+iOS)", {"fixed": FIXED_MONTH_Y1 + MAC_LOWER / 24}, note="[추정: 가격 미열람] / 보유 시 0 $ = 기준")
        add(f"종합소득세 {INCOME_TAX_LOW:.0%} (전 수익 × 0.94)", {"rev_mult": 1 - INCOME_TAX_LOW}, note="[추정] 최저 구간, 3팀")
        add("복합 하방 + 원천징수 30% + 종합소득세 6% + Mac", {"rev_mult": (1 - WITHHOLD) * (1 - INCOME_TAX_LOW), "fixed": renew_fixed + MAC_LOWER / 24, "ecpm_scale": 0.81}, note="[추정] 최악 동시")
        for w_ in (10000, 15000):
            sc = scores(c, {"wage": w_})
            rows.append([f"시급 {w_:,} 원 → (b) DAU", "가", "-", fmt_be(sc["v"][3]), "-", f"{sc['v'][3]/base['v'][3]:.2f}", f"{sc['sum']} ({sc['sum']-base['sum']:+d})", "(b) 기준 " + f"{base['v'][3]:,}"])
        for lab, ov in (("광고 제거율 0.000224", {"conv_na": 0.000224}), ("광고 제거율 0.001004 (기준, 기하 중앙)", {}),
                        ("광고 제거율 0.002362 (구 기준, 산술 중앙)", {"conv_na": 0.002362}), ("광고 제거율 0.0045 (낙관)", {"conv_na": 0.0045}),
                        ("부가세 10% (가격 ÷ 1.1)", {"vat": True}),
                        ("광고 제거 가격 1.99", {"price_na": 1.99}), ("광고 제거 가격 4.99", {"price_na": 4.99}),
                        ("Google 수수료 0.10", {"gp_fee": 0.10}), ("Google 수수료 0.25", {"gp_fee": 0.25})):
            add(lab, ov, br="나", note="(나) 갈래, V 합은 (가) V1 기준")
        table(["분기·점", "갈래", "$/인/일", "(a) DAU", "N", "÷ 같은 갈래 기준", "V1~V5 합 (Δ)", "확인·비고"], rows)

    print("## T14 외부 대조: 웹 배율 산출 (B3 ÷ 자체 웹 1인 수명 수익)")
    print(f"식: 함의 배율 = B3 1인 웹 수입 {B3_PER_USER[0]:.6f}~{B3_PER_USER[1]:.6f} $ ÷ (L × 웹 $/인/일 @배율 1.0·차단 0) → 비관 = 최소, 기준 = 기하 중앙, 낙관 = 최대\n")
    rows = []
    for c, (lw1, lo, hi) in CALIB.items():
        rows.append([c, f"{lw1:.6f}", f"{lw1/B3_PER_USER[1]:.2f}~{lw1/B3_PER_USER[0]:.2f}", f"{lo:.4f}~{hi:.4f}"])
    table(["컨셉", "웹 1인 수명 수익 @1.0($)", "÷ B3 (배)", "함의 배율"], rows)
    print(f"채택: 비관 {F_LO:.4f} / 기준 {F_GEO:.4f} (기하 중앙 ≤ 산술 중앙 {(F_LO+F_HI)/2:.4f}) / 낙관 {F_HI:.4f}. 구판 0.066 / 0.10 / 0.145 (구 모수 T14 비 6.9~15.2 유래)\n")
    rows = []
    for c in CONCEPT:
        a = ad_rev(c, 1)
        for lab, x in (("교정 기준 혼합", a["mix"]), ("앱 전용", a["app"])):
            rows.append([c, lab, f"{x:.6f}", f"{0.035/x:.1f}~{0.088/x:.1f}", f"{0.01/x:.1f}~{0.05/x:.1f}"])
    table(["컨셉", "자체 값", "$/인/일", "A04 0.035~0.088 ÷ 자체", "A01 0.01~0.05 [미확인] ÷ 자체"], rows)

    print("## T15 InkGrid 10배 모순 재현 (DAU 10,000, 30일)")
    old_lo = (2 * 3 + 1 * 10) / 1000
    old_hi = (2 * 5 + 1 * 15) / 1000
    new_old = (2 * 3.90 + 1 * 6.87) / 1000
    aA, aB = ad_rev("A", 1)["mix"], ad_rev("B", 1)["mix"]
    table(["행", "식($/인/일)", "$/인/일", "월($)"], [
        ["옛 가정 하단", "(2 × 3 + 1 × 10) ÷ 1,000", f"{old_lo:.4f}", usd(old_lo * 300000)],
        ["옛 가정 상단", "(2 × 5 + 1 × 15) ÷ 1,000", f"{old_hi:.4f}", usd(old_hi * 300000)],
        ["옛 수익표", "450~750 ÷ (10,000 × 30)", "0.0015~0.0025", "450~750"],
        ["옛 식 + 실측 eCPM(E01)", "(2 × 3.90 + 1 × 6.87) ÷ 1,000", f"{new_old:.5f}", usd(new_old * 300000)],
        ["새 모델 A 기준", "T3", f"{aA:.6f}", usd(aA * 300000)],
        ["새 모델 B 기준", "T3", f"{aB:.6f}", usd(aB * 300000)],
    ])
    print(f"옛 가정 ÷ 옛 표: 하단 {old_lo*300000/450:.2f}배, 상단 {old_hi*300000/750:.2f}배")
    print(f"옛 식 + 실측 eCPM ÷ 새 모델: A {new_old/aA:.1f}배, B {new_old/aB:.1f}배\n")

    print("## T16 분기: H5 Games Ads 승인 실패 (웹 전면·보상형 = 0)")
    rows = []
    for c in CONCEPT:
        for i in (0, 1):
            s = SCEN[i]
            a = ad_rev(c, i, {"h5_fail": True})
            for br in ("가", "나"):
                arp = a["mix"] + (iap(c, i, ad=a)["per_dau_day"] if br == "나" else 0.0)
                bea = breakeven(c, arp); beb = breakeven(c, arp, opp=True)
                rows.append([c, s, br, f"{a['web']:.7f}", f"{a['app']:.6f}", f"{arp:.6f}", f"{bea:,}", f"{need_n(bea, a['L']):,}", f"{beb:,}",
                             f"{bea/results[(c, br, s)][1]:.2f}"])
    table(["컨셉", "시나리오", "갈래", "웹 배너($/인/일)", "앱 합계", "$/인/일", "(a) DAU", "(a) N", "(b) DAU", "승인 대비 배수"], rows)

    print("## T17 AdSense 100 USD 첫 지급을 12개월 안에 받는 DAU")
    need_m = ADSENSE_MIN / PAYOUT_MONTHS
    print(f"식: 필요 웹 DAU = ⌈{need_m:.4f} ÷ (웹 $/인/일 × 30)⌉ → 필요 전체 DAU = ⌈웹 DAU ÷ 웹 비중⌉\n")
    rows = []
    for c in CONCEPT:
        for lab, ov in (("H5 승인", None), ("H5 승인 실패", {"h5_fail": True})):
            for i, s in enumerate(SCEN):
                a = ad_rev(c, i, ov)
                wd = math.ceil(need_m / (a["web"] * 30))
                rows.append([c, lab, s, f"{a['web']:.7f}", f"{wd:,}", f"{a['w']:g}", f"{math.ceil(wd / a['w']):,}"])
    table(["컨셉", "분기", "시나리오", "웹 $/인/일", "필요 웹 DAU", "웹 비중", "필요 전체 DAU"], rows)

    print("## T18 판정 V1~V5 점수의 배율 의존")
    print("V1 = 기준 (가)(a) / V2 = 비관 (가)(a) / V3 = H5 실패 기준 (가)(a) / V4 = 기준 (가)(b) / V5 = 최저 CPI(0.22) ÷ 앱 LTV. 전부 +iOS 첫해\n")
    rows = []
    for c in CONCEPT:
        for f in (OLD_LOW_F, F_LO, F_GEO, F_HI, 1.0):
            ab = APP_PROXY_ADBLOCK if f == 1.0 else 0.0
            sc = scores(c, {"web_ecpm_f": f, "adblock": ab})
            v1, v2, v3, v4, v5 = sc["v"]
            s_ = sc["sc"]
            rows.append([c, f"{f:.4f}", f"{fmt_be(v1)}({s_[0]})", f"{fmt_be(v2)}({s_[1]})", f"{fmt_be(v3)}({s_[2]})", f"{fmt_be(v4)}({s_[3]})", f"{v5:,.1f}배({s_[4]})", sc["sum"]])
    table(["컨셉", "배율", "V1", "V2", "V3", "V4", "V5", "V1~V5 합"], rows)

    print("## T19 웹 단계 민감도: 웹 단계 손익분기 DAU (도메인만, 웹 단가) = 배율 × H5 승인·실패")
    rows = []
    for c in CONCEPT:
        for lab, ov in ((f"비관 배율 {F_LO:.4f}", {"web_ecpm_f": F_LO}), (f"기준 배율 {F_GEO:.4f}", {}), (f"낙관 배율 {F_HI:.4f}", {"web_ecpm_f": F_HI}),
                        (f"구판 하한 {OLD_LOW_F:g}", {"web_ecpm_f": OLD_LOW_F}), ("앱 대용 1.0 (차단 0.2)", {"web_ecpm_f": 1.0, "adblock": 0.2}),
                        ("기준 + 차단 0.30", {"adblock": 0.30}), ("기준 + 웹 수령 0.50", {"web_payout": 0.50})):
            r = [c, lab]
            for h5 in (False, True):
                a = ad_rev(c, 1, {**ov, "h5_fail": h5})
                r += [f"{a['web']:.7f}", fmt_be(breakeven(c, a["web"], fixed=STAGES["웹"]))]
            rows.append(r)
    table(["컨셉", "입력", "웹 $/인/일 (H5 승인)", "웹 단계 DAU (승인)", "웹 $/인/일 (H5 실패)", "웹 단계 DAU (실패)"], rows)

    print("## T20 경계 근접: 기준 V1~V5 값과 가까운 구간 경계")
    rows = []
    for c in CONCEPT:
        sc = scores(c)
        for n, (val, s_) in enumerate(zip(sc["v"], sc["sc"]), start=1):
            if n == 5:
                lims = [lim for lim, _ in CPI_BANDS]
                up = max([l for l in lims if l <= val], default=None)   # 이 값 미만이면 +1점
                dn = min([l for l in lims if l > val], default=None)    # 이 값 이상이면 −1점
                rows.append([c, "V5", f"{val:,.2f}배", s_, f"< {up}배 ({(val-up)/val*100:.1f}% ↓ 필요)" if up else "-", f"≥ {dn}배 ({(dn-val)/val*100:.1f}% ↑)" if dn else "-"])
            else:
                lims = [lim for lim, _ in BANDS]
                up = max([l for l in lims if l < val], default=None)
                dn = min([l for l in lims if l >= val], default=None)
                rows.append([c, f"V{n}", fmt_be(val), s_, f"≤ {up:,} ({(val-up)/val*100:.1f}% ↓ 필요)" if up else "-", f"> {dn:,} ({(dn-val)/val*100:.1f}% ↑)" if dn else "-"])
    table(["컨셉", "항목", "기준 값", "점수", "+1점 경계 (필요 변화)", "−1점 경계 (여유)"], rows)

    print("## T21 K3 임계값 재산출 (수령 후 단위, 검수 2회차 Q9)")
    print("식: 수령 후 웹 eCPM ÷ 앱 eCPM = 배율 × 웹 수령. K3 = 비관 배율 (채택), 구 K3a = (비관 + 기준) ÷ 2 배율 (판별 불가 과다 → 삭제, 참고)\n")
    rows = []
    ec = app_ecpm(1)
    k3a_f = (F_LO + F_GEO) / 2
    for c in CONCEPT:
        pay = v(CONCEPT[c], "web_payout", 1)
        for lab, f in (("K3 (채택)", F_LO), ("구 K3a (삭제)", k3a_f), ("기준 기대", F_GEO), ("낙관", F_HI)):
            rows.append([c, lab, f"{f:.4f}", f"{pay:g}", f"{f*pay:.4f}", f"{ec['int']*f*pay:.4f}", f"{ec['ban']*f*pay:.5f}"])
    table(["컨셉", "구분", "배율", "웹 수령", "수령 후 비", "전면 수령 eCPM($)", "배너 수령 eCPM($)"], rows)
    n_k3 = math.ceil((1.96 / 0.2) ** 2) / CTR_ASSUMED   # 96.04 → 올림 97건 (검수 3회차 Q3: 9,604 → 9,700)
    print(f"K3 표본: 광고 반응(클릭) 97건 (식 4, r 0.2) ÷ 반응률 {CTR_ASSUMED:g} [추정] = {n_k3:,.0f} → 노출 10,000회\n")

    print("## T22 판별 불가 확률 (모의 10,000회, 시드 20261205)")
    rnd = random.Random(20261205)
    # K3: 참값 = 기준 배율, 주별 n값, CV 0.30, t(n−1) 95% 임계 → 임계값 thr 대비 발동·판별 불가 비율
    T95 = {4: 3.182, 12: 2.201}
    def k3_sim(thr, n):
        fire = ind = 0
        for _ in range(10000):
            xs = [F_GEO * (1 + WEEKLY_CV * rnd.gauss(0, 1)) for _ in range(n)]
            m = sum(xs) / n
            sd = math.sqrt(sum((x - m) ** 2 for x in xs) / (n - 1))
            lo_ci, hi_ci = m - T95[n] * sd / math.sqrt(n), m + T95[n] * sd / math.sqrt(n)
            if hi_ci < thr:
                fire += 1
            elif lo_ci < thr:
                ind += 1
        return fire / 100, ind / 100
    k3 = {(lab, n): k3_sim(thr, n) for lab, thr in (("K3a(구)", k3a_f), ("K3", F_LO)) for n in (4, 12)}
    # K2: 참 D1 = 0.22, n 250, 임계 0.11 (정규 근사)
    k2_ind = 0
    for _ in range(10000):
        x = sum(1 for _ in range(250) if rnd.random() < 0.22) / 250
        se = math.sqrt(x * (1 - x) / 250)
        if x - 1.96 * se < 0.11 <= x + 1.96 * se:
            k2_ind += 1
    rows = [[f"{lab} (X7) 임계 {thr:.4f}", f"참 배율 {F_GEO:.4f}, 주별 CV {WEEKLY_CV:g}, {n}주", f"{k3[(lab, n)][0]:.1f}%", f"{k3[(lab, n)][1]:.1f}%"]
            for lab, thr in (("K3a(구)", k3a_f), ("K3", F_LO)) for n in (4, 12)]
    rows.append(["K2 (X4)", "참 D1 0.22, n 250, 임계 0.11", "-", f"{k2_ind/100:.1f}%"])
    table(["판정", "가정", "발동 확률", "판별 불가 확률"], rows)
    print("표본 미달(K9) 확률은 유입 실측 전 [미확인] → 위 값에 미포함\n")

    print("## T23 K6 재정의 점검: 웹 단계 고정비 대비 웹 수익 (기준)")
    rows = []
    for c in CONCEPT:
        a = ad_rev(c, 1)
        for d in (100, 350, 1000):
            rev = a["web"] * d * 30
            rows.append([c, f"{d:,}", f"{a['web']:.7f}", usd(rev, 4), usd(STAGES['웹'], 4), "발동" if rev < STAGES['웹'] else "미발동"])
    table(["컨셉", "웹 DAU", "웹 $/인/일", "웹 월 수익($)", "웹 단계 월 고정비($)", "K6"], rows)


if __name__ == "__main__":
    main()
