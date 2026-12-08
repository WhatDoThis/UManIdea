# -*- coding: utf-8 -*-
"""갈린 지점 정의 2종의 구조 비교 (질문 13 기계 쪽). 표준 라이브러리만, 시드 고정.

실행: python docs/80_gameplay/tools/sim_diverge.py [판당 표본=200]  → output/sim_diverge.txt
표본: 판마다 '첫 시도' 낙하 열을 2가지 방식으로 뽑음 (sim_bots 의 봇 나·라 첫 시도와 같은 방식)
  나식 = 위치는 눈 대조 점수 1위(동점 무작위), 순서 무작위 / 라식 = 위치는 level_a 후보 중 무작위, 순서 무작위
불일치 표본마다 계산 (위치 유일 판이므로 정답 위치·순서 조건은 sim_engine.solution_positions·order_constraints)
  fw  = 처음으로 '정답으로 이어질 수 없게 된' 방울 순번 (first_wrong) = 고칠 수 있는 가장 늦은 되감기 지점
  가능 A = 갈린 지점 ≤ fw  → 갈린 지점부터 되감으면(뒤 방울 전부 다시 놓기 허용) 고칠 수 있음
  가능 B = 갈린 지점 방울 '하나만' 칸·순번을 바꾸고 나머지는 같은 칸·같은 상대 순서로 다시 놓아 정답이 됨
  일치 C = 갈린 지점 == fw
"""
import os
import random
import sys

sys.dont_write_bytecode = True
import sim_engine as E  # noqa: E402
import sim_bots as B  # noqa: E402

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "output", "sim_diverge.txt")
SEED = 20261230


def only_one_fix(seq, d, pos, cons):
    """d(1부터)번째 방울만 옮겨 고칠 수 있는가"""
    c = seq[d - 1][0]
    if any(pos[x] != p for x, p in seq if x != c):
        return False
    pre = [x for x, _ in seq[:d - 1]]
    rest = [x for x, _ in seq[d:]]
    for s in range(len(rest) + 1):
        order = pre + rest[:s] + [c] + rest[s:]
        idx = {x: i for i, x in enumerate(order)}
        if all(idx[a] < idx[b] for a, b in cons):
            return True
    return False


def first_attempt(kind, b, rng):
    bot = B.CLASSES[kind](b["n"], b["target"], rng)
    bot.start()
    return list(bot.plan)


def analyse(boards, trials, rng):
    acc = {}
    for b in boards:
        n, t = b["n"], b["target"]
        pos = E.solution_positions(n, t)
        cons = E.order_constraints(n, t, pos)
        for kind in ("나", "라"):
            for _ in range(trials):
                seq = first_attempt(kind, b, rng)
                if E.paint(n, seq) == t:
                    key = (b["spec"], kind)
                    acc.setdefault(key, {"n": 0, "mis": 0})["n"] += 1
                    continue
                fw = E.first_wrong(seq, pos, cons)
                key = (b["spec"], kind)
                a = acc.setdefault(key, {"n": 0, "mis": 0})
                a["n"] += 1
                a["mis"] += 1
                for name, fn in (("기본", E.diverge), ("대안", E.diverge_alt)):
                    d = fn(n, t, seq)[0]
                    a[name + "A"] = a.get(name + "A", 0) + (d <= fw)
                    a[name + "B"] = a.get(name + "B", 0) + only_one_fix(seq, d, pos, cons)
                    a[name + "C"] = a.get(name + "C", 0) + (d == fw)
                    a[name + "늦음"] = a.get(name + "늦음", 0) + (d > fw)
    return acc


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    trials = int(sys.argv[1]) if len(sys.argv) > 1 else 200
    rng = random.Random(SEED)
    boards = B.boards_all()
    acc = analyse(boards, trials, rng)
    L = [f"# sim_diverge.py 출력 (명령: python docs/80_gameplay/tools/sim_diverge.py {trials}), 시드 {SEED}",
         f"# 판 {len(boards)}개 x 첫 시도 방식 2종 x 판당 {trials}회. 비율의 분모 = 불일치 표본 수",
         "| 사양 | 첫 시도 | 표본 | 불일치 | 기본 A(되감아 고침 가능) | 기본 B(그 방울만) | 기본 C(=fw) | 기본 늦음 |"
         " 대안 A | 대안 B | 대안 C | 대안 늦음 |"]
    tot = {}
    for spec in ("월화", "수목", "금", "토", "일"):
        for kind in ("나", "라"):
            a = acc[(spec, kind)]
            m = a["mis"]
            for k, v in a.items():
                tot.setdefault(kind, {}).setdefault(k, 0)
                tot[kind][k] += v
            f = lambda k: f"{a.get(k, 0) / m * 100:5.1f}%" if m else "-"
            L.append(f"| {spec} | {kind} | {a['n']} | {m} | {f('기본A')} | {f('기본B')} | {f('기본C')} | {f('기본늦음')} |"
                     f" {f('대안A')} | {f('대안B')} | {f('대안C')} | {f('대안늦음')} |")
    for kind in ("나", "라"):
        a = tot[kind]
        m = a["mis"]
        f = lambda k: f"{a.get(k, 0) / m * 100:5.1f}%"
        L.append(f"| 전체 | {kind} | {a['n']} | {m} | {f('기본A')} | {f('기본B')} | {f('기본C')} | {f('기본늦음')} |"
                 f" {f('대안A')} | {f('대안B')} | {f('대안C')} | {f('대안늦음')} |")
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write("\n".join(L) + "\n")
    print("\n".join(L))
