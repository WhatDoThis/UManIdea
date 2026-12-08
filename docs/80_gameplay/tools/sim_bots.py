# -*- coding: utf-8 -*-
"""모의 플레이 봇 5종 + 실행기 (팀원 5). 표준 라이브러리만, 시드 고정.

실행: python docs/80_gameplay/tools/sim_bots.py [판당 시행 수=200]  → output/sim_bots.txt
규칙: sim_engine.Game (03_concept 3.1 상태 기계)을 그대로 씀 → 봇이 규칙 위반 행동을 하면 RuleError 로 멈춤.
봇은 사람이 아님. 사람 실험(E1·E8·E12)을 대신하지 않음. 출력은 '추론 없이 어디까지 되는가'의 기계 쪽 참고값.

봇 (행동 규칙 표는 members/05_experiments-simulation.md 3장)
  가 random  : 규칙 무시. 빈 칸 아무 곳·색 순서 무작위. 불일치 → 무작위 순번 되감기 → 남은 방울 다시 무작위
  나 symbol  : 위치 = 눈 대조 점수 순(색이 같은 칸 +1, 빈칸 −1), 순서 무작위. 불일치 → 기호만 읽고 고침
               ○ → 그 칸 목표색 방울을 그 칸에 닿는 다음 후보로 / × → 그 칸에 보이는 색 방울을 그 칸에 안 닿는 다음 후보로
               △ → 목표색 방울이 이미 그 칸에 닿으면 내 판 색 방울 뒤로 순서 이동, 안 닿으면 닿는 다음 후보로
  다 diverge : 시작은 나와 같음. 불일치 → '갈린 지점' 방울만 되감아 그 방울만 다시 놓음(앞 방울 불변, 뒤 방울은 같은 칸·같은 순서)
               그 방울 책임 칸에 ×/○ 가 있으면 칸을 바꾸고, △ 만 있으면 한 칸씩 뒤 순번으로
  다2 diverge_alt : 다와 같고 책임 방울만 대안 정의('두 방울 중 먼저 것', 03 3.1)
  라 partial : 위치 후보 = level_a(모양·빈칸·점유)만 남긴 칸, 그 안에서 무작위. 순서 무작위(찍음). 불일치 → 나와 같은 기호 처리
판정 전 되감기는 어느 봇도 하지 않음. S 무제한은 판정 30회에서 '미완'(사람 실험의 300초 상한에 대응하는 기계 상한)
"""
import itertools
import math
import os
import random
import sys
import time
from multiprocessing import Pool

sys.dont_write_bytecode = True
import sim_engine as E  # noqa: E402
import sim_boards as SB  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "output", "sim_bots.txt")
SEED = 20261205
S_LIST = (1, 2, 3, None)
CAP = 30                      # 무제한 S 의 판정 상한
BOTS = ("가", "나", "다", "다2", "라")
BOT_NAME = {"가": "무작위", "나": "기호 추종", "다": "갈린 지점", "다2": "갈린 지점(대안 정의)", "라": "부분 추론"}


# ---------------------------------------------------------------- 봇
class Bot:
    def __init__(self, n, target, rng):
        self.n, self.t, self.rng = n, target, rng
        self.cols = sorted(set(target.values()))
        self.cells = list(itertools.product(range(n), repeat=2))
        self.tried = set()

    def ranks(self):
        """색별 위치 후보 순위 (눈 대조 점수, 같은 점수는 무작위)"""
        out = {}
        for c in self.cols:
            sc = []
            for p in self.cells:
                s = sum(1 if self.t.get(q) == c else (-1 if q not in self.t else 0) for q in E.cross(self.n, p))
                sc.append((-s, self.rng.random(), p))
            out[c] = [p for _, _, p in sorted(sc)]
        return out

    def start(self):
        self.rank = self.ranks()
        self.ptr = {c: 0 for c in self.cols}
        self.pos = {}
        for c in self.cols:
            self._set_next(c, lambda p: True, first=True)
        self.order = self.cols[:]
        self.rng.shuffle(self.order)
        self.plan = [(c, self.pos[c]) for c in self.order]
        self.tried.add(tuple(self.plan))

    def _set_next(self, c, ok, first=False):
        """색 c 의 후보 순위에서 조건 ok 를 만족하고 다른 색이 안 쓰는 다음 칸으로 옮김. 없으면 다음 칸."""
        lst = self.rank[c]
        used = {p for x, p in self.pos.items() if x != c}
        start = self.ptr[c] if first else self.ptr[c] + 1
        for k in range(len(lst)):
            j = (start + k) % len(lst)
            if lst[j] not in used and (ok(lst[j]) or k == len(lst) - 1):
                self.ptr[c] = j
                self.pos[c] = lst[j]
                return

    def next_drop(self, g):
        return self.plan[len(g.seq)]

    def _finish(self, g, idx):
        """plan 이 이미 쓴 조합이면 idx 이후 순서를 섞어 새 조합을 찾음. 반환: 되감기 순번(0부터)"""
        self.plan = [(c, self.pos[c]) for c in self.order]
        for _ in range(30):
            if tuple(self.plan) not in self.tried:
                break
            tail = self.order[idx:]
            self.rng.shuffle(tail)
            self.order = self.order[:idx] + tail
            self.plan = [(c, self.pos[c]) for c in self.order]
        self.tried.add(tuple(self.plan))
        # 되감기 지점 = plan 과 현재 seq 가 처음 달라지는 곳
        k = 0
        while k < len(g.seq) and g.seq[k] == self.plan[k]:
            k += 1
        return min(k, len(g.seq) - 1)


