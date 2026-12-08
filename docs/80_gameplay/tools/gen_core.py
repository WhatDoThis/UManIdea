# -*- coding: utf-8 -*-
"""덧칠 순서 판 생성기 공통 모듈 (8팀 팀원 4). 표준 라이브러리만 사용.

출처 표기
- 규칙 정의(십자 확산, 나중 잉크가 덮음), level_a / level_b 의 추론 범위, depth, 무작위 판 만드는 순서는
  1팀 docs/10_idea/tools/board_check.py (paint, shape_cands, blank_ok, level_a, level_b, depth, survey) 를 옮긴 것
- 달라진 점: 칸을 (행, 열) 대신 정수 r*n+c 로, 색을 글자 대신 0..K-1 로 표현. 전수 탐색은 순열 720개 대신
  '덮는 관계 그래프에 순환이 없는가'로 판정(count_positions). 같은 결과임은 gen_test.py 가 1팀 solve_all 과 대조

판 표현
- g: 길이 n*n 리스트. 값 0..K-1 = 색, BLANK(-1) = 빈칸, FOG(-2) = 안개(가려진 칸)
- seq: [(색, 칸)] 떨어뜨린 순서
"""
import itertools
import random

COLS = "RBYGPO"
BLANK = -1
FOG = -2
DIRS = ((0, 0), (-1, 0), (1, 0), (0, -1), (0, 1))
SHAPES = {
    "cross": DIRS,
    "cross2": DIRS + ((-2, 0), (2, 0), (0, -2), (0, 2)),
    "block3": tuple((a, b) for a in (-1, 0, 1) for b in (-1, 0, 1)),
}
_CACHE = {}


def crosses(n, shape="cross"):
    """(칸별 확산 칸 튜플, 칸별 확산 칸 집합). 십자 외 모양은 질문 9 실측용."""
    key = (n, shape)
    if key not in _CACHE:
        t = []
        for r in range(n):
            for c in range(n):
                t.append(tuple((r + dr) * n + (c + dc) for dr, dc in SHAPES[shape]
                               if 0 <= r + dr < n and 0 <= c + dc < n))
        _CACHE[key] = (tuple(t), tuple(frozenset(x) for x in t))
    return _CACHE[key]


def paint(n, seq, shape="cross"):
    CR = crosses(n, shape)[0]
    g = [BLANK] * (n * n)
    for col, p in seq:
        for q in CR[p]:
            g[q] = col
    return g


def depth(n, seq, shape="cross"):
    CR = crosses(n, shape)[0]
    cnt = [0] * (n * n)
    for _, p in seq:
        for q in CR[p]:
            cnt[q] += 1
    return max(cnt)


def random_seq(n, k, rng):
    """1팀 survey 와 같은 난수 소비 순서: sample(칸, k) -> shuffle."""
    cells = list(itertools.product(range(n), repeat=2))
    seq = list(zip(range(k), rng.sample(cells, k)))
    rng.shuffle(seq)
    return [(c, r * n + q) for c, (r, q) in seq]


def shape_cands(n, g, k, shape="cross"):
    """모양 규칙: 그 색의 보이는 칸을 전부 덮는 자리. 보이는 칸이 없는 색(안개 판)은 전 칸."""
    CR, CS = crosses(n, shape)
    vis = [[] for _ in range(k)]
    for q, v in enumerate(g):
        if v >= 0:
            vis[v].append(q)
    out = []
    for x in range(k):
        if not vis[x]:
            out.append(list(range(n * n)))
            continue
        # 대칭 모양이라 'p 가 q 를 덮음' = 'p 가 q 의 확산 칸 안'
        s = set(CR[vis[x][0]])
        for q in vis[x][1:]:
            s &= CS[q]
        out.append(sorted(s))
    return out


def blank_ok(n, g, p, shape="cross"):
    """빈칸 규칙: 확산 칸에 (공개된) 빈칸이 있으면 불가."""
    for q in crosses(n, shape)[0][p]:
        if g[q] == BLANK:
            return False
    return True


def after_mask(n, g, x, p, shape="cross"):
    """순서 규칙: x 를 p 에 두면 확산 칸에 보이는 다른 색은 전부 x 보다 나중. 반환: 그 색들의 비트."""
    m = 0
    for q in crosses(n, shape)[0][p]:
        v = g[q]
        if v >= 0 and v != x:
            m |= 1 << v
    return m


