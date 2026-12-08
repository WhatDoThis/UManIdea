# -*- coding: utf-8 -*-
"""구성적 생성법 2종 vs 무작위 걸러내기: 수율·시간·편향 비교 (항목 4).
실행: python docs/80_gameplay/tools/gen_construct.py > docs/80_gameplay/tools/output/gen_construct.txt
모든 방법의 판은 같은 판별(전 색 노출 + 위치 유일 + 무추측 통과 + 사양 조건)을 거침 -> 정답성은 방법과 무관
방법
- 무작위: 칸 K개를 고르게 뽑고 순서를 섞음 (1팀 survey 와 같음)
- 군집: 첫 방울은 아무 칸, 다음 방울은 이미 놓인 방울에서 맨해튼 거리 2 이하인 빈 칸 중에서 고름 (겹침 유도)
- 심기: 색 X 를 칸 p 에 먼저 떨어뜨리고, 거리 2 이하 칸에 나중 방울 2~3개를 심어 X 의 보이는 칸을 1~2칸으로 줄임
        (순서 추론이 필요해지는 '가려진 먼저 색' 구조를 먼저 만듦). 나머지 방울은 무작위 칸, 순서 무작위
편향 지표: 통과 판 200개 중 서로 다른 겹침 구조(순서 그래프 동형류) 수, 덮인 비율·층·귀류 평균, 칸 사용 집중도
"""
import random
import statistics as st
import sys
import time

sys.dont_write_bytecode = True
from gen_core import check_board, crosses, metrics, paint, random_seq

SEED = 20261601
TARGET = 200


def near(n, p, dist=2):
    r, c = divmod(p, n)
    return [q for q in range(n * n) if q != p and abs(q // n - r) + abs(q % n - c) <= dist]


def cluster_seq(n, k, rng):
    cells = [rng.randrange(n * n)]
    while len(cells) < k:
        pool = sorted({q for p in cells for q in near(n, p)} - set(cells))
        cells.append(rng.choice(pool))
    cols = list(range(k))
    rng.shuffle(cols)
    seq = list(zip(cols, cells))
    rng.shuffle(seq)
    return seq


def planted_seq(n, k, rng):
    CR = crosses(n)[0]
    for _ in range(20):
        p = rng.randrange(n * n)
        helpers = rng.sample(near(n, p), rng.choice((2, 3)))
        covered = set()
        for h in helpers:
            covered |= set(CR[h])
        vis = [q for q in CR[p] if q not in covered]
        if 1 <= len(vis) <= 2:
            break
    rest = rng.sample([q for q in range(n * n) if q != p and q not in helpers], k - 1 - len(helpers))
    cols = list(range(k))
    rng.shuffle(cols)
    x, hc, rc = cols[0], cols[1:1 + len(helpers)], cols[1 + len(helpers):]
    # 순서: X 를 먼저, 심은 방울은 X 뒤 아무 자리, 나머지는 아무 자리
    order = [(x, p)]
    for c, h in zip(hc, helpers):
        order.insert(rng.randint(1, len(order)), (c, h))
    for c, q in zip(rc, rest):
        order.insert(rng.randint(0, len(order)), (c, q))
    # X 가 심은 방울보다 먼저인지 확인 (나머지 삽입이 앞에 와도 상대 순서는 유지됨)
    return order


METHODS = [("무작위", random_seq), ("군집", cluster_seq), ("심기", planted_seq)]
SPECS = [
    ("금 5x5·6 필요 1 이상", 5, 6, lambda m: m["need"] >= 1),
    ("토 5x5·6 필요 1 이상 + 층 4 이상", 5, 6, lambda m: m["need"] >= 1 and m["depth"] >= 4),
    ("일 5x5·6 필요 2 이상", 5, 6, lambda m: m["need"] >= 2),
    ("6x6·6 필요 1 이상", 6, 6, lambda m: m["need"] >= 1),
]

if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    print("사양 | 방법 | 시도 | 통과 | 시도 대비 % | 1판당 초 | 겹침 구조 수/통과 | 덮인 비율 평균 | 층 평균 | 귀류 평균 | 필요 2 이상 비율 | 칸 사용 상위 3칸 점유율")
    for si, (name, n, k, cond) in enumerate(SPECS):
        for mi, (mname, fn) in enumerate(METHODS):
            rng = random.Random(SEED + si * 10 + mi)
            t0 = time.perf_counter()
            tries = 0
            ms = []
            use = [0] * (n * n)
            while len(ms) < TARGET and tries < 2000000:
                tries += 1
                seq = fn(n, k, rng)
                b = check_board(n, k, seq)
                if not b or not b["unique"] or not b["solved"]:
                    continue
                m = metrics(n, b["g"], k, seq, res=b["res"])
                if cond(m):
                    ms.append(m)
                    for _, p in seq:
                        use[p] += 1
            el = time.perf_counter() - t0
            sig = len(set(m["sig"] for m in ms))
            top3 = sum(sorted(use, reverse=True)[:3]) / max(1, sum(use))
            print(f"{name} | {mname} | {tries} | {len(ms)} | {len(ms) / tries:.3%} | {el / max(1, len(ms)):.4f}"
                  f" | {sig}/{len(ms)} | {st.mean(m['cover_ratio'] for m in ms):.1%} | {st.mean(m['depth'] for m in ms):.2f}"
                  f" | {st.mean(m['contra'] for m in ms):.2f} | {sum(m['need'] >= 2 for m in ms) / len(ms):.1%} | {top3:.1%}",
                  flush=True)