class RandomBot(Bot):
    def start(self):
        self.plan = self._fill([])

    def _fill(self, prefix):
        used_c = {c for c, _ in prefix}
        used_p = {p for _, p in prefix}
        rest = [c for c in self.cols if c not in used_c]
        self.rng.shuffle(rest)
        free = [p for p in self.cells if p not in used_p]
        return prefix + list(zip(rest, self.rng.sample(free, len(rest))))

    def on_mismatch(self, g):
        idx = self.rng.randrange(len(g.seq))
        self.plan = self._fill(list(g.seq[:idx]))
        return idx


class SymbolBot(Bot):
    def on_mismatch(self, g):
        _, _, marks = g.feedback()
        mine = E.paint(self.n, g.seq)
        n = self.n
        idx_of = {c: i for i, (c, _) in enumerate(g.seq)}
        changed = []
        for q in sorted(marks):
            m = marks[q]
            if m == E.O_MARK:
                c = self.t[q]
                if c in changed:
                    continue
                self._set_next(c, lambda p, q=q: q in E.cross(n, p))
                changed.append(c)
            elif m == E.X_MARK:
                c = mine[q]
                if c in changed:
                    continue
                self._set_next(c, lambda p, q=q: q not in E.cross(n, p))
                changed.append(c)
            else:
                a, b = mine[q], self.t[q]
                if b in changed:
                    continue
                if q in E.cross(n, self.pos[b]):
                    if self.order.index(b) < self.order.index(a):
                        self.order.remove(b)
                        self.order.insert(self.order.index(a) + 1, b)
                else:
                    self._set_next(b, lambda p, q=q: q in E.cross(n, p))
                changed.append(b)
        idx = min([idx_of[c] for c in changed] or [0])
        return self._finish(g, idx)


class PartialBot(SymbolBot):
    def ranks(self):
        a = E.level_a(self.n, self.t)
        out = {}
        for c in self.cols:
            lst = a[c][:]
            self.rng.shuffle(lst)
            out[c] = lst
        return out


