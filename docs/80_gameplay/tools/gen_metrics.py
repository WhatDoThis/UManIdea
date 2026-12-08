# -*- coding: utf-8 -*-
"""난이도 지표 분포 (질문 4·8·14). 사양별 통과 판 표본(무작위 걸러내기, 시드 고정)에서 지표 후보 전부를 실측.
실행: python docs/80_gameplay/tools/gen_metrics.py > docs/80_gameplay/tools/output/gen_metrics.txt
지표 정의는 gen_core.metrics 와 04 문서 6장. 사람 풀이 시간과의 상관은 미검증(E1·E12 뒤 대조).
"""
import random
import statistics as st
import sys
import time

sys.dont_write_bytecode = True
from gen_core import check_board, metrics, random_seq, rule_profile

SEED = 20261501
SPECS = [  # (이름, n, k, 조건, 표본 상한)
    ("월·화 5x5·4 필요 0", 5, 4, lambda m: m["need"] == 0, 300),
    ("수·목 6x6·6 필요 0", 6, 6, lambda m: m["need"] == 0, 300),
    ("금 5x5·6 필요 1 이상", 5, 6, lambda m: m["need"] >= 1, 300),
    ("토 5x5·6 필요 1 이상 + 층 4 이상", 5, 6, lambda m: m["need"] >= 1 and m["depth"] >= 4, 300),
    ("일 5x5·6 필요 2 이상", 5, 6, lambda m: m["need"] >= 2, 300),
    ("참고 5x5·5 필요 1 이상", 5, 5, lambda m: m["need"] >= 1, 300),
    ("참고 5x5·5 필요 2 이상", 5, 5, lambda m: m["need"] >= 2, 100),
    ("참고 6x6·6 필요 1 이상", 6, 6, lambda m: m["need"] >= 1, 300),
    ("참고 4x4·5 필요 1 이상(상한 85%)", 4, 5, lambda m: m["need"] >= 1 and m["cover_ratio"] <= 0.85, 300),
]
KEYS = ["need", "depth", "cover_ratio", "steps", "elim", "elim_blank", "elim_occ", "contra", "trans",
        "min_visible", "order_pairs"]


def spearman(a, b):
    def rank(x):
        s = sorted(range(len(x)), key=lambda i: x[i])
        r = [0.0] * len(x)
        i = 0
        while i < len(s):
            j = i
            while j + 1 < len(s) and x[s[j + 1]] == x[s[i]]:
                j += 1
            for t in range(i, j + 1):
                r[s[t]] = (i + j) / 2
            i = j + 1
        return r
    ra, rb = rank(a), rank(b)
    if len(set(ra)) < 2 or len(set(rb)) < 2:
        return float("nan")
    return st.correlation(ra, rb)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    T = time.perf_counter()
    summary = {}
    for si, (name, n, k, cond, cap) in enumerate(SPECS):
        rng = random.Random(SEED + si)
        ms = []
        made = 0
        while len(ms) < cap and made < 3000000:
            made += 1
            seq = random_seq(n, k, rng)
            b = check_board(n, k, seq)
            if not b or not b["unique"] or not b["solved"]:
                continue
            m = metrics(n, b["g"], k, seq, res=b["res"])
            if cond(m):
                ms.append(m)
        print(f"=== {name} | 시드 {SEED + si} | 무작위 {made} | 표본 {len(ms)}")
        print("   지표 | 평균 | 표준편차 | 최소 | 25% | 중앙 | 75% | 최대")
        for key in KEYS:
            xs = [m[key] for m in ms]
            q = st.quantiles(xs, n=4) if len(xs) > 1 else [xs[0]] * 3
            print(f"   {key} | {st.mean(xs):.2f} | {st.pstdev(xs):.2f} | {min(xs)} | {q[0]:.2f} | {q[1]:.2f} | {q[2]:.2f} | {max(xs)}")
        sigs = len(set(m["sig"] for m in ms))
        prof = len(set(rule_profile(m) for m in ms))
        print(f"   서로 다른 겹침 구조(순서 그래프 동형류) {sigs} / {len(ms)} | 서로 다른 풀이 규칙 구성 {prof}")
        hist = {}
        for m in ms:
            hist[m["contra"]] = hist.get(m["contra"], 0) + 1
        print(f"   귀류 횟수 분포 {dict(sorted(hist.items()))}")
        # 사양 안: 덮인 비율·층·단계 사이의 순위 상관
        pairs = [("cover_ratio", "steps"), ("depth", "steps"), ("need", "steps"), ("contra", "steps"),
                 ("cover_ratio", "contra"), ("min_visible", "steps"), ("elim_blank", "steps")]
        print("   스피어만 순위 상관: " + " ; ".join(
            f"{a}~{b} {spearman([m[a] for m in ms], [m[b] for m in ms]):.2f}" for a, b in pairs))
        summary[name] = {key: st.mean(m[key] for m in ms) for key in KEYS}
    print()
    print("=== 요일 사양 평균 비교 (월·화 -> 일)")
    print("   지표 | " + " | ".join(nm.split()[0] for nm, *_ in SPECS[:5]) + " | 월<...<일 단조 증가")
    for key in KEYS:
        vals = [summary[nm][key] for nm, *_ in SPECS[:5]]
        mono = all(vals[i] <= vals[i + 1] for i in range(4))
        print(f"   {key} | " + " | ".join(f"{v:.2f}" for v in vals) + f" | {'예' if mono else '아니오'}")
    print(f"전체 소요 {time.perf_counter() - T:.1f}초")
