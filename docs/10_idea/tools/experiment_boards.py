# -*- coding: utf-8 -*-
"""사람 대상 실험(E1·E8·E9·E10·E7b·E12)의 판 추출과 '갈린 지점' 판정 검산 (검수 3회차 반영).

실행: python docs/10_idea/tools/experiment_boards.py
      python docs/10_idea/tools/experiment_boards.py --retest   (재시험·연습 판만, 검수 4회차 반영)
표준 라이브러리만 사용. board_check.py 의 함수를 그대로 씀. 묶음마다 시드 고정.
실행 결과 보존본: docs/10_idea/tools/experiment_boards_output.txt (판 모양·정답 순서 포함)
                 --retest 결과: docs/10_idea/tools/experiment_boards_retest_output.txt

하는 일
1) '갈린 지점' 정의(03 3.1)를 6x6 예시 판의 오답 2종에 적용
2) 실험 묶음별로 무작위 판을 만들어 조건 통과분을 시드 순으로 추출해 출력
   - 추출 조건의 '순서 추론 필요 색 수' = 모양+빈칸+점유만 반복 적용한 뒤 위치가 미확정인 색 수
3) 묶음별 수율(무작위 판 대비, 위치 유일 판 대비) 출력
"""
import itertools
import random
import sys

from board_check import cross, depth, level_a, level_b, paint, solve_all

COLS = "RBYGPO"


def diverge(n, target, seq):
    """갈린 지점: 내 판과 목표판이 다른 칸마다 '책임 방울'을 정하고, 그중 내가 가장 먼저 떨어뜨린 방울의 순번.
    책임 방울 = 내 판에서 그 칸에 보이는 색의 방울. 내 판에서 그 칸이 빈칸이면 목표판 그 칸 색의 방울.
    반환: (순번(1부터) 또는 None, 색, 칸별 기호)  기호: x=물들면 안 됨, o=물들어야 함, d=색이 다름
    """
    mine = paint(n, seq)
    order = {c: i + 1 for i, (c, _) in enumerate(seq)}
    marks, resp = {}, set()
    for q in itertools.product(range(n), repeat=2):
        a, b = mine.get(q), target.get(q)
        if a == b:
            continue
        if b is None:
            marks[q] = "x"; resp.add(a)
        elif a is None:
            marks[q] = "o"; resp.add(b)
        else:
            marks[q] = "d"; resp.add(a)
    if not resp:
        return None, None, marks
    c = min(resp, key=lambda x: order[x])
    return order[c], c, marks


def show(n, g):
    return "\n".join("    " + " ".join(g.get((r, c), ".") for c in range(n)) for r in range(n))


def pick(name, n, k, seed, cond, count, trials=40000, exclude=None, quiet=False):
    """무작위 판을 trials 개까지 만들며 위치 유일 + cond 통과 판을 앞에서부터 count 개 고름.
    exclude: 이미 쓰는 판의 모양 집합. 같은 모양은 건너뜀 (재시험 판이 본시험·E12 판과 겹치지 않게)."""
    rng = random.Random(seed)
    cells = list(itertools.product(range(n), repeat=2))
    cols = COLS[:k]
    made = uniq = ok = 0
    out = []
    while made < trials:
        made += 1
        seq = list(zip(cols, rng.sample(cells, k)))
        rng.shuffle(seq)
        g = paint(n, seq)
        if len(set(g.values())) < k or solve_all(n, g, limit=2)[0] != 1:
            continue
        uniq += 1
        need = sum(len(v) > 1 for v in level_a(n, g).values())
        solved = all(len(v) == 1 for v in level_b(n, g).values())
        if not cond(need, depth(n, seq), solved):
            continue
        if exclude is not None and tuple(sorted(g.items())) in exclude:
            continue
        ok += 1
        if len(out) < count:
            out.append((made, seq, g, need))
        if made >= 6000 and len(out) >= count:
            break
    if quiet:
        return out
    print("=" * 6, f"{name} | {n}x{n} 방울 {k} | 시드 {seed}")
    print(f"  무작위 {made} | 위치 유일 {uniq} | 조건 통과 {ok}"
          f" ({ok / uniq:.1%} of 유일, {ok / made:.2%} of 무작위) | 추출 {len(out)}/{count}")
    for no, seq, g, need in out:
        ans = " -> ".join(f"{c}({p[0] + 1},{p[1] + 1})" for c, p in seq)
        print(f"  판 #{no} | 순서 추론 필요 색 {need} | 최대 층 {depth(n, seq)} | 덮인 칸 {len(g)}/{n * n}")
        print(show(n, g))
        print("    정답(한 예):", ans)
    return out