class DivergeBot(SymbolBot):
    alt = False

    def on_mismatch(self, g):
        fn = E.diverge_alt if self.alt else E.diverge
        i, c, marks = fn(self.n, self.t, g.seq)
        resp = E.responsible(self.n, self.t, g.seq, alt=self.alt)
        kinds = {marks[q] for q, x in resp.items() if x == c}
        idx = i - 1
        n = self.n
        mine = E.paint(n, g.seq)
        rest = [x for x, _ in g.seq[idx + 1:]]
        used = {p for x, p in g.seq[:idx]} | {p for x, p in g.seq[idx + 1:]}
        cur = self.pos[c]
        qs = [q for q, x in resp.items() if x == c]
        need_in = [q for q in qs if marks[q] == E.O_MARK or (marks[q] == E.D_MARK and self.t[q] == c)]
        need_out = [q for q in qs if marks[q] == E.X_MARK or (marks[q] == E.D_MARK and mine[q] == c)]
        fit = [p for p in self.rank[c] if p not in used and all(q in E.cross(n, p) for q in need_in)
               and not any(q in E.cross(n, p) for q in need_out)]
        cells = [p for p in self.rank[c][:10] if p not in used]
        slots = list(range(len(rest) + 1))
        if kinds & {E.X_MARK, E.O_MARK}:      # 칸 먼저 바꿈: 기호에 맞는 칸 → 그 밖의 칸, 순번은 그대로부터
            opts = [(p, s) for s in slots for p in (fit + [x for x in cells if x not in fit]) if p != cur]
            opts += [(cur, s) for s in slots[1:]]
        else:                                  # △ 만: 같은 칸에서 한 칸씩 뒤 순번 → 그다음 칸 바꿈
            opts = [(cur, s) for s in slots[1:]] + [(p, s) for p in cells if p != cur for s in slots]
        for p, s in opts:
            order = self.order[:idx] + rest[:s] + [c] + rest[s:]
            pos = dict(self.pos, **{c: p})
            plan = tuple((x, pos[x]) for x in order)
            if plan not in self.tried:
                break
        self.order, self.pos = order, pos
        self.plan = list(plan)
        self.tried.add(plan)
        return idx


class DivergeAltBot(DivergeBot):
    alt = True


CLASSES = {"가": RandomBot, "나": SymbolBot, "다": DivergeBot, "다2": DivergeAltBot, "라": PartialBot}


def play_one(kind, n, target, S, rng):
    """한 판 시행. 반환: (결과, u, 판정 수)"""
    g = E.Game(n, target, S)
    bot = CLASSES[kind](n, target, rng)
    bot.start()
    while g.state not in ("성공", "실패"):
        if g.judgments >= CAP:
            return "미완", g.u, g.judgments
        if g.state == "진행":
            c, p = bot.next_drop(g)
            g.drop(c, p)
        else:
            g.rewind(bot.on_mismatch(g))
    return g.state, g.u, g.judgments


# ---------------------------------------------------------------- 실행
def run_board(args):
    b, trials, seed = args
    rng = random.Random(seed)
    res = {}
    for kind in BOTS:
        for S in S_LIST:
            rec = [play_one(kind, b["n"], b["target"], S, rng) for _ in range(trials)]
            res[(kind, S)] = rec
    return b["id"], b["spec"], res


def boards_all():
    fixed = [b for b in E.load_fixed() if b["group"] in ("E1가-월화", "E1가-수목", "E1나-금", "E8-금", "E12-토", "E12-일")]
    spec_of = {"E1가-월화": "월화", "E1가-수목": "수목", "E1나-금": "금", "E8-금": "금", "E12-토": "토", "E12-일": "일"}
    out = [dict(b, spec=spec_of[b["group"]], src="고정") for b in fixed]
    out += [dict(b, src="생성") for b in SB.load()]
    return out


SPEC_S = {"월화": 3, "수목": 3, "금": 2, "토": 2, "일": 1}


def summarize(recs):
    k = len(recs)
    suc = [r for r in recs if r[0] == "성공"]
    fail = sum(r[0] == "실패" for r in recs)
    unf = sum(r[0] == "미완" for r in recs)
    u = [r[1] for r in suc]
    g1 = sum(x == 0 for x in u)
    g2 = sum(x == 1 for x in u)
    g3 = sum(x >= 2 for x in u)
    return {"n": k, "succ": len(suc) / k, "fail": fail / k, "unf": unf / k,
            "u_mean": (sum(u) / len(u)) if u else float("nan"),
            "g": (g1 / k, g2 / k, g3 / k), "first": g1 / k, "second": g2 / k}


