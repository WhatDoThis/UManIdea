# -*- coding: utf-8 -*-
"""깨달음(aha) 기계 측정 + 보장 생성 조건 검증 (1팀 재미 점검, 팀원 m06). 표준 라이브러리만.

실행 (작업 폴더 C:\\Project\\UmanIdea):
  python docs/10_idea/fun-audit/members/tools/aha_measure.py [사양·안당 판 수=300] [봇 판 수=40] [봇 시행=100]
  > docs/10_idea/fun-audit/members/tools/output/aha_measure.txt

8팀 도구(docs/80_gameplay/tools/gen_core.py, sim_bots.py)를 수정 없이 import 만 함. 바이트코드 파일도 쓰지 않음.
판 생성 = gen_core.random_seq / check_board 와 같은 판별(전 색 노출 + 위치 유일 + 무추측 통과 + 사양 조건 + 덮인 비율 ≤ 85%)
깨달음 지표 = aha_trace() (solve_noguess 와 같은 규칙·같은 바퀴 고정, 바퀴별 기록 추가). solve_noguess 와 값 대조를 판마다 assert
봇 = sim_bots.play_one (봇 나 = 기호 추종, 봇 라 = 모양·빈칸·점유 후보 안에서 찍기, 순서 찍기), 각 요일의 S 사용
"""
import os
import random
import statistics as st
import sys
import time

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
GP = os.path.normpath(os.path.join(HERE, "..", "..", "..", "..", "80_gameplay", "tools"))
sys.path.insert(0, GP)
import gen_core as G  # noqa: E402
import sim_bots as SB  # noqa: E402

SEED = 20261206
COVER_CAP = G.COVER_CAP
MAX_SEC = 420                 # 사양·안당 생성 시간 상한(초). 못 채우면 그때까지의 판으로 집계

# 요일 사양: (이름, n, k, S, 현행 사양 조건)
DAYS = [
    ("월·화", 5, 4, 3, lambda m: m["need"] == 0),
    ("수·목", 6, 6, 3, lambda m: m["need"] == 0),
    ("금", 5, 6, 2, lambda m: m["need"] >= 1),
    ("토", 5, 6, 2, lambda m: m["need"] >= 1 and m["depth"] >= 4),
    ("일", 5, 6, 1, lambda m: m["need"] >= 2),
]
# 대안 사양 (월·화 판 다양성 부족 대응): AHA_DAYS=alt 환경 변수로 실행
if os.environ.get("AHA_DAYS") == "alt":
    DAYS = [
        ("월·화 대안 5×5·5", 5, 5, 3, lambda m: m["need"] == 0),
        ("월·화 대안 6×6·5", 6, 5, 3, lambda m: m["need"] == 0),
        ("월·화 대안 4×4·5", 4, 5, 3, lambda m: m["need"] == 0),
    ]


# ------------------------------------------------------------------ 깨달음 추적
def inj_count(cands, cap=10000):
    """후보 목록들에서 서로 다른 칸을 고르는 조합 수 (상한 cap). = 추론 없이 위치를 찍을 때의 경우 수"""
    cands = sorted(cands, key=len)
    cnt = 0

    def rec(i, used):
        nonlocal cnt
        if cnt >= cap:
            return
        if i == len(cands):
            cnt += 1
            return
        for p in cands[i]:
            if p not in used:
                used.add(p)
                rec(i + 1, used)
                used.discard(p)

    rec(0, set())
    return cnt


