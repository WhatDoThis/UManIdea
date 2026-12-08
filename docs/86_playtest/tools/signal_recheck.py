# -*- coding: utf-8 -*-
"""10팀 신호표 기계 재검산 (검수 2회차 Q9 반영, 검수 3회차 Q3·Q1·Q6 반영: 라벨 V→SV, SV14~SV21 추가, 2026-12-07)

- 입력 = 페르소나 원문 값 (AI 대리 관찰 가정 점수). 출처 주석 = members/ 파일 절
- 규칙 = 05_verdict.md 5장 신호표 (위쪽 우선)
- 비교 = fractions.Fraction 원값 (반올림 전). 출력 표시만 소수 2자리
- 출력 = ASCII 전용 (cp949 콘솔에서 UnicodeEncodeError 0). 목적 ga = 가(추론) / na = 나(손맛)
- 실행 (docs/86_playtest 에서): python -I tools/signal_recheck.py
- 실행 (프로젝트 루트에서): python -I docs/86_playtest/tools/signal_recheck.py
- 표준 라이브러리만 사용
"""
from collections import Counter
from fractions import Fraction as Fr
import copy

GA, NA = "ga", "na"

# 출처: P1 01 5장·6장 / P2 02 5장·6장 / P3 03 5.1·5.3·6장 / P4 04 5장·5.2·6장
BASE = {
    "P1": dict(q="S2", p=NA, F2=(2, 3, 4), J1B=4, J1C=4, a2=2, J2b=4, J2f=4, J3b=3, J3f=3, D1b=2, D1f=2),
    "P2": dict(q="S1", p=GA, F2=(4, 3, 3), J1B=4, J1C=4, a2=3, J2b=5, J2f=4, J3b=5, J3f=3, D1b=2, D1f=3),
    "P3": dict(q="S1", p=GA, F2=(3, 3, 3), J1B=4, J1C=4, a2=2, J2b=4, J2f=4, J3b=4, J3f=3, D1b=2, D1f=2),
    "P4": dict(q="S2", p=NA, F2=(2, 3, 4), J1B=4, J1C=4, a2=2, J2b=4, J2f=3, J3b=4, J3f=3, D1b=2, D1f=2),
}


def sig(q, p, f2, j1b, j1c, a2, j2, d1, j3, tie_p=None):
    """신호 판정 공통 (개인·평균). None = 결측 → 그 값이 필요한 조건 불충족"""
    if q == "none" and all(x < 3 for x in f2):
        return 1
    diff = (f2[2] + j1c) - (f2[1] + j1b)
    if diff >= 1 and (q == "S2" or p == NA):
        return 2
    j2v = [x for x in j2 if x is not None]
    if any(x < 3 for x in j2v) or (None not in d1 and all(x >= 4 for x in d1)):
        return 3
    j3v = [x for x in j3 if x is not None]
    if any(x >= 4 for x in j3v) and a2 is not None and j1b - a2 >= 1 and p == GA:
        return 4
    return 5


def individual(d):
    return sig(d["q"], d["p"], d["F2"], d["J1B"], d["J1C"], d["a2"],
               (d["J2b"], d["J2f"]), (d["D1b"], d["D1f"]), (d["J3b"], d["J3f"]))


def vote(vals):
    c = Counter(vals).most_common()
    if len(c) > 1 and c[0][1] == c[1][1]:
        return "tie"
    return c[0][0]


def mean_or_none(vals):
    v = [Fr(x) for x in vals if x is not None]
    return sum(v) / len(v) if v else None


def average(data, names, tie=None):
    m = {k: mean_or_none([data[n][k] for n in names]) for k in
         ("J1B", "J1C", "a2", "J2b", "J2f", "J3b", "J3f", "D1b", "D1f")}
    f2 = tuple(mean_or_none([data[n]["F2"][i] for n in names]) for i in range(3))
    q, p = vote([data[n]["q"] for n in names]), vote([data[n]["p"] for n in names])
    if p == "tie" and tie:
        p = tie
    s = sig(q, p, f2, m["J1B"], m["J1C"], m["a2"], (m["J2b"], m["J2f"]), (m["D1b"], m["D1f"]), (m["J3b"], m["J3f"]))
    diff = (f2[2] + m["J1C"]) - (f2[1] + m["J1B"])
    j1d = None if m["a2"] is None else m["J1B"] - m["a2"]
    n_j3b = sum(1 for n in names if data[n]["J3b"] is not None)
    return s, dict(diff=diff, p=p, J3b=m["J3b"], J1d=j1d, n_j3b=n_j3b)


def fmt(x):
    if x is None:
        return "-"
    return f"{float(x):.2f}" + ("" if x.denominator == 1 or (x * 100).denominator == 1 else "*")


def run(data, names, label):
    ind = {n: individual(data[n]) for n in names}
    c = Counter(ind.values())
    need = len(names) // 2 + 1
    winners = [s for s in sorted(c) if c[s] >= need]
    maj = winners[0] if winners else 5
    worst = min(ind.values())
    avg, info = average(data, names)
    print(f"| {label} | {' '.join(f'{k}#{v}' for k, v in ind.items())} | #{avg} | #{maj} | #{worst} | "
          f"{fmt(info['diff'])} | {info['p']} | {fmt(info['J3b'])} (n={info['n_j3b']}) | {fmt(info['J1d'])} |")
    return ind, avg, maj, worst


