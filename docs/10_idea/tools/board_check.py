# -*- coding: utf-8 -*-
"""덧칠 순서 판 검산·표본 조사 (검수 1회차 작성, 3회차에 실행 결과 보존: board_check_output.txt).

실행: python docs/10_idea/tools/board_check.py
표준 라이브러리만 사용, 난수 시드 고정(20261204).

하는 일
1) 6x6 예시 판: 전수 탐색 유일성, 규칙 단계별 후보 수, 순서가 드러나는 쌍, 되감기 비용
2) 5x5 예시 판(m02 4.2): 같은 점검
3) 무작위 판 표본 조사 7개 사양 x 6,000판: 위치 유일 비율, 순서 추론 필요 색 수 분포,
   덮인 칸 비율, 깊이 1 귀류로 풀리는지 (실행 약 2분)

용어: '순서 추론 필요 색 수' = 모양+빈칸+점유 규칙만 반복 적용한 뒤에도 위치가 하나로
정해지지 않는 색의 수
"""
import itertools
import random
import sys

SEED = 20261204
DIRS = ((0, 0), (-1, 0), (1, 0), (0, -1), (0, 1))


def cross(n, p):
    r, c = p
    return [(r + dr, c + dc) for dr, dc in DIRS if 0 <= r + dr < n and 0 <= c + dc < n]


def paint(n, seq):
    """seq: [(색, 칸)] 떨어뜨린 순서. 반환: {칸: 색}"""
    g = {}
    for col, p in seq:
        for q in cross(n, p):
            g[q] = col
    return g


def parse(rows):
    n = len(rows)
    g = {}
    for r, line in enumerate(rows):
        for c, ch in enumerate(line.split()):
            if ch != ".":
                g[(r, c)] = ch
    return n, g


def shape_cands(n, g, col):
    vis = [p for p, v in g.items() if v == col]
    return [p for p in itertools.product(range(n), repeat=2)
            if all(q in cross(n, p) for q in vis)]


def blank_ok(n, g, p):
    return all(q in g for q in cross(n, p))


def solve_all(n, g, limit=3):
    """전수 탐색. 반환: (위치 조합 수, 목표판을 만드는 (위치,순서) 수)"""
    cols = sorted(set(g.values()))
    cand = {c: [p for p in shape_cands(n, g, c) if blank_ok(n, g, p)] for c in cols}
    pos_sets, total = set(), 0
    for combo in itertools.product(*(cand[c] for c in cols)):
        if len(set(combo)) < len(cols):
            continue
        hit = 0
        for perm in itertools.permutations(range(len(cols))):
            if paint(n, [(cols[i], combo[i]) for i in perm]) == g:
                hit += 1
        if hit:
            pos_sets.add(combo)
            total += hit
            if len(pos_sets) >= limit:
                break
    return len(pos_sets), total


def level_a(n, g):
    """모양 + 빈칸 + 점유만 반복 적용. 반환: 색별 남은 후보"""
    cols = sorted(set(g.values()))
    cand = {c: [p for p in shape_cands(n, g, c) if blank_ok(n, g, p)] for c in cols}
    changed = True
    while changed:
        changed = False
        fixed = {cand[c][0] for c in cols if len(cand[c]) == 1}
        for c in cols:
            if len(cand[c]) > 1:
                new = [p for p in cand[c] if p not in fixed]
                if len(new) != len(cand[c]):
                    cand[c], changed = new, True
    return cand


def closure(rel):
    rel = set(rel)
    while True:
        add = {(a, d) for a, b in rel for c, d in rel if b == c} - rel
        if not add:
            return rel
        rel |= add


def level_b(n, g):
    """level_a + 순서 규칙(깊이 1 귀류). 가정은 후보 1개, 사용하는 사실은 확정분과 그 추이 폐쇄뿐."""
    cols = sorted(set(g.values()))
    cand = level_a(n, g)
    while True:
        fixed = {c: cand[c][0] for c in cols if len(cand[c]) == 1}
        rel = set()
        for x, px in fixed.items():
            for q in cross(n, px):
                if g[q] != x:
                    rel.add((x, g[q]))          # x 가 먼저, 보이는 색이 나중
            for z, pz in fixed.items():
                if z != x:
                    for q in cross(n, px):
                        if q in cross(n, pz) and g[q] == x:
                            rel.add((z, x))      # 겹친 칸이 x 로 보이면 z 가 먼저
        rel = closure(rel)
        changed = False
        for x in cols:
            if len(cand[x]) == 1:
                continue
            keep = []
            for p in cand[x]:
                if p in fixed.values():
                    continue
                need = set()
                bad = False
                for q in cross(n, p):
                    v = g[q]
                    if v != x:
                        need.add((x, v))
                        if v in fixed and q not in cross(n, fixed[v]):
                            bad = True           # 그 칸을 칠할 수 없는 색이 보임
                for z, pz in fixed.items():
                    for q in cross(n, p):
                        if q in cross(n, pz) and g[q] == x:
                            need.add((z, x))
                if bad or any((b, a) in rel for a, b in need):
                    continue
                keep.append(p)
            if len(keep) != len(cand[x]):
                cand[x], changed = keep, True
        if not changed:
            return cand


def revealed_pairs(n, seq):
    """겹치는 쌍 가운데 겹친 칸이 둘 중 한 색으로 보이는 쌍(순서가 드러나는 쌍)과 그렇지 않은 쌍."""
    g = paint(n, seq)
    pos = dict(seq)
    shown, hidden = [], []
    for a, b in itertools.combinations(pos, 2):
        common = [q for q in cross(n, pos[a]) if q in cross(n, pos[b])]
        if not common:
            continue
        (shown if any(g[q] in (a, b) for q in common) else hidden).append((a, b))
    return shown, hidden