def aha_trace(n, g, k):
    """solve_noguess 와 같은 규칙으로 풀며 '자명 구간'과 '첫 순서 추론 바퀴(깨달음)'를 기록."""
    sc = G.shape_cands(n, g, k)
    cand = [[p for p in s if G.blank_ok(n, g, p)] for s in sc]
    vis = [0] * k
    for v in g:
        if v >= 0:
            vis[v] += 1
    covered = sum(v != G.BLANK for v in g)
    elim_blank = sum(len(s) - len(c) for s, c in zip(sc, cand))
    elim_occ = elim_order = elim_trans = 0
    rounds = 0
    pre = None                    # 첫 순서 바퀴 직전 상태
    aha = None                    # 첫 순서 바퀴 결과
    fix_hist = []                 # 바퀴별 확정 색 수
    while True:
        changed = True
        while changed:
            changed = False
            fixedpos = {cand[x][0] for x in range(k) if len(cand[x]) == 1}
            for x in range(k):
                if len(cand[x]) > 1:
                    new = [p for p in cand[x] if p not in fixedpos]
                    if len(new) != len(cand[x]):
                        elim_occ += len(cand[x]) - len(new)
                        cand[x], changed = new, True
        fixed_now = {x for x in range(k) if len(cand[x]) == 1}
        if aha is not None and "after" not in aha:
            aha["after"] = fixed_now
        fix_hist.append(len(fixed_now))
        if pre is None:
            un = [x for x in range(k) if len(cand[x]) > 1]
            pre = {"need": len(un), "fixed": set(fixed_now), "elim_blank": elim_blank, "elim_occ": elim_occ,
                   "guess": inj_count([cand[x] for x in un]) if un else 1,
                   "cand_sizes": [len(cand[x]) for x in un]}
        if all(len(c) == 1 for c in cand) or any(len(c) == 0 for c in cand):
            break
        adj = [0] * k
        for x in range(k):
            if len(cand[x]) == 1:
                adj[x] = G.after_mask(n, g, x, cand[x][0])
        clo = G.closure(adj, k)
        hit = False
        r_elim = r_trans = 0
        r_fixed = set()
        for x in range(k):
            if len(cand[x]) == 1:
                continue
            keep = []
            for p in cand[x]:
                m = G.after_mask(n, g, x, p)
                bad = direct = False
                for v in range(k):
                    if m >> v & 1 and clo[v] >> x & 1:
                        bad = True
                        if adj[v] >> x & 1:
                            direct = True
                if bad:
                    r_elim += 1
                    if not direct:
                        r_trans += 1
                else:
                    keep.append(p)
            if len(keep) != len(cand[x]):
                cand[x], hit = keep, True
                if len(keep) == 1:
                    r_fixed.add(x)
        elim_order += r_elim
        elim_trans += r_trans
        if not hit:
            break
        rounds += 1
        if aha is None:
            aha = {"elim": r_elim, "trans": r_trans, "direct_fix": set(r_fixed), "before": set(fixed_now)}
    solved = all(len(c) == 1 for c in cand)
    K = k
    m = {"solved": solved, "need": pre["need"], "contra": elim_order, "trans": elim_trans, "rounds": rounds,
         "elim_blank": elim_blank, "elim_occ": elim_occ, "covered": covered,
         "guess": pre["guess"], "triv_colors": K - pre["need"], "triv_ratio": (K - pre["need"]) / K}
    # 자명 단계 수 = 첫 순서 바퀴 전까지의 소거 수 + 그때까지 확정된 색 수. 전체 단계 = gen_core steps 와 같은 정의
    m["steps"] = elim_blank + elim_occ + elim_order + (K if solved else sum(len(c) == 1 for c in cand))
    m["pre_steps"] = pre["elim_blank"] + pre["elim_occ"] + len(pre["fixed"])
    if aha is None:
        m.update(aha=False, aha_pos=None, aha_fix=0, aha_direct=0, aha_cells=0, aha_cells_ratio=0.0,
                 keystone=False, aha_elim=0)
    else:
        after = aha.get("after", set())
        newly = after - aha["before"]
        m.update(aha=True, aha_elim=aha["elim"], aha_direct=len(aha["direct_fix"]), aha_fix=len(newly),
                 aha_cells=sum(vis[x] for x in newly), keystone=(rounds == 1 and solved))
        m["aha_cells_ratio"] = m["aha_cells"] / covered
        m["aha_pos"] = (m["pre_steps"] + 1) / m["steps"]          # 깨달음이 전체 풀이의 몇 % 지점인가
    return m


