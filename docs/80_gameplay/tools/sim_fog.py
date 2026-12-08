# -*- coding: utf-8 -*-
"""E7b 안개 판 모의 플레이 (팀원 5). 표준 라이브러리만, 시드 고정.

실행: python docs/80_gameplay/tools/sim_fog.py [판당 시행 수=200]  → output/sim_fog.txt
판:   docs/80_gameplay/boards/fog_e7b.json (팀원 4 gen_fog.py 산출, 읽기만 함)
       본 표 = e7b_set=true 9판(10·20·30% 각 3판). 보조 = 27판 전부, 기준 = 같은 바탕 9판을 안개 없이
규칙: sim_engine.Game 그대로 (03_concept 3.1). 자동 판정은 가려진 칸 포함 전 칸 비교(03 3.1 93행)
       불일치 기호는 공개 칸에만 표시(03 3.1 95행) → FogGame.feedback 이 안개 칸 기호를 지움
봇:   sim_bots 의 나(기호 추종)·라(부분 추론)를 안개용으로 바꾼 것
       - 봇은 목표판의 공개 칸만 봄. 안개 칸 = 모름(색도 빈칸도 아님)
       - 나: 눈 대조 점수에서 안개 칸 0점(같은 색 +1, 공개 빈칸 −1)
       - 라: 모양 = 공개 칸의 그 색 칸을 모두 덮는 칸, 빈칸 = 십자에 공개 빈칸이 없는 칸, 점유 반복(board_check.level_a 와 같은 절차)
       - 두 봇 모두 안개 열기를 하지 않음(고정 규칙) → u = 되감기 횟수
봇은 사람이 아님. E7b 사람 실험(설명 불가 성공 + 실패, 문 1·2)을 대신하지 않음.
"""
import json
import os
import random
import sys
import time

sys.dont_write_bytecode = True
import sim_engine as E  # noqa: E402
import sim_bots as SBOT  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
BOARDS = os.path.normpath(os.path.join(HERE, "..", "boards", "fog_e7b.json"))
OUT = os.path.join(HERE, "output", "sim_fog.txt")
SEED = 20261206
S = 2
BOTS = ("나", "라")


def raw():
    with open(BOARDS, encoding="utf-8") as f:
        return json.load(f)["boards"]


