# -*- coding: utf-8 -*-
"""덧칠 순서 플레이 규칙 엔진 (Python, 표준 라이브러리만). 모의 플레이·풀이 통계·시험지 생성의 공통 모듈.

기준: docs/10_idea/03_recommended-concept.md 3.1 (상태 전이, 실패 판정식, 등급, 불일치 기호, 갈린 지점)
출처: paint·solve_all·level_a·level_b·shape_cands·blank_ok·cross·closure·depth·parse 는
      docs/10_idea/tools/board_check.py (1팀, 읽기 전용) 를 수정 없이 import 해서 그대로 씀.
      diverge 의 책임 방울 정의는 docs/10_idea/tools/experiment_boards.py 의 diverge 와 같은 식(기호만 × ○ △ 로 표기).
검사: python docs/80_gameplay/tools/sim_test.py
"""
import itertools
import os
import re
import sys

sys.dont_write_bytecode = True
_HERE = os.path.dirname(os.path.abspath(__file__))
_IDEA_TOOLS = os.path.normpath(os.path.join(_HERE, "..", "..", "10_idea", "tools"))
if _IDEA_TOOLS not in sys.path:
    sys.path.insert(0, _IDEA_TOOLS)

from board_check import (blank_ok, closure, cross, depth, level_a, level_b,  # noqa: E402
                         paint, parse, shape_cands, solve_all)

FIXED_FILE = os.path.join(_IDEA_TOOLS, "experiment_boards_output.txt")
COLS = "RBYGPO"
COLOR_NAME = {"R": "빨강", "B": "파랑", "Y": "노랑", "G": "초록", "P": "보라", "O": "주황"}
X_MARK, O_MARK, D_MARK = "×", "○", "△"


class RuleError(Exception):
    """허용되지 않은 행동"""


# ---------------------------------------------------------------- 불일치 기호·갈린 지점
def marks(n, mine, target):
    """칸 비교 3경우 → 기호 (03 3.1 대응표). 반환: {칸: 기호}"""
    out = {}
    for q in itertools.product(range(n), repeat=2):
        a, b = mine.get(q), target.get(q)
        if a == b:
            continue
        out[q] = X_MARK if b is None else (O_MARK if a is None else D_MARK)
    return out


def responsible(n, target, seq, alt=False):
    """다른 칸마다 책임 방울(색). 기본 정의: 내 판 그 칸에 보이는 색(빈칸이면 목표판 색).
    대안 정의(alt): 그 칸의 내 판 색·목표판 색 두 방울 중 먼저 떨어뜨린 것."""
    mine = paint(n, seq)
    order = {c: i for i, (c, _) in enumerate(seq)}
    out = {}
    for q in marks(n, mine, target):
        a, b = mine.get(q), target.get(q)
        if a is None:
            out[q] = b
        elif b is None or not alt:
            out[q] = a
        else:
            out[q] = min((a, b), key=lambda x: order.get(x, 99))
    return out


def _diverge(n, target, seq, alt):
    mine = paint(n, seq)
    m = marks(n, mine, target)
    if not m:
        return None, None, {}
    order = {c: i + 1 for i, (c, _) in enumerate(seq)}
    resp = set(responsible(n, target, seq, alt).values())
    c = min(resp, key=lambda x: order[x])
    return order[c], c, m


def diverge(n, target, seq):
    """갈린 지점(03 3.1 기본 정의). 반환: (순번 1부터 또는 None, 색, {칸: 기호})"""
    return _diverge(n, target, seq, False)


def diverge_alt(n, target, seq):
    """갈린 지점 대안 정의: '두 방울 중 먼저 것' (03 3.1 검토한 대안, 8팀 질문 13)"""
    return _diverge(n, target, seq, True)