def depth(n, seq):
    cnt = {}
    for _, p in seq:
        for q in cross(n, p):
            cnt[q] = cnt.get(q, 0) + 1
    return max(cnt.values())


def report(name, rows, answer):
    n, g = parse(rows)
    cols = sorted(set(g.values()))
    print("=" * 6, name)
    print("정답 재현 일치:", paint(n, answer) == g, "| 색칠 칸", len(g), "/", n * n,
          "| 최대 층", depth(n, answer))
    print("전수 탐색 (위치 조합 수, 순서 포함 해 수):", solve_all(n, g, limit=10))
    free = sorted({p for p in itertools.product(range(n), repeat=2) if blank_ok(n, g, p)})
    print("빈칸에 닿지 않는 자리 수:", len(free), "/ 방울", len(cols))
    for c in cols:
        s = shape_cands(n, g, c)
        b = [p for p in s if blank_ok(n, g, p)]
        print(f"  {c}: 모양 {len(s)} -> +빈칸 {len(b)} -> +점유 {len(level_a(n, g)[c])}"
              f" -> +순서 {len(level_b(n, g)[c])}")
    a = level_a(n, g)
    print("모양+빈칸+점유로 확정되는 색:", sum(len(v) == 1 for v in a.values()), "/", len(cols),
          "| 순서 추론 필요 색 수:", sum(len(v) > 1 for v in a.values()))
    shown, hidden = revealed_pairs(n, answer)
    print("겹치는 쌍:", len(shown) + len(hidden), "| 순서가 드러나는 쌍:", len(shown),
          "| 가려져 자유인 쌍:", hidden)
    # 되감기 비용: i 번째(1부터) 방울 하나가 틀렸을 때 다시 떨어뜨려야 하는 방울 수
    k = len(answer)
    print("고치기 비용 (틀린 방울이 i 번째일 때 다시 놓는 방울 수 = K-i+1):",
          [k - i + 1 for i in range(1, k + 1)])


def survey(n, k, trials, rng):
    """무작위 배치 trials 판 → 전 색 노출 → 위치 유일 판만 남겨 규칙 단계별로 분류."""
    cols = "RBYGPO"[:k]
    cells = list(itertools.product(range(n), repeat=2))
    vis = uniq = unsolved = 0
    hist, cov_all, cov_need, deep4 = {}, [], [], 0
    for _ in range(trials):
        seq = list(zip(cols, rng.sample(cells, k)))
        rng.shuffle(seq)
        g = paint(n, seq)
        if len(set(g.values())) < k:
            continue
        vis += 1
        if solve_all(n, g, limit=2)[0] != 1:
            continue
        uniq += 1
        need = sum(len(v) > 1 for v in level_a(n, g).values())
        hist[need] = hist.get(need, 0) + 1
        cov_all.append(len(g) / (n * n))
        if need:
            cov_need.append(len(g) / (n * n))
            deep4 += depth(n, seq) >= 4
            if not all(len(v) == 1 for v in level_b(n, g).values()):
                unsolved += 1
    n1 = uniq - hist.get(0, 0)
    n2 = sum(v for kk, v in hist.items() if kk >= 2)
    avg = lambda xs: f"{sum(xs) / len(xs):.0%}" if xs else "-"
    print(f"{n}x{n} 방울 {k}: 무작위 {trials} | 전 색 노출 {vis} | 위치 유일 {uniq} ({uniq / trials:.0%})"
          f" | 순서 추론 필요 색 수 분포 {dict(sorted(hist.items()))}"
          f" | 0개 {hist.get(0, 0) / uniq:.1%}, 1개 이상 {n1} ({n1 / uniq:.1%} of 유일, {n1 / trials:.1%} of 무작위),"
          f" 2개 이상 {n2} ({n2 / uniq:.1%} of 유일, {n2 / trials:.2%} of 무작위)"
          f" | 덮인 칸 비율 평균: 전체 {avg(cov_all)}, 1개 이상 판 {avg(cov_need)}"
          f" | 1개 이상 판 중 최대 4층 이상 {deep4} | 깊이 1 귀류로 안 풀림 {unsolved}")
    return n1, unsolved


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    ex6 = [". . G . . .", "O G G G . .", "O R G B B .",
           "O Y Y B . .", ". . P P P .", ". . . P . ."]
    ans6 = [("O", (2, 0)), ("R", (2, 2)), ("Y", (3, 2)), ("P", (4, 3)), ("B", (2, 3)), ("G", (1, 2))]
    report("6x6 예시 판 (03 4장)", ex6, ans6)
    ex5 = [". R B . .", "R B Y B .", ". Y Y Y .", ". . Y . .", ". . . . ."]
    ans5 = [("R", (1, 1)), ("B", (1, 2)), ("Y", (2, 2))]
    report("5x5 예시 판 (m02 4.2)", ex5, ans5)
    rng = random.Random(SEED)
    print("=" * 6, "무작위 판 표본 조사 (시드", SEED, ")")
    tot = bad = 0
    for n, k in ((7, 6), (6, 6), (6, 5), (5, 4), (5, 5), (5, 6), (4, 5)):
        a, b = survey(n, k, 6000, rng)
        tot, bad = tot + a, bad + b
    print("순서 추론 필요 판 합계", tot, "| 그중 깊이 1 귀류로 안 풀림", bad)