def load():
    with open(BOARDS, encoding="utf-8") as f:
        d = json.load(f)
    out = []
    for i, b in enumerate(d["boards"]):
        n, full = E.parse(b["rows_full"])
        fog = set()
        for r, line in enumerate(b["rows_fog"]):
            for c, ch in enumerate(line.split()):
                if ch == "?":
                    fog.add((r, c))
        assert fog == {(x // n, x % n) for x in b["fog_cells"]}
        vis = {p: v for p, v in full.items() if p not in fog}
        out.append({"i": i, "base": b["base"].split("#")[-1], "ratio": b["ratio"], "set": b["e7b_set"],
                    "n": n, "full": full, "fog": fog, "vis": vis, "cols": sorted(set(full.values()))})
    return out


class FogGame(E.Game):
    def __init__(self, n, target, S, fog):
        super().__init__(n, target, S)
        self.fog = fog

    def feedback(self):
        fb = super().feedback()
        if fb is None:
            return None
        i, c, m = fb
        m = {q: v for q, v in m.items() if q not in self.fog}
        assert m, "공개 칸 기호 0 (유일 결과판이면 일어나지 않음)"
        return i, c, m


class FogMixin:
    """봇이 보는 목표판 = 공개 칸만. self.t = 공개 칸 색, self.fog = 안개 칸"""
    def setup(self, fog, cols):
        self.fog, self.cols = fog, cols


class FogSymbolBot(FogMixin, SBOT.SymbolBot):
    def ranks(self):
        out = {}
        for c in self.cols:
            sc = []
            for p in self.cells:
                s = 0
                for q in E.cross(self.n, p):
                    if q in self.fog:
                        continue
                    s += 1 if self.t.get(q) == c else (-1 if q not in self.t else 0)
                sc.append((-s, self.rng.random(), p))
            out[c] = [p for _, _, p in sorted(sc)]
        return out


def fog_level_a(n, vis, fog, cols):
    """board_check.level_a 와 같은 절차(모양·빈칸·점유)를 공개 칸 기준으로."""
    known = lambda q: q in vis or q in fog
    cand = {}
    for c in cols:
        seen = [p for p, v in vis.items() if v == c]
        lst = [p for p in E.itertools.product(range(n), repeat=2)
               if all(q in E.cross(n, p) for q in seen) and all(known(q) for q in E.cross(n, p))]
        cand[c] = lst or list(E.itertools.product(range(n), repeat=2))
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


class FogPartialBot(FogMixin, SBOT.SymbolBot):
    def ranks(self):
        a = fog_level_a(self.n, self.t, self.fog, self.cols)
        out = {}
        for c in self.cols:
            lst = a[c][:]
            self.rng.shuffle(lst)
            out[c] = lst
        return out


CLASSES = {"나": FogSymbolBot, "라": FogPartialBot}


def play(kind, b, rng, use_fog=True):
    fog = b["fog"] if use_fog else set()
    vis = b["vis"] if use_fog else b["full"]
    g = FogGame(b["n"], b["full"], S, fog)
    bot = CLASSES[kind](b["n"], vis, rng)
    bot.setup(fog, b["cols"])
    bot.start()
    while g.state not in ("성공", "실패"):
        if g.state == "진행":
            c, p = bot.next_drop(g)
            g.drop(c, p)
        else:
            g.rewind(bot.on_mismatch(g))
    return g.state, g.u


def summ(rec):
    k = len(rec)
    su = [u for st, u in rec if st == "성공"]
    return {"n": k, "succ": len(su) / k, "fail": 1 - len(su) / k,
            "u": (sum(su) / len(su)) if su else float("nan"),
            "g": tuple(sum(1 for u in su if f(u)) / k for f in (lambda u: u == 0, lambda u: u == 1, lambda u: u >= 2))}


def pct(x):
    return f"{x * 100:5.1f}%"


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    trials = int(sys.argv[1]) if len(sys.argv) > 1 else 200
    t0 = time.time()
    bs = load()
    res = {}   # (판 순번, 봇, 안개 여부) → 기록
    for b in bs:
        for kind in BOTS:
            rng = random.Random(SEED + b["i"] * 10 + (0 if kind == "나" else 1))
            res[(b["i"], kind, True)] = [play(kind, b, rng) for _ in range(trials)]
            if b["ratio"] == 0.1:   # 바탕 판마다 1번만: 안개 없는 기준
                rng0 = random.Random(SEED + 100000 + b["i"] * 10 + (0 if kind == "나" else 1))
                res[(b["i"], kind, False)] = [play(kind, b, rng0, use_fog=False) for _ in range(trials)]
    L = [f"# sim_fog.py 출력 (명령: python docs/80_gameplay/tools/sim_fog.py {trials})",
         f"# 판 docs/80_gameplay/boards/fog_e7b.json {len(bs)}판 (시험용 e7b_set {sum(b['set'] for b in bs)}판),"
         f" 봇 나·라, S = {S}, 판당 {trials}회, 시드 {SEED} + 판 순번x10 + 봇(나 0 / 라 1), 안개 열기 0회(고정)"]

    def block(title, groups):
        L.append("")
        L.append(title)
        L.append("| 묶음 | 봇 | 판 | 시행 | 성공 | 실패 | 평균 u(성공) | u0 | u1 | u2 |")
        for name, idx, fogf in groups:
            for kind in BOTS:
                rec = [r for i in idx for r in res[(i, kind, fogf)]]
                s = summ(rec)
                L.append(f"| {name} | {kind} | {len(idx)} | {s['n']} | {pct(s['succ'])} | {pct(s['fail'])} |"
                         f" {s['u']:.2f} | {pct(s['g'][0])} | {pct(s['g'][1])} | {pct(s['g'][2])} |")

    base_idx = [b["i"] for b in bs if b["ratio"] == 0.1]
    block("## 1. E7b 시험용 9판: 비율별 (S = 2)",
          [(f"{int(r * 100)}%", [b["i"] for b in bs if b["set"] and b["ratio"] == r], True) for r in (0.1, 0.2, 0.3)])
    set_bases = {b["base"] for b in bs if b["set"]}
    block("## 2. 기준: 같은 바탕 9판을 안개 없이 (S = 2)", [("0% (바탕 9판)", base_idx, False)])
    block("## 3. 보조: 27판 전부 비율별 (바탕 9판 x 10·20·30%, S = 2)",
          [(f"{int(r * 100)}% (9판)", [b["i"] for b in bs if b["ratio"] == r], True) for r in (0.1, 0.2, 0.3)])
    L.append("")
    L.append("## 4. 판별 성공률 (S = 2). * = E7b 시험용")
    L.append("| 바탕 | 0% 나 | 0% 라 | 10% 나 | 10% 라 | 20% 나 | 20% 라 | 30% 나 | 30% 라 |")
    for base in [b["base"] for b in bs if b["ratio"] == 0.1]:
        row = [f"#{base}"]
        i0 = [b["i"] for b in bs if b["base"] == base and b["ratio"] == 0.1][0]
        row += [pct(summ(res[(i0, k, False)])["succ"]) for k in BOTS]
        for r in (0.1, 0.2, 0.3):
            b = [x for x in bs if x["base"] == base and x["ratio"] == r][0]
            row += [pct(summ(res[(b["i"], k, True)])["succ"]) + ("*" if b["set"] else "") for k in BOTS]
        L.append("| " + " | ".join(row) + " |")
    L.append(f"# 실행 시간 {time.time() - t0:.0f}초")
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as f:
        f.write("\n".join(L) + "\n")
    print("\n".join(L))