def contaminated(base):
    """오염값 제외 (01_protocol 4.2 1~3, 6 = P1 덧칠 재노출, P4 b2 목표판 노출 포함)"""
    c = copy.deepcopy(base)
    for k in ("a2", "J2b", "J2f", "J3b", "J3f", "D1b", "D1f"):  # 6 P1 덧칠 3판 = 2회차 노출
        c["P1"][k] = None
    for k in ("J2b", "J3b", "D1b"):  # 1 P2 b2
        c["P2"][k] = None
    c["P3"]["a2"] = None  # 2 P3 a2
    for k in ("a2", "J2b", "J3b", "D1b", "J2f", "J3f", "D1f"):  # 3 P4 a2·b2·f1
        c["P4"][k] = None
    return c


VARIANTS = [
    # (표 4.3 라벨, 변경)
    ("SV1 P4 f1 raw J2f,J3f=4,4 [unconfirmed: back-calc]", {"P4": dict(J2f=4, J3f=4)}),
    ("SV2 P2 J3b 5->4", {"P2": dict(J3b=4)}),
    ("SV3 P4 F2C 4->3 (script-free)", {"P4": dict(F2=(2, 3, 3))}),
    ("SV4 P2 a2 J1 3->4 (tool error free)", {"P2": dict(a2=4)}),
    ("SV5 P3 purpose ga->na (demand char.)", {"P3": dict(p=NA)}),
    ("SV6 aware: P1,P4 F2C -1", {"P1": dict(F2=(2, 3, 3)), "P4": dict(F2=(2, 3, 3))}),
    ("SV7 aware: P2 J1 diff -1 (a2 3->4) = same input as SV4", {"P2": dict(a2=4)}),
    ("SV8 aware: P3,P4 J3b 4->3", {"P3": dict(J3b=3), "P4": dict(J3b=3)}),
    ("SV9 aware: SV6+SV7+SV8 all", {"P1": dict(F2=(2, 3, 3)), "P4": dict(F2=(2, 3, 3), J3b=3),
                                "P2": dict(a2=4), "P3": dict(J3b=3)}),
    ("SV10 P1 B F2 3->2", {"P1": dict(F2=(2, 2, 4))}),
    ("SV11 P1 B F2 3->4", {"P1": dict(F2=(2, 4, 4))}),
    ("SV12 P1 B J1 4->3", {"P1": dict(J1B=3)}),
    ("SV13 P1 B J1 4->5", {"P1": dict(J1B=5)}),
    # 검수 3회차 Q3 2): P1 샘플 C열 F2·J1 +-1 / Q1 4): P2 샘플 1 1판 (고유 캡처 없음) B열 F2·J1 +-1
    ("SV14 P1 C F2 4->3", {"P1": dict(F2=(2, 3, 3))}),
    ("SV15 P1 C F2 4->5", {"P1": dict(F2=(2, 3, 5))}),
    ("SV16 P1 C J1 4->3", {"P1": dict(J1C=3)}),
    ("SV17 P1 C J1 4->5", {"P1": dict(J1C=5)}),
    ("SV18 P2 B F2 3->2", {"P2": dict(F2=(4, 2, 3))}),
    ("SV19 P2 B F2 3->4", {"P2": dict(F2=(4, 4, 3))}),
    ("SV20 P2 B J1 4->3", {"P2": dict(J1B=3)}),
    ("SV21 P2 B J1 4->5", {"P2": dict(J1B=5)}),
]

if __name__ == "__main__":
    head = "| case | individual | avg | majority | worst | S2-S1 | purpose | J3b | J1 diff |"
    print("## A. base / leave-one-out / contaminated")
    print(head)
    print("|---|---|:---:|:---:|:---:|---:|:---:|---:|---:|")
    allp = list(BASE)
    run(BASE, allp, "base")
    for x in allp:
        run(BASE, [n for n in allp if n != x], f"drop {x}")
    run(contaminated(BASE), allp, "contaminated-excluded (1,2,3,6)")
    print()
    print("## B. single-value variants SV1~SV21 (03 4.3 / 4.4)")
    print(head)
    print("|---|---|:---:|:---:|:---:|---:|:---:|---:|---:|")
    for label, mod in VARIANTS:
        d = copy.deepcopy(BASE)
        for n, kv in mod.items():
            d[n].update(kv)
        run(d, allp, label)
    print()
    print("## C. tie-break (average method)")
    for t in (GA, NA):
        print(f"purpose tie -> {t}: avg #{average(BASE, allp, t)[0]}")
    cc = contaminated(BASE)
    for t in (GA, NA):
        print(f"contaminated-excluded, purpose tie -> {t}: avg #{average(cc, allp, t)[0]}")
    print()
    print("note: '*' = value not exact at 2 decimals (display rounded, comparison uses exact fraction)")