def fmt_pct(x):
    return f"{x * 100:5.1f}%"


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    trials = int(sys.argv[1]) if len(sys.argv) > 1 else 200
    t0 = time.time()
    bs = boards_all()
    jobs = [(b, trials, SEED + i) for i, b in enumerate(bs)]
    with Pool() as pool:
        results = pool.map(run_board, jobs, chunksize=4)
    L = [f"# sim_bots.py 출력 (명령: python docs/80_gameplay/tools/sim_bots.py {trials})",
         f"# 시드 {SEED}+판 순번, 판 {len(bs)}개 (고정 {sum(b['src'] == '고정' for b in bs)}, 생성 {sum(b['src'] == '생성' for b in bs)}),"
         f" 봇 {len(BOTS)}종 x S {len(S_LIST)}종 x 판당 {trials}회, 무제한 S 판정 상한 {CAP}"]
    # 1) 봇 x S 전체 (금 사양 판 전부: 고정 E1 나 5 + E8 2 + 생성 120)
    groups = {}
    for bid, spec, res in results:
        for key, rec in res.items():
            groups.setdefault((spec, bid.startswith("생성")), {}).setdefault(key, []).extend(rec)
            groups.setdefault((spec, None), {}).setdefault(key, []).extend(rec)
    L.append("")
    L.append("## 1. 사양 x 봇 x S: 성공 / 실패 / 미완 / 평균 u(성공 판) / 등급 분포 u0·u1·u2+ (시행 대비)")
    for spec in ("월화", "수목", "금", "토", "일"):
        d = groups[(spec, None)]
        nb = sum(1 for _, s, _ in results if s == spec)
        L.append(f"### {spec} (판 {nb}개)")
        L.append("| 봇 | S | 시행 | 성공 | 실패 | 미완 | 평균 u | u0 | u1 | u2+ |")
        for kind in BOTS:
            for S in S_LIST:
                s = summarize(d[(kind, S)])
                L.append(f"| {kind} {BOT_NAME[kind]} | {'무제한' if S is None else S} | {s['n']} | {fmt_pct(s['succ'])} |"
                         f" {fmt_pct(s['fail'])} | {fmt_pct(s['unf'])} | {s['u_mean']:.2f} | {fmt_pct(s['g'][0])} |"
                         f" {fmt_pct(s['g'][1])} | {fmt_pct(s['g'][2])} |")
    # 2) 고정 판 vs 생성 판 (금)
    L.append("")
    L.append("## 2. 금 사양: 고정 판(E1 나 5 + E8 2) vs 생성 판 120, S = 2 성공률")
    L.append("| 봇 | 고정 7판 | 생성 120판 |")
    for kind in BOTS:
        a = summarize(groups[("금", False)][(kind, 2)])["succ"]
        b = summarize(groups[("금", True)][(kind, 2)])["succ"]
        L.append(f"| {kind} | {fmt_pct(a)} | {fmt_pct(b)} |")
    # 3) 요일 사양별 자기 S 에서 성공률 (질문 8 기계 쪽)
    L.append("")
    L.append("## 3. 요일 사양별 자기 S(월화·수목 3, 금·토 2, 일 1)에서 성공률·실패율")
    L.append("| 봇 | 월화 | 수목 | 금 | 토 | 일 |")
    for kind in BOTS:
        row = []
        for spec in ("월화", "수목", "금", "토", "일"):
            s = summarize(groups[(spec, None)][(kind, SPEC_S[spec])])
            row.append(f"{fmt_pct(s['succ'])} / {fmt_pct(s['fail'])}")
        L.append(f"| {kind} | " + " | ".join(row) + " |")
    # 4) 판별 고정 판 (E1·E8·E12) 자기 S 성공률
    L.append("")
    L.append("## 4. 고정 판별 성공률 (자기 사양 S, 판당 시행 수 위와 같음)")
    L.append("| 판 | S | 가 | 나 | 다 | 다2 | 라 |")
    for bid, spec, res in results:
        if bid.startswith("생성"):
            continue
        S = SPEC_S[spec]
        L.append(f"| {bid} | {S} | " + " | ".join(fmt_pct(summarize(res[(k, S)])["succ"]) for k in BOTS) + " |")
    # 5) 판 단위 분포: 금 생성 120판에서 봇 나·라 S=2 성공률의 사분위
    L.append("")
    L.append("## 5. 금 생성 120판: 판별 성공률 분포 (S = 2)")
    for kind in ("나", "다", "라"):
        v = sorted(summarize(res[(kind, 2)])["succ"] for bid, spec, res in results if spec == "금" and bid.startswith("생성"))
        q = lambda p: v[min(len(v) - 1, int(p * len(v)))]
        L.append(f"- {kind}: 최소 {fmt_pct(v[0])}, 1사분위 {fmt_pct(q(.25))}, 중앙 {fmt_pct(q(.5))}, 3사분위 {fmt_pct(q(.75))}, 최대 {fmt_pct(v[-1])}")
    L.append(f"# 실행 시간 {time.time() - t0:.0f}초")
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as f:
        f.write("\n".join(L) + "\n")
    print("\n".join(L))