def retest():
    """검수 4회차: 재시험·연습 판 추출. 본시험 E1 나·E8·E12 판과 모양이 겹치지 않게 함."""
    S = 20261205
    used = set()
    for seed, cond, cnt in ((S + 3, lambda need, d, ok: need == 1 and ok, 5),
                            (S + 4, lambda need, d, ok: need == 1 and ok, 2),
                            (S + 7, lambda need, d, ok: need >= 1 and d >= 4 and ok, 3),
                            (S + 8, lambda need, d, ok: need >= 2 and ok, 3)):
        for _, _, g, _ in pick("", 5, 6, seed, cond, cnt, quiet=True):
            used.add(tuple(sorted(g.items())))
    print("=" * 6, f"겹침 확인 대상: 본시험 E1 나 5 + E8 2 + E12 6 = {len(used)}판")
    got = []
    for name, seed, cond, cnt in (
            ("E1 재시험 나' 묶음 ① (금 사양, 순서 추론 필요 색 정확히 1)", S + 10, lambda need, d, ok: need == 1 and ok, 3),
            ("E1 재시험 나' 묶음 ② (순서 추론 필요 색 2 이상)", S + 11, lambda need, d, ok: need >= 2 and ok, 2),
            ("재시험 연습 판 (판정 불가 사유일 때 0부에 추가, 금 사양)", S + 12, lambda need, d, ok: need == 1 and ok, 2),
            ("E8 재시험 (금 사양)", S + 13, lambda need, d, ok: need == 1 and ok, 2)):
        out = pick(name, 5, 6, seed, cond, cnt, exclude=used)
        for _, _, g, _ in out:
            used.add(tuple(sorted(g.items())))
        got += out
    print("=" * 6, f"재시험·연습 판 {len(got)}개 추출, 본시험·E12 판과 모양 겹침 0")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    if "--retest" in sys.argv:
        retest()
        sys.exit(0)
    # 1) 갈린 지점: 6x6 예시 판
    rows = [". . G . . .", "O G G G . .", "O R G B B .",
            "O Y Y B . .", ". . P P P .", ". . . P . ."]
    n = 6
    target = {(r, c): ch for r, line in enumerate(rows) for c, ch in enumerate(line.split()) if ch != "."}
    right = [("O", (2, 0)), ("R", (2, 2)), ("Y", (3, 2)), ("P", (4, 3)), ("B", (2, 3)), ("G", (1, 2))]
    wrong_pos = [("O", (2, 0)), ("R", (2, 1)), ("Y", (3, 2)), ("P", (4, 3)), ("B", (2, 3)), ("G", (1, 2))]
    wrong_ord = [("O", (2, 0)), ("R", (2, 2)), ("Y", (3, 2)), ("B", (2, 3)), ("P", (4, 3)), ("G", (1, 2))]
    free_ord = [("P", (4, 3)), ("O", (2, 0)), ("R", (2, 2)), ("Y", (3, 2)), ("B", (2, 3)), ("G", (1, 2))]
    print("=" * 6, "갈린 지점 (6x6 예시 판)")
    for title, seq in (("정답", right), ("위치 오류: R 을 (3,2) 에", wrong_pos),
                       ("순서 오류: B 를 P 보다 먼저", wrong_ord), ("순서 오류: P 를 Y 보다 먼저", free_ord)):
        i, c, marks = diverge(n, target, seq)
        m = {(r + 1, q + 1): v for (r, q), v in marks.items()}
        print(f"  {title}: 다른 칸 {len(marks)} {m} | 갈린 지점 {i}번째 {c}")
    # 2) 실험 묶음별 판 추출. cond(순서 추론 필요 색 수, 최대 층, 깊이 1 귀류로 풀림)
    S = 20261205
    pick("E1 가 묶음 (월·화 사양)", 5, 4, S + 1, lambda need, d, ok: need == 0, 1)
    pick("E1 가 묶음 (수·목 사양)", 6, 6, S + 2, lambda need, d, ok: need == 0, 1)
    pick("E1 나 묶음 (금 사양)", 5, 6, S + 3, lambda need, d, ok: need == 1 and ok, 5)
    pick("E8 (금 사양, E1 과 다른 시드)", 5, 6, S + 4, lambda need, d, ok: need == 1 and ok, 2)
    pick("E9 덧칠 쪽 (혼합 판과 같은 격자·방울 수)", 5, 3, S + 5, lambda need, d, ok: need == 0, 1)
    pick("E7b 바탕 판 (안개 마스크 전)", 6, 6, S + 6, lambda need, d, ok: need >= 1 and ok, 9)
    pick("E10 색당 1개 쪽 (월·화 사양과 같은 조건, E1 과 다른 시드)", 5, 4, S + 9, lambda need, d, ok: need == 0, 1)
    pick("E12 토 사양", 5, 6, S + 7, lambda need, d, ok: need >= 1 and d >= 4 and ok, 3)
    pick("E12 일 사양", 5, 6, S + 8, lambda need, d, ok: need >= 2 and ok, 3)