def measure(n, k, seq):
    """판 1개 판별 + 지표. 반환 None(출제 불가) 또는 지표 dict"""
    b = G.check_board(n, k, seq)
    if not b or not b["unique"] or not b["solved"]:
        return None
    if b["covered"] / (n * n) > COVER_CAP:
        return None
    m = aha_trace(n, b["g"], k)
    r = b["res"]
    assert (m["need"], m["contra"], m["trans"], m["rounds"], m["steps"], m["solved"]) == \
           (r["need"], r["elim_order"], r["elim_trans"], r["rounds"], r["steps"], r["solved"]), "solve_noguess 불일치"
    m["depth"] = b["depth"]
    m["g"] = b["g"]
    m["seq"] = seq
    return m


# ------------------------------------------------------------------ 보장 조건 안
def cond_A(day, m):          # 안 A: 모든 요일 추론 1회 이상 (need ≥ 1). 금~일은 현행 조건 유지
    return m["need"] >= 1 and (day[0].startswith(("월·화", "수·목")) or day[4](m))


def cond_B(day, m):          # 안 B: A + 결정적 깨달음(순서 추론 1바퀴로 전부 확정) + 찍기 경우 수 ≥ 3
    return cond_A(day, m) and m["keystone"] and m["guess"] >= 3


def cond_C(day, m):          # 안 C: B + 깨달음 순간 동시 확정 칸 ≥ 3 (연출 최소 크기)
    return cond_B(day, m) and m["aha_cells"] >= 3


PLANS = [
    ("현행", "random", lambda d, m: d[4](m)),
    ("안A", "random", cond_A),
    ("안B", "random", cond_B),
    ("안B'", "cluster", cond_B),
    ("안C'", "cluster", cond_C),
]
PLAN_DESC = {
    "현행": "8팀 요일 사양 그대로 (월~목 need 0)",
    "안A": "전 요일 need ≥ 1 (금~일은 현행 조건 유지)",
    "안B": "안A + 결정적 깨달음 1회(순서 추론 1바퀴로 전부 확정) + 찍기 경우 수 ≥ 3",
    "안B'": "안B 조건 + 군집 생성(8팀 gen_construct 방법)",
    "안C'": "안B' + 깨달음 순간 동시 확정 칸 ≥ 3",
}