def acyclic(adj, k):
    rem = (1 << k) - 1
    while rem:
        for x in range(k):
            if rem >> x & 1 and not (adj[x] & rem):
                rem ^= 1 << x
                break
        else:
            return False
    return True


def closure(adj, k):
    clo = list(adj)
    changed = True
    while changed:
        changed = False
        for x in range(k):
            m = clo[x]
            new = m
            for v in range(k):
                if m >> v & 1:
                    new |= clo[v]
            if new != m:
                clo[x], changed = new, True
    return clo


def all_positions(n, g, k, limit=2, shape="cross"):
    """목표판을 만드는 (색 -> 칸) 조합을 limit 개까지 반환. 순서가 존재하는 조합만.
    조건: 빈칸에 안 닿음 + 색마다 보이는 칸을 덮음 + '덮인 색이 먼저' 그래프에 순환 없음."""
    cand = [[p for p in s if blank_ok(n, g, p, shape)] for s in shape_cands(n, g, k, shape)]
    order = sorted(range(k), key=lambda x: len(cand[x]))
    masks = [{p: after_mask(n, g, x, p, shape) for p in cand[x]} for x in range(k)]
    found = []
    pos = [None] * k
    adj = [0] * k
    used = set()

    def rec(i):
        if i == k:
            found.append(tuple(pos))
            return len(found) >= limit
        x = order[i]
        for p in cand[x]:
            if p in used:
                continue
            adj[x] = masks[x][p]
            if acyclic(adj, k):
                pos[x] = p
                used.add(p)
                if rec(i + 1):
                    return True
                used.discard(p)
            adj[x] = 0
        pos[x] = None
        return False

    rec(0)
    return found


def count_positions(n, g, k, limit=2, shape="cross"):
    return len(all_positions(n, g, k, limit, shape))


RULE_NAMES = ("모양", "빈칸", "점유", "순서(귀류)", "순서 중 추이 사용")


def solve_noguess(n, g, k, shape="cross", common=False, want_log=False):
    """무추측 풀이기 전체 (03 6장 허용 추론).
    허용: 모양·빈칸·점유의 직접 적용, 확정된 방울에서 나온 순서 관계와 그 추이,
          깊이 1 귀류(후보 1개 가정 -> 순서 규칙 1번 -> 확정 순서와 모순이면 소거)
    불허: 가정 위의 가정, 가정에서 얻은 새 확정의 재전파
    적용 순서(횟수 집계의 기준): 모양 -> 빈칸 -> [점유 고정점 -> 순서 1회전] 반복
    common=True: 미확정 색의 모든 후보에 공통인 순서 관계도 확정으로 침(확장 규칙, 기본은 끔)
    반환 dict: solved, cand, need(첫 점유 고정점 뒤 미확정 색 수 = 1팀 '순서 추론 필요 색 수'),
              shape_sum, elim_blank, elim_occ, elim_order, elim_trans, rounds, steps, log
    """
    sc = shape_cands(n, g, k, shape)
    cand = [[p for p in s if blank_ok(n, g, p, shape)] for s in sc]
    log = []
    res = {"shape_sum": sum(len(s) for s in sc),
           "elim_blank": sum(len(s) - len(c) for s, c in zip(sc, cand)),
           "elim_occ": 0, "elim_order": 0, "elim_trans": 0, "rounds": 0, "need": None}
    if want_log:
        for x in range(k):
            for p in sc[x]:
                if p not in cand[x]:
                    log.append(("빈칸", x, p))
    while True:
        changed = True
        while changed:
            changed = False
            fixedpos = {cand[x][0] for x in range(k) if len(cand[x]) == 1}
            for x in range(k):
                if len(cand[x]) > 1:
                    new = [p for p in cand[x] if p not in fixedpos]
                    if len(new) != len(cand[x]):
                        res["elim_occ"] += len(cand[x]) - len(new)
                        if want_log:
                            log.extend(("점유", x, p) for p in cand[x] if p in fixedpos)
                        cand[x], changed = new, True
        if res["need"] is None:
            res["need"] = sum(len(c) > 1 for c in cand)
            res["cand_a"] = [list(c) for c in cand]
        if all(len(c) == 1 for c in cand) or any(len(c) == 0 for c in cand):
            break
        adj = [0] * k
        for x in range(k):
            if len(cand[x]) == 1:
                adj[x] = after_mask(n, g, x, cand[x][0], shape)
            elif common:
                m = (1 << k) - 1
                for p in cand[x]:
                    m &= after_mask(n, g, x, p, shape)
                adj[x] = m
        clo = closure(adj, k)
        hit = False
        for x in range(k):
            if len(cand[x]) == 1:
                continue
            keep = []
            for p in cand[x]:
                m = after_mask(n, g, x, p, shape)
                bad = direct = False
                for v in range(k):
                    if m >> v & 1 and clo[v] >> x & 1:   # p 라면 x 가 v 보다 먼저인데, 확정 순서는 v 가 x 보다 먼저
                        bad = True
                        if adj[v] >> x & 1:
                            direct = True
                if bad:
                    res["elim_order"] += 1
                    if not direct:
                        res["elim_trans"] += 1
                    if want_log:
                        log.append(("순서(귀류)" if direct else "순서(귀류+추이)", x, p))
                else:
                    keep.append(p)
            if len(keep) != len(cand[x]):
                cand[x], hit = keep, True
        if not hit:
            break
        res["rounds"] += 1
    res["solved"] = all(len(c) == 1 for c in cand)
    res["cand"] = cand
    res["cand_shape"] = [list(s) for s in sc]
    res["cand_blank"] = [[p for p in s if blank_ok(n, g, p, shape)] for s in sc]
    res["shape_fixed"] = sum(len(s) == 1 for s in sc)
    res["elim_total"] = res["elim_blank"] + res["elim_occ"] + res["elim_order"]
    res["steps"] = res["elim_total"] + (k if res["solved"] else sum(len(c) == 1 for c in cand))
    res["log"] = log
    return res


