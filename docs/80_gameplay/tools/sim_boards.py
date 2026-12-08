# -*- coding: utf-8 -*-
"""모의 플레이용 생성 판 추출 (팀원 5). 표준 라이브러리만, 사양마다 시드 고정.

실행: python docs/80_gameplay/tools/sim_boards.py  → output/sim_boards.txt (판 모양·정답 순서 보존)
추출 절차: docs/10_idea/tools/experiment_boards.py 의 pick 과 같은 절차(무작위 칸 표본 → 순서 섞기 →
           전 색 노출 → solve_all 위치 유일 → 사양 조건)를 board_check.py 함수로 다시 씀(1팀 파일 수정 없음).
사양 조건은 03_recommended-concept.md 8.1·10.2.2 와 같음. 시드는 1팀 시드(20261206~20261214)와 겹치지 않게 20261221~.
"""
import itertools
import os
import random
import sys
import time

sys.dont_write_bytecode = True
import sim_engine as E  # noqa: E402  (board_check 경로 설정 포함)

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "output", "sim_boards.txt")

# (사양 이름, n, K, 시드, 조건(need, depth, solved), 목표 판 수, 시행 상한)
SPECS = (
    ("월화", 5, 4, 20261222, lambda need, d, ok: need == 0, 40, 2000),
    ("수목", 6, 6, 20261223, lambda need, d, ok: need == 0, 40, 2000),
    ("금", 5, 6, 20261221, lambda need, d, ok: need == 1 and ok, 120, 20000),
    ("토", 5, 6, 20261224, lambda need, d, ok: need >= 1 and d >= 4 and ok, 30, 80000),
    ("일", 5, 6, 20261225, lambda need, d, ok: need >= 2 and ok, 30, 80000),
)


def pick(n, k, seed, cond, count, trials):
    rng = random.Random(seed)
    cells = list(itertools.product(range(n), repeat=2))
    cols = E.COLS[:k]
    made = uniq = 0
    out = []
    while made < trials and len(out) < count:
        made += 1
        seq = list(zip(cols, rng.sample(cells, k)))
        rng.shuffle(seq)
        g = E.paint(n, seq)
        if len(set(g.values())) < k or E.solve_all(n, g, limit=2)[0] != 1:
            continue
        uniq += 1
        need = sum(len(v) > 1 for v in E.level_a(n, g).values())
        ok = all(len(v) == 1 for v in E.level_b(n, g).values())
        if cond(need, E.depth(n, seq), ok):
            out.append((made, seq, g, need))
    return made, uniq, out


def load(path=OUT):
    """output/sim_boards.txt → [{spec, id, n, target, ans, need, depth}]"""
    out, spec, n = [], None, 0
    with open(path, encoding="utf-8") as f:
        lines = f.read().splitlines()
    i = 0
    while i < len(lines):
        ln = lines[i]
        if ln.startswith("====== "):
            parts = ln[7:].split(" | ")
            spec, n = parts[0], int(parts[1].split("x")[0])
        elif ln.startswith("  판 #"):
            head = ln.split(" | ")
            no = int(head[0].split("#")[1])
            rows = [x.strip() for x in lines[i + 1:i + 1 + n]]
            ans = [(t[0], (int(t[2]) - 1, int(t[4]) - 1)) for t in lines[i + 1 + n].split(": ")[1].split(" -> ")]
            _, target = E.parse(rows)
            out.append({"spec": spec, "id": f"생성-{spec}#{no}", "n": n, "target": target, "ans": ans,
                        "need": int(head[1].split()[-1]), "depth": int(head[2].split()[-1])})
            i += n + 1
        i += 1
    return out


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    t0 = time.time()
    lines = ["# sim_boards.py 출력 (명령: python docs/80_gameplay/tools/sim_boards.py)"]
    for name, n, k, seed, cond, count, trials in SPECS:
        made, uniq, out = pick(n, k, seed, cond, count, trials)
        lines.append(f"====== {name} | {n}x{n} 방울 {k} | 시드 {seed} | 무작위 {made} | 위치 유일 {uniq}"
                     f" | 추출 {len(out)}/{count} | 수율(유일 대비) {len(out) / uniq:.2%}")
        for no, seq, g, need in out:
            lines.append(f"  판 #{no} | 순서 추론 필요 색 {need} | 최대 층 {E.depth(n, seq)} | 덮인 칸 {len(g)}")
            lines += [E.show(n, g)]
            lines.append("    정답: " + " -> ".join(f"{c}({p[0] + 1},{p[1] + 1})" for c, p in seq))
    lines.append(f"# 실행 시간 {time.time() - t0:.0f}초")
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print("\n".join(x for x in lines if x.startswith(("=", "#"))))