# ---------------------------------------------------------------- 한 판의 상태 기계
class Game:
    """상태: 진행 / 불일치 / 성공 / 실패. S=None 은 여분 무제한(연습·E1 조건)."""

    def __init__(self, n, target, S):
        self.n, self.target, self.S = n, target, S
        self.colors = sorted(set(target.values()))
        self.K = len(self.colors)
        self.seq = []
        self.s = S
        self.u = 0                      # 쓴 여분(되감기 횟수)
        self.judgments = 0
        self.state = "진행"

    def _can_rewind(self):
        return bool(self.seq) and (self.s is None or self.s >= 1)

    def allowed(self):
        if self.state == "진행":
            return ["낙하"] + (["되감기"] if self._can_rewind() else []) + ["포기"]
        if self.state == "불일치":
            return ["되감기", "포기"]
        return []

    def drop(self, color, cell):
        if self.state != "진행":
            raise RuleError("낙하 불가 상태: " + self.state)
        if color not in self.colors or any(c == color for c, _ in self.seq):
            raise RuleError("색당 방울 1개")
        r, c = cell
        if not (0 <= r < self.n and 0 <= c < self.n) or any(p == cell for _, p in self.seq):
            raise RuleError("한 칸에 방울 1개")
        self.seq.append((color, cell))
        if len(self.seq) == self.K:     # n = K 가 된 순간에만 자동 판정
            self.judgments += 1
            if paint(self.n, self.seq) == self.target:
                self.state = "성공"
            elif self.s is None or self.s >= 1:
                self.state = "불일치"
            else:
                self.state = "실패"     # 실패 ⇔ n = K, 불일치, s = 0

    def rewind(self, idx):
        """idx(0부터)번째 방울과 그 뒤 방울을 모두 칩으로 돌려줌. 여분 1."""
        if self.state not in ("진행", "불일치") or not self._can_rewind():
            raise RuleError("되감기 불가")
        if not 0 <= idx < len(self.seq):
            raise RuleError("없는 방울")
        del self.seq[idx:]
        if self.s is not None:
            self.s -= 1
        self.u += 1
        self.state = "진행"

    def give_up(self):
        if self.state in ("성공", "실패"):
            raise RuleError("이미 종료")
        self.state = "실패"

    def grade(self):
        if self.state != "성공" or self.S is None:
            return None
        return 1 if self.u == 0 else (2 if self.u == 1 else 3)

    def feedback(self):
        """판정 뒤(불일치·실패)에만: (갈린 지점 순번, 색, {칸: 기호})"""
        if len(self.seq) != self.K or self.state == "성공":
            return None
        return diverge(self.n, self.target, self.seq)


# ---------------------------------------------------------------- 풀이 추적 (규칙별 적용 횟수)
ELIM_KEYS = ("빈칸", "점유", "순서(칠 불가)", "순서(직접 모순)", "순서(추이 모순)")


def solve_trace(n, g):
    """level_a → level_b 와 같은 절차를 밟으며 규칙별 소거 횟수를 셈.
    소거 1회 = 모양 후보에서 칸 1개를 지움. 순서 소거는 전부 깊이 1 귀류(후보 1개 가정 → 모순).
    반환 dict: shape(색별 모양 후보 수), elim(규칙별 소거 수), need(순서 추론 필요 색 수),
               steps[(색, 칸, 규칙)], rounds(순서 단계 반복 수), chain(순서 소거별 모순 사슬 길이), final"""
    cols = sorted(set(g.values()))
    elim = {k: 0 for k in ELIM_KEYS}
    steps, chain = [], []
    shape = {c: shape_cands(n, g, c) for c in cols}
    cand = {}
    for c in cols:
        cand[c] = []
        for p in shape[c]:
            if blank_ok(n, g, p):
                cand[c].append(p)
            else:
                elim["빈칸"] += 1
                steps.append((c, p, "빈칸"))
    changed = True
    while changed:                                   # 점유 (level_a 와 같은 반복)
        changed = False
        fixed = {cand[c][0] for c in cols if len(cand[c]) == 1}
        for c in cols:
            if len(cand[c]) > 1:
                new = [p for p in cand[c] if p not in fixed]
                for p in cand[c]:
                    if p in fixed:
                        elim["점유"] += 1
                        steps.append((c, p, "점유"))
                if len(new) != len(cand[c]):
                    cand[c], changed = new, True
    need = sum(len(v) > 1 for v in cand.values())
    need_cols = {c: len(cand[c]) for c in cols if len(cand[c]) > 1}
    rounds = 0
    while True:                                      # 순서 (level_b 와 같은 반복)
        fixed = {c: cand[c][0] for c in cols if len(cand[c]) == 1}
        rel0 = set()
        for x, px in fixed.items():
            for q in cross(n, px):
                if g[q] != x:
                    rel0.add((x, g[q]))
            for z, pz in fixed.items():
                if z != x:
                    for q in cross(n, px):
                        if q in cross(n, pz) and g[q] == x:
                            rel0.add((z, x))
        rel = closure(rel0)
        changed = False
        for x in cols:
            if len(cand[x]) == 1:
                continue
            keep = []
            for p in cand[x]:
                if p in fixed.values():
                    elim["점유"] += 1
                    steps.append((x, p, "점유"))
                    continue
                req, bad = set(), False
                for q in cross(n, p):
                    v = g[q]
                    if v != x:
                        req.add((x, v))
                        if v in fixed and q not in cross(n, fixed[v]):
                            bad = True
                for z, pz in fixed.items():
                    for q in cross(n, p):
                        if q in cross(n, pz) and g[q] == x:
                            req.add((z, x))
                if bad:
                    kind = "순서(칠 불가)"
                    chain.append(0)
                elif any((b, a) in rel0 for a, b in req):
                    kind = "순서(직접 모순)"
                    chain.append(1)
                elif any((b, a) in rel for a, b in req):
                    kind = "순서(추이 모순)"
                    chain.append(min(_path_len(rel0, b, a) for a, b in req if (b, a) in rel))
                else:
                    keep.append(p)
                    continue
                elim[kind] += 1
                steps.append((x, p, kind))
            if len(keep) != len(cand[x]):
                cand[x], changed = keep, True
        if not changed:
            break
        rounds += 1
    return {"shape": {c: len(v) for c, v in shape.items()}, "elim": elim, "need": need,
            "need_cols": need_cols, "steps": steps, "rounds": rounds, "chain": chain, "final": cand}