def solve_depth2(n, g, k, shape="cross"):
    """불허 추론의 기준선: 후보 1개를 가정하고 무추측 풀이기를 끝까지 돌려 모순(후보 0)이면 소거.
    '깊이 1 로는 안 풀리고 이것으로는 풀리는 판' = 깊이 2 이상이 필요한 판. 출제 판정에는 쓰지 않음."""
    base = solve_noguess(n, g, k, shape)
    cand = [list(c) for c in base["cand"]]
    if base["solved"]:
        return True
    CR = crosses(n, shape)[0]

    def propagate(cd):
        cd = [list(c) for c in cd]
        while True:
            hit = False
            fixedpos = {}
            for x in range(k):
                if len(cd[x]) == 1:
                    if cd[x][0] in fixedpos:
                        return None
                    fixedpos[cd[x][0]] = x
            adj = [after_mask(n, g, x, cd[x][0], shape) if len(cd[x]) == 1 else 0 for x in range(k)]
            if not acyclic(adj, k):
                return None
            clo = closure(adj, k)
            for x in range(k):
                if len(cd[x]) <= 1:
                    continue
                keep = []
                for p in cd[x]:
                    if p in fixedpos:
                        continue
                    m = after_mask(n, g, x, p, shape)
                    if any(m >> v & 1 and clo[v] >> x & 1 for v in range(k)):
                        continue
                    keep.append(p)
                if not keep:
                    return None
                if len(keep) != len(cd[x]):
                    cd[x], hit = keep, True
            if not hit:
                return cd

    while True:
        hit = False
        for x in range(k):
            if len(cand[x]) <= 1:
                continue
            keep = []
            for p in cand[x]:
                trial = [list(c) for c in cand]
                trial[x] = [p]
                if propagate(trial) is not None:
                    keep.append(p)
            if len(keep) != len(cand[x]):
                cand[x], hit = keep, True
        nxt = propagate(cand)
        if nxt is None:
            return False
        if nxt != cand:
            cand, hit = nxt, True
        if all(len(c) == 1 for c in cand):
            return True
        if not hit:
            return False


def order_dag(n, g, k, pos, shape="cross"):
    """확정 위치에서 '먼저 -> 나중' 관계(순서가 드러나는 쌍). adj[x] = x 보다 나중인 색 비트."""
    return [after_mask(n, g, x, pos[x], shape) for x in range(k)]


def dag_signature(adj, k):
    """겹침 구조의 동형류: 색 이름을 바꿔도 같은 그래프면 같은 값. K <= 6 이라 순열 720개 전수."""
    best = None
    for perm in itertools.permutations(range(k)):
        bits = 0
        for x in range(k):
            m = adj[x]
            for v in range(k):
                if m >> v & 1:
                    bits |= 1 << (perm[x] * k + perm[v])
        if best is None or bits < best:
            best = bits
    return best


