# -*- coding: utf-8 -*-
"""변형 A 문구 보조 지표: k=K 비율, k-fw 분포 (UI/UX 5부서, 검수 1회차 Q6 반영)

실행: python docs/50_uiux/lead-1/samples/measure/diverge_k_dist.py [판당 표본=200]
입력: docs/80_gameplay/tools/ (sim_engine·sim_bots, 읽기 전용 사용, 수정 0)
표본: sim_diverge.py 와 같은 시드 20261230·같은 첫 시도 생성 방식(나·라) → 같은 불일치 표본 수가 나와야 함
지표:
  k   = 현행 갈린 지점 (sim_engine.diverge), 변형 A 문구의 {k}
  K   = 방울 수 (seq 길이)
  k=K = 문구가 "K번째(마지막) 방울이나 그 앞" = 정보 0 인 경우
  k-fw = 문구가 가리킨 방울과 처음 틀린 방울 사이 거리 (0 = 정확)
"""
import os
import random
import sys
from collections import Counter

sys.dont_write_bytecode = True
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "..", ".."))
TOOLS = os.path.join(ROOT, "docs", "80_gameplay", "tools")
sys.path.insert(0, TOOLS)
import sim_engine as E  # noqa: E402
import sim_bots as B  # noqa: E402

SEED = 20261230
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "diverge_k_dist.txt")


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    trials = int(sys.argv[1]) if len(sys.argv) > 1 else 200
    rng = random.Random(SEED)
    boards = B.boards_all()
    stat = {}
    for b in boards:
        n, t = b["n"], b["target"]
        pos = E.solution_positions(n, t)
        cons = E.order_constraints(n, t, pos)
        for kind in ("나", "라"):
            for _ in range(trials):
                bot = B.CLASSES[kind](n, t, rng)
                bot.start()
                seq = list(bot.plan)
                if E.paint(n, seq) == t:
                    continue
                fw = E.first_wrong(seq, pos, cons)
                d = E.diverge(n, t, seq)[0]
                E.diverge_alt(n, t, seq)  # sim_diverge.py 와 같은 rng 소비 순서 유지 (rng 미사용 함수)
                K = len(seq)
                for key in ((kind, "전체"), (kind, b["spec"])):
                    s = stat.setdefault(key, {"mis": 0, "kK": 0, "gap": Counter(), "fwK": 0})
                    s["mis"] += 1
                    s["kK"] += (d == K)
                    s["fwK"] += (fw == K)
                    s["gap"][d - fw] += 1
    L = [f"# diverge_k_dist.py 출력 (판당 {trials}회, 시드 {SEED}, 판 {len(boards)}개)",
         "| 첫 시도 | 사양 | 불일치 | k=K | k=K 비율 | fw=K 비율 | k-fw=0 | k-fw=1 | k-fw=2 | k-fw≥3 | k-fw<0 |"]
    for kind in ("나", "라"):
        for spec in ("월화", "수목", "금", "토", "일", "전체"):
            s = stat.get((kind, spec))
            if not s:
                continue
            m = s["mis"]
            g = s["gap"]
            p = lambda v: f"{v / m * 100:5.1f}%"
            ge3 = sum(v for k, v in g.items() if k >= 3)
            neg = sum(v for k, v in g.items() if k < 0)
            L.append(f"| {kind} | {spec} | {m} | {s['kK']} | {p(s['kK'])} | {p(s['fwK'])} | {p(g[0])} | {p(g[1])} | {p(g[2])} | {p(ge3)} | {neg} |")
    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