def _path_len(rel0, a, b):
    """rel0 에서 a → b 로 가는 가장 짧은 사슬의 관계 수"""
    seen, front, d = {a}, {a}, 0
    while front:
        d += 1
        nxt = {y for x, y in rel0 if x in front} - seen
        if b in nxt:
            return d
        seen |= nxt
        front = nxt
    return 99


# ---------------------------------------------------------------- 정답 구조 (위치 유일 판 전용)
def solution_positions(n, g):
    """위치 유일 판의 색별 정답 칸. 유일하지 않으면 None."""
    cols = sorted(set(g.values()))
    cand = {c: [p for p in shape_cands(n, g, c) if blank_ok(n, g, p)] for c in cols}
    found = None
    for combo in itertools.product(*(cand[c] for c in cols)):
        if len(set(combo)) < len(cols):
            continue
        pos = dict(zip(cols, combo))
        cons = order_constraints(n, g, pos)
        if cons is not None and _acyclic(cols, cons):
            if found is not None:
                return None
            found = pos
    return found


def order_constraints(n, g, pos):
    """정답 위치가 pos 일 때 목표판을 만드는 순서의 필요충분 조건: {(먼저, 나중)}.
    각 칸에서 보이는 색의 방울이 그 칸에 닿는 방울 중 맨 나중. 닿는 방울이 없는 색칠 칸이 있으면 None."""
    cover = {}
    for c, p in pos.items():
        for q in cross(n, p):
            cover.setdefault(q, []).append(c)
    if set(cover) != set(g):
        return None
    cons = set()
    for q, cs in cover.items():
        if g[q] not in cs:
            return None
        cons |= {(a, g[q]) for a in cs if a != g[q]}
    return cons


def _acyclic(cols, cons):
    rel = closure(cons)
    return not any((a, a) in rel for a in cols)


def first_wrong(seq, pos, cons):
    """seq 의 앞에서부터 보아 '그 방울까지 놓은 상태가 정답으로 이어질 수 없게 되는' 첫 순번(1부터). 없으면 None."""
    seen = []
    for i, (c, p) in enumerate(seq, 1):
        if pos[c] != p or any(b in seen for a, b in cons if a == c):
            return i
        seen.append(c)
    return None


# ---------------------------------------------------------------- 1팀 고정 판 26개
_GROUPS = (("E1 가 묶음 (월·화", "E1가-월화"), ("E1 가 묶음 (수·목", "E1가-수목"), ("E1 나 묶음", "E1나-금"),
           ("E8", "E8-금"), ("E9", "E9-덧칠"), ("E7b", "E7b-바탕"), ("E10", "E10-색당1개"),
           ("E12 토", "E12-토"), ("E12 일", "E12-일"))


def load_fixed(path=FIXED_FILE):
    """experiment_boards_output.txt 를 읽어 판 목록을 돌려줌 (파일은 수정하지 않음)."""
    with open(path, encoding="utf-8") as f:
        lines = f.read().splitlines()
    out, group, n, i = [], None, 0, 0
    while i < len(lines):
        line = lines[i]
        if line.startswith("======"):
            name = line[6:].strip()
            group = next((g for key, g in _GROUPS if name.startswith(key)), None)
            m = re.search(r"(\d)x\d 방울", line)
            n = int(m.group(1)) if m else 0
        m = re.match(r"\s+판 #(\d+) \| 순서 추론 필요 색 (\d+) \| 최대 층 (\d+)", line)
        if m and group:
            rows = [x.strip() for x in lines[i + 1:i + 1 + n]]
            ans = [(c, (int(r) - 1, int(k) - 1))
                   for c, r, k in re.findall(r"([A-Z])\((\d),(\d)\)", lines[i + 1 + n])]
            _, target = parse(rows)
            out.append({"group": group, "id": f"{group}#{m.group(1)}", "no": int(m.group(1)), "n": n,
                        "rows": rows, "target": target, "ans": ans, "need": int(m.group(2)),
                        "depth": int(m.group(3))})
            i += n + 1
        i += 1
    return out


def show(n, g, indent="    "):
    return "\n".join(indent + " ".join(g.get((r, c), ".") for c in range(n)) for r in range(n))