def metrics(n, g, k, seq, shape="cross", res=None):
    """난이도 지표 후보 전부. seq 는 정답 한 예."""
    res = res or solve_noguess(n, g, k, shape)
    covered = sum(v != BLANK for v in g)
    vis = [0] * k
    for v in g:
        if v >= 0:
            vis[v] += 1
    pos = [None] * k
    for c, p in seq:
        pos[c] = p
    adj = order_dag(n, g, k, pos, shape)
    edges = sum(bin(m).count("1") for m in adj)
    return {
        "need": res["need"], "depth": depth(n, seq, shape), "covered": covered,
        "cover_ratio": round(covered / (n * n), 4), "steps": res["steps"],
        "elim": res["elim_total"], "elim_blank": res["elim_blank"], "elim_occ": res["elim_occ"],
        "contra": res["elim_order"], "trans": res["elim_trans"], "rounds": res["rounds"],
        "min_visible": min(vis), "shape_sum": res["shape_sum"], "order_pairs": edges,
        "sig": dag_signature(adj, k),
    }


def rule_profile(m):
    """연속 출제 비교용 '풀이 규칙 구성': (빈칸 소거 유무, 점유 소거 유무, 귀류 횟수, 추이 유무)."""
    return (min(m["elim_blank"], 1), min(m["elim_occ"], 1), m["contra"], min(m["trans"], 1))


def rows_of(n, g):
    return [" ".join("." if v == BLANK else "?" if v == FOG else COLS[v] for v in g[r * n:(r + 1) * n])
            for r in range(n)]


def parse_rows(rows):
    n = len(rows)
    g = []
    for line in rows:
        for ch in line.split():
            g.append(BLANK if ch == "." else FOG if ch == "?" else COLS.index(ch))
    return n, g


def seq_text(n, seq):
    return " -> ".join(f"{COLS[c]}({p // n + 1},{p % n + 1})" for c, p in seq)


def parse_seq(n, text):
    out = []
    for tok in text.split("->"):
        tok = tok.strip()
        r, c = tok[2:-1].split(",")
        out.append((COLS.index(tok[0]), (int(r) - 1) * n + int(c) - 1))
    return out


def check_board(n, k, seq, shape="cross"):
    """무작위·구성 판 1개의 판별. 반환 None(전 색 노출 실패) 또는 dict(unique, solved, need, depth, covered, g, res)."""
    g = paint(n, seq, shape)
    if len(set(v for v in g if v >= 0)) < k:
        return None
    uniq = count_positions(n, g, k, 2, shape) == 1
    out = {"g": g, "unique": uniq}
    if uniq:
        res = solve_noguess(n, g, k, shape)
        out.update(res=res, solved=res["solved"], need=res["need"], depth=depth(n, seq, shape),
                   covered=sum(v != BLANK for v in g))
    return out


# 요일 사양과 캠페인 사양의 생성 조건. cond(need, depth) -> bool. 공통 조건(유일해, 전 색 노출, 무추측 통과)은 따로 검사
DAILY_SPECS = [
    ("월·화", 5, 4, 3, "need == 0", lambda need, d: need == 0),
    ("수·목", 6, 6, 3, "need == 0", lambda need, d: need == 0),
    ("금", 5, 6, 2, "need >= 1", lambda need, d: need >= 1),
    ("토", 5, 6, 2, "need >= 1, 최대 층 >= 4", lambda need, d: need >= 1 and d >= 4),
    ("일", 5, 6, 1, "need >= 2", lambda need, d: need >= 2),
]
COVER_CAP = 0.85


def load_fixed26(path):
    """1팀 experiment_boards_output.txt 의 고정 판 26개를 읽음(읽기 전용)."""
    boards = []
    group = None
    with open(path, encoding="utf-8") as f:
        lines = [ln.rstrip("\n") for ln in f]
    i = 0
    while i < len(lines):
        ln = lines[i]
        if ln.startswith("======") and "방울" in ln:
            head = ln.strip("= ").split("|")
            group = head[0].strip()
            n = int(head[1].split("x")[0])
            k = int(head[1].split("방울")[1])
        elif ln.strip().startswith("판 #") and group:
            parts = [s.strip() for s in ln.split("|")]
            no = int(parts[0].split("#")[1])
            need = int(parts[1].split()[-1])
            dep = int(parts[2].split()[-1])
            cov = int(parts[3].split()[-1].split("/")[0])
            rows = [lines[i + 1 + r].strip() for r in range(n)]
            ans = lines[i + 1 + n].split(":", 1)[1]
            _, g = parse_rows(rows)
            boards.append({"name": f"{group} #{no}", "group": group, "n": n, "k": k, "g": g,
                           "seq": parse_seq(n, ans), "need": need, "depth": dep, "covered": cov})
            i += n + 1
        i += 1
    return boards