def near(n, p, dist=2):
    r, c = divmod(p, n)
    return [q for q in range(n * n) if q != p and abs(q // n - r) + abs(q % n - c) <= dist]


def cluster_seq(n, k, rng):
    """8팀 gen_construct.cluster_seq 와 같은 방법(거리 2 이내 군집). import 시 그 파일의 실행부를 피하려고 옮김"""
    cells = [rng.randrange(n * n)]
    while len(cells) < k:
        pool = sorted({q for p in cells for q in near(n, p)} - set(cells))
        cells.append(rng.choice(pool))
    cols = list(range(k))
    rng.shuffle(cols)
    seq = list(zip(cols, cells))
    rng.shuffle(seq)
    return seq


def generate(day, plan, count, seed, max_tries=10_000_000, max_sec=MAX_SEC):
    name, n, k, S, _ = day
    _, method, cond = plan
    rng = random.Random(seed)
    t0 = time.perf_counter()
    tries = 0
    out = []
    while len(out) < count and tries < max_tries and time.perf_counter() - t0 < max_sec:
        tries += 1
        seq = G.random_seq(n, k, rng) if method == "random" else cluster_seq(n, k, rng)
        m = measure(n, k, seq)
        if m is not None and cond(day, m):
            out.append(m)
    return out, tries, time.perf_counter() - t0


def bot_rate(day, boards, nb, trials, seed):
    name, n, k, S, _ = day
    res = {}
    for kind in ("나", "라"):
        rng = random.Random(seed)
        succ = tot = err = 0
        for b in boards[:nb]:
            target = {(q // n, q % n): G.COLS[v] for q, v in enumerate(b["g"]) if v >= 0}
            for _ in range(trials):
                try:
                    r = SB.play_one(kind, n, target, S, rng)
                except (KeyError, IndexError):       # 8팀 봇이 후보 0개 판에서 멈춤 → 실패로 셈, 건수 기록
                    r = ("오류",)
                    err += 1
                succ += r[0] == "성공"
                tot += 1
        res[kind] = (succ, tot, err)
    return res


def canon_board(n, g):
    """목표판의 동형류: 회전·반사 8종 + 색 이름 바꿈(행 우선 첫 등장 순 재명명) 중 최솟값"""
    best = None
    for t in range(8):
        cells = []
        for r in range(n):
            for c in range(n):
                rr, cc = (r, c) if t < 4 else (c, r)
                for _ in range(t % 4):
                    rr, cc = cc, n - 1 - rr
                cells.append(g[rr * n + cc])
        mp = {}
        key = tuple(-1 if v < 0 else mp.setdefault(v, len(mp)) for v in cells)
        if best is None or key < best:
            best = key
    return best


def diversity(n, k, boards):
    shapes = {canon_board(n, b["g"]) for b in boards}
    sigs = set()
    for b in boards:
        pos = [None] * k
        for c, p in b["seq"]:
            pos[c] = p
        sigs.add(G.dag_signature(G.order_dag(n, b["g"], k, pos), k))
    return len(shapes), len(sigs)


def pct(a, b):
    return f"{100 * a / b:.1f}%" if b else "-"


def dist(vals):
    if not vals:
        return "-"
    return f"{st.mean(vals):.2f} / 중앙 {st.median(vals):g} / {min(vals):g}~{max(vals):g}"


def run_job(args):
    pi, di, count, nb, tr = args
    plan, day = PLANS[pi], DAYS[di]
    seed = SEED + pi * 100 + di
    boards, tries, sec = generate(day, plan, count, seed)
    br = bot_rate(day, boards, nb, tr, seed + 7) if boards else None
    return pi, di, boards, tries, sec, br


if __name__ == "__main__":
    from multiprocessing import Pool
    sys.stdout.reconfigure(encoding="utf-8")
    COUNT = int(sys.argv[1]) if len(sys.argv) > 1 else 300
    NB = int(sys.argv[2]) if len(sys.argv) > 2 else 40
    TR = int(sys.argv[3]) if len(sys.argv) > 3 else 100
    T = time.perf_counter()
    jobs = [(pi, di, COUNT, NB, TR) for pi in range(len(PLANS)) for di in range(len(DAYS))]
    jobs.sort(key=lambda j: -(j[0] >= 2))        # 느린 안 먼저
    with Pool(6) as pool:
        out = pool.map(run_job, jobs, chunksize=1)
    R = {(pi, di): (b, t, s, br) for pi, di, b, t, s, br in out}
    print(f"# aha_measure.py 출력 (판 {COUNT}/사양·안 목표, 생성 상한 {MAX_SEC}초, 봇 판 {NB} × 시행 {TR}, 시드 {SEED} + 안×100 + 요일)")
    print(f"# Python {sys.version.split()[0]}, 6프로세스 동시 실행 (판/초 = 프로세스 1개 기준, 동시 실행이라 단독보다 느림)")
    print("# 칸 형식: 평균 / 중앙 / 최소~최대")
    results = {}
    for pi, plan in enumerate(PLANS):
        print(f"\n## 안: {plan[0]} = {PLAN_DESC[plan[0]]} (생성법 {plan[1]})")
        print("| 요일 | 통과/시도 | 수율 | 초 | 판/초 | need | 자명 색 비율 | 깨달음 있음 | 깨달음 위치(%) | "
              "귀류 소거 | 순서 바퀴 | 결정적 1회 | 찍기 경우 수 | 깨달음 확정 색 | 깨달음 확정 칸 | 확정 칸/덮인 칸(%) | 봇 나 | 봇 라 |")
        for di, day in enumerate(DAYS):
            boards, tries, sec, br = R[(pi, di)]
            results[(plan[0], day[0])] = boards
            got = len(boards)
            if got == 0:
                print(f"| {day[0]} | 0/{tries} | 0 | {sec:.1f} | 0 | - |")
                continue
            ah = [b for b in boards if b["aha"]]
            print(f"| {day[0]} | {got}/{tries} | {100 * got / tries:.4f}% | {sec:.1f} | {got / sec:.2f} | "
                  f"{dist([b['need'] for b in boards])} | {st.mean(b['triv_ratio'] for b in boards):.2f} | "
                  f"{pct(len(ah), got)} | {dist([round(100 * b['aha_pos']) for b in ah])} | "
                  f"{dist([b['contra'] for b in boards])} | {dist([b['rounds'] for b in boards])} | "
                  f"{pct(sum(b['keystone'] for b in boards), got)} | {dist([min(b['guess'], 9999) for b in boards])} | "
                  f"{dist([b['aha_fix'] for b in ah])} | {dist([b['aha_cells'] for b in ah])} | "
                  f"{dist([round(100 * b['aha_cells_ratio']) for b in ah])} | "
                  f"{pct(*br['나'][:2])} ({br['나'][1]}, 오류 {br['나'][2]}) | {pct(*br['라'][:2])} ({br['라'][1]}, 오류 {br['라'][2]}) |")
    print("\n## 다양성: 판 중 서로 다른 목표판 동형류(회전·반사·색 바꿈) 수 / 서로 다른 겹침 구조(순서 그래프 동형류) 수")
    print("| 안 | " + " | ".join(d[0] for d in DAYS) + " |")
    for plan in PLANS:
        cells = []
        for day in DAYS:
            bs = results[(plan[0], day[0])]
            a, b2 = diversity(day[1], day[2], bs)
            cells.append(f"{a} / {b2} (판 {len(bs)})")
        print(f"| {plan[0]} | " + " | ".join(cells) + " |")
    print("\n## 안A 판 안에서 안B·안C 조건 충족 비율 (생성 없이 필터만 바꿀 때의 손실)")
    for day in DAYS:
        bs = results[("안A", day[0])]
        if not bs:
            continue
        nb_ = sum(cond_B(day, b) for b in bs)
        nc_ = sum(cond_C(day, b) for b in bs)
        ks = sum(b["keystone"] for b in bs)
        g3 = sum(b["guess"] >= 3 for b in bs)
        print(f"- {day[0]}: 판 {len(bs)} | 결정적 1회 {pct(ks, len(bs))} | 찍기 ≥ 3 {pct(g3, len(bs))} | 안B 충족 {pct(nb_, len(bs))} | 안C 충족 {pct(nc_, len(bs))}")
    print("\n## 분포: 찍기 경우 수(guess)·깨달음 확정 칸 (현행·안A)")
    for pname in ("현행", "안A"):
        for day in DAYS:
            bs = results[(pname, day[0])]
            gs, ac = {}, {}
            for b in bs:
                key = b["guess"] if b["guess"] <= 5 else 6
                gs[key] = gs.get(key, 0) + 1
                if b["aha"]:
                    key = b["aha_cells"] if b["aha_cells"] <= 5 else 6
                    ac[key] = ac.get(key, 0) + 1
            print(f"- {pname} {day[0]}: 찍기 {sorted(gs.items())} (6 = 6 이상) | 깨달음 칸 {sorted(ac.items())} (6 = 6 이상)")
    print("\n## 예시 판 (안C' 각 요일 첫 판): 목표판 / 정답 / 지표")
    for day in DAYS:
        bs = results[("안C'", day[0])]
        if not bs:
            continue
        b = bs[0]
        print(f"### {day[0]}  need {b['need']} | 귀류 {b['contra']} | 찍기 {b['guess']} | 깨달음 위치 {100 * b['aha_pos']:.0f}%"
              f" | 확정 색 {b['aha_fix']} | 확정 칸 {b['aha_cells']}/{b['covered']}")
        for row in G.rows_of(day[1], b["g"]):
            print("    " + row)
        print("    정답 " + G.seq_text(day[1], b["seq"]))
    print(f"\n전체 소요 {time.perf_counter() - T:.1f}초")