# ---------------- 안개 마스크 검증기 (질문 5, 03 6장 검증 4단계의 4) ----------------
def apply_mask(g, cells):
    h = list(g)
    for q in cells:
        h[q] = FOG
    return h


def fog_full_boards(n, h, k, limit=2, shape="cross", combo_cap=200000):
    """공개 칸(FOG 아닌 칸)과 모순 없는 '전체 결과판'을 limit 개까지 모음.
    조건: 색마다 방울 1개(전 색 사용), 서로 다른 칸, 공개 빈칸에 안 닿음, 공개 색 칸은 그 색 방울이 덮고
          그 칸을 덮는 다른 방울은 전부 그 색보다 먼저(after_mask 순환 없음). 순서는 위치마다 위상 순서를 전수.
    반환 (결과판 집합, 조사한 위치 조합 수, 상한 도달 여부)"""
    CR = crosses(n, shape)[0]
    cand = [[p for p in s if blank_ok(n, h, p, shape)] for s in shape_cands(n, h, k, shape)]
    order = sorted(range(k), key=lambda x: len(cand[x]))
    masks = [{p: after_mask(n, h, x, p, shape) for p in cand[x]} for x in range(k)]
    fogs = [q for q, v in enumerate(h) if v == FOG]
    boards = set()
    pos = [None] * k
    adj = [0] * k
    used = set()
    combos = [0]

    def topo_boards():
        # adj[x] = x 보다 나중이어야 하는 색. 위상 순서 전수 -> 안개 칸의 맨 위 색만 계산
        res = set()
        for perm in itertools.permutations(range(k)):
            seen = 0
            ok = True
            for x in perm:
                # x 보다 먼저여야 하는 색(y: adj[y] 에 x)이 아직 안 나왔으면 불가
                for y in range(k):
                    if adj[y] >> x & 1 and not (seen >> y & 1):
                        ok = False
                        break
                if not ok:
                    break
                seen |= 1 << x
            if not ok:
                continue
            top = {}
            for x in perm:
                for q in CR[pos[x]]:
                    top[q] = x
            full = tuple(h[q] if h[q] != FOG else top.get(q, BLANK) for q in range(n * n))
            res.add(full)
            if len(res) >= limit:
                break
        return res

    def rec(i):
        if i == k:
            combos[0] += 1
            boards.update(topo_boards())
            return len(boards) >= limit or combos[0] >= combo_cap
        x = order[i]
        for p in cand[x]:
            if p in used:
                continue
            adj[x] = masks[x][p]
            if acyclic(adj, k):
                pos[x] = p
                used.add(p)
                if rec(i + 1):
                    return True
                used.discard(p)
            adj[x] = 0
        pos[x] = None
        return False

    rec(0)
    return boards, combos[0], combos[0] >= combo_cap


def fog_noguess(n, h, k, shape="cross"):
    """열지 않아도 무추측으로 풀리는가: (1) 무추측 풀이기로 전 색 위치 확정
    (2) 안개 칸마다 그 칸을 덮는 방울 중 맨 위가 '확정 위치에서 드러난 순서 관계의 추이'로 정해짐."""
    res = solve_noguess(n, h, k, shape)
    if not res["solved"]:
        return False, res
    CR = crosses(n, shape)[0]
    pos = [c[0] for c in res["cand"]]
    clo = closure([after_mask(n, h, x, pos[x], shape) for x in range(k)], k)
    for q, v in enumerate(h):
        if v != FOG:
            continue
        cover = [x for x in range(k) if q in CR[pos[x]]]
        if len(cover) <= 1:
            continue
        if not any(all(y == d or clo[y] >> d & 1 for y in cover) for d in cover):
            return False, res
    return True, res


def fog_check(n, g, k, cells, shape="cross"):
    """안개 마스크 1개 판정. 반환 dict(unique_full, noguess, ok, combos)"""
    h = apply_mask(g, cells)
    boards, combos, capped = fog_full_boards(n, h, k, 2, shape)
    uniq = len(boards) == 1 and not capped and next(iter(boards)) == tuple(g)
    ng, _ = fog_noguess(n, h, k, shape)
    return {"h": h, "unique_full": uniq, "noguess": ng, "ok": uniq and ng, "combos": combos, "capped": capped}
