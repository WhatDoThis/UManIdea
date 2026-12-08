# -*- coding: utf-8 -*-
"""sim_engine 규칙 구현 검사 (테스트 먼저 작성). 표준 라이브러리 unittest 만 사용.

실행: python docs/80_gameplay/tools/sim_test.py
기준: docs/10_idea/03_recommended-concept.md 3.1 (상태 전이, 실패 판정식, 등급, 불일치 기호,
갈린 지점 예시 3건), 4장 (6x6 예시 판), docs/10_idea/tools/experiment_boards_output.txt (고정 판 26개)
"""
import itertools
import sys
import unittest

sys.dont_write_bytecode = True
sys.stdout.reconfigure(encoding="utf-8")

import sim_engine as E

ROWS6 = [". . G . . .", "O G G G . .", "O R G B B .",
         "O Y Y B . .", ". . P P P .", ". . . P . ."]
N6, T6 = E.parse(ROWS6)
RIGHT = [("O", (2, 0)), ("R", (2, 2)), ("Y", (3, 2)), ("P", (4, 3)), ("B", (2, 3)), ("G", (1, 2))]
WRONG_POS = [("O", (2, 0)), ("R", (2, 1)), ("Y", (3, 2)), ("P", (4, 3)), ("B", (2, 3)), ("G", (1, 2))]
WRONG_ORD = [("O", (2, 0)), ("R", (2, 2)), ("Y", (3, 2)), ("B", (2, 3)), ("P", (4, 3)), ("G", (1, 2))]
FREE_ORD = [("P", (4, 3)), ("O", (2, 0)), ("R", (2, 2)), ("Y", (3, 2)), ("B", (2, 3)), ("G", (1, 2))]


def play(game, seq):
    for c, p in seq:
        game.drop(c, p)
    return game


class Example6x6(unittest.TestCase):
    def test_01_정답_순서가_목표판을_만든다(self):
        self.assertEqual(E.paint(N6, RIGHT), T6)

    def test_02_전수_탐색_유일(self):
        self.assertEqual(E.solve_all(N6, T6, limit=10), (1, 1))

    def test_03_R_후보_5_3_2_1(self):
        s = E.shape_cands(N6, T6, "R")
        b = [p for p in s if E.blank_ok(N6, T6, p)]
        self.assertEqual((len(s), len(b), len(E.level_a(N6, T6)["R"]), len(E.level_b(N6, T6)["R"])),
                         (5, 3, 2, 1))

    def test_04_순서_추론_필요_색_1개(self):
        self.assertEqual(sum(len(v) > 1 for v in E.level_a(N6, T6).values()), 1)

    def test_05_풀이_추적이_level_b_와_같은_결과(self):
        tr = E.solve_trace(N6, T6)
        self.assertEqual(tr["final"], E.level_b(N6, T6))
        self.assertEqual(tr["need"], 1)
        self.assertEqual(tr["elim"]["순서(직접 모순)"] + tr["elim"]["순서(추이 모순)"], 1)


class Diverge(unittest.TestCase):
    def test_10_정답이면_갈린_지점_없음(self):
        self.assertEqual(E.diverge(N6, T6, RIGHT), (None, None, {}))

    def test_11_위치_오류_2번째_R(self):
        i, c, m = E.diverge(N6, T6, WRONG_POS)
        self.assertEqual((i, c, m), (2, "R", {(2, 0): "△"}))

    def test_12_순서_오류_5번째_P(self):
        i, c, m = E.diverge(N6, T6, WRONG_ORD)
        self.assertEqual((i, c, m), (5, "P", {(3, 3): "△"}))

    def test_13_순서_오류_4번째_Y(self):
        i, c, m = E.diverge(N6, T6, FREE_ORD)
        self.assertEqual((i, c, m), (4, "Y", {(4, 2): "△"}))

    def test_14_대안_정의_두_방울_중_먼저_것(self):
        self.assertEqual(E.diverge_alt(N6, T6, WRONG_ORD)[:2], (4, "B"))   # 03 3.1: 둘째 행은 4번째 B
        self.assertEqual(E.diverge_alt(N6, T6, WRONG_POS)[:2], (1, "O"))   # 03 3.1: 첫째 행은 1번째 O

    def test_15_기호_3종(self):
        n, t = E.parse(["R R .", "R . .", ". . ."])          # 목표: R(1,1)
        mine = E.paint(n, [("R", (0, 1))])                   # 내 판: R(1,2)
        m = E.marks(n, mine, t)
        self.assertEqual(m[(0, 2)], "×")                     # 색 있음 / 빈칸
        self.assertEqual(m[(1, 0)], "○")                     # 빈칸 / 색 있음
        self.assertEqual(m[(1, 1)], "×")
        n2, t2 = E.parse(["R B .", "B B B", ". B ."])
        m2 = E.marks(n2, E.paint(n2, [("B", (1, 1)), ("R", (0, 0))]), t2)
        self.assertEqual(m2[(0, 1)], "△")                    # 색 있음 / 다른 색
        self.assertEqual(m2[(1, 0)], "△")


class Rules(unittest.TestCase):
    def test_20_낙하는_무료이고_K개에서_자동_판정_성공(self):
        g = play(E.Game(N6, T6, 2), RIGHT)
        self.assertEqual((g.state, g.s, g.u, g.grade(), g.judgments), ("성공", 2, 0, 1, 1))

    def test_21_K개_전에는_판정하지_않는다(self):
        g = play(E.Game(N6, T6, 2), WRONG_POS[:5])
        self.assertEqual((g.state, g.judgments), ("진행", 0))

    def test_22_불일치이고_여분이_있으면_불일치_표시(self):
        g = play(E.Game(N6, T6, 2), WRONG_POS)
        self.assertEqual(g.state, "불일치")
        self.assertEqual(g.allowed(), ["되감기", "포기"])
        self.assertEqual(g.feedback()[0], 2)

    def test_23_되감기는_고른_방울과_그_뒤를_모두_돌려주고_여분_1_감소(self):
        g = play(E.Game(N6, T6, 2), WRONG_POS)
        g.rewind(1)                                          # 2번째 방울(R)
        self.assertEqual((g.state, g.s, g.u, len(g.seq)), ("진행", 1, 1, 1))
        play(g, RIGHT[1:])
        self.assertEqual((g.state, g.grade()), ("성공", 2))

    def test_24_여분_0_에서_불일치면_실패(self):
        g = play(E.Game(N6, T6, 1), WRONG_POS)
        g.rewind(1)
        self.assertEqual((g.state, g.s), ("진행", 0))
        self.assertNotIn("되감기", g.allowed())              # 진행(여분 없음): 낙하 / 포기
        with self.assertRaises(E.RuleError):
            g.rewind(0)
        play(g, WRONG_POS[1:])
        self.assertEqual(g.state, "실패")
        self.assertEqual(g.allowed(), [])

    def test_25_S_0_이면_첫_불일치가_실패(self):
        self.assertEqual(play(E.Game(N6, T6, 0), WRONG_ORD).state, "실패")

    def test_26_판정_전에도_되감을_수_있고_비용은_같다(self):
        g = play(E.Game(N6, T6, 3), WRONG_POS[:3])
        g.rewind(1)
        self.assertEqual((g.s, len(g.seq), g.judgments), (2, 1, 0))

    def test_27_등급_u_0_1_2이상(self):
        g = E.Game(N6, T6, 3)
        for _ in range(3):
            play(g, WRONG_ORD[len(g.seq):])
            g.rewind(3)
        play(g, RIGHT[3:])
        self.assertEqual((g.state, g.u, g.grade()), ("성공", 3, 3))

    def test_28_무제한이면_실패_없음_등급_없음(self):
        g = E.Game(N6, T6, None)
        for _ in range(10):
            play(g, WRONG_ORD[len(g.seq):])
            self.assertEqual(g.state, "불일치")
            g.rewind(0)
        play(g, RIGHT)
        self.assertEqual((g.state, g.u, g.grade()), ("성공", 10, None))

    def test_29_포기는_실패(self):
        g = E.Game(N6, T6, 2)
        g.give_up()
        self.assertEqual(g.state, "실패")

    def test_30_한_칸에_방울_1개_색당_1개(self):
        g = E.Game(N6, T6, 2)
        g.drop("O", (2, 0))
        with self.assertRaises(E.RuleError):
            g.drop("R", (2, 0))
        with self.assertRaises(E.RuleError):
            g.drop("O", (0, 0))

    def test_31_막힘_없음_종료가_아닌_상태에_허용_행동_1개_이상(self):
        # S 0~2, 낙하 열 2종(정답/오답)과 되감기를 섞은 짧은 경로 전수
        for S in (0, 1, 2):
            for script in itertools.product("RWB", repeat=4):
                g = E.Game(N6, T6, S)
                for a in script:
                    if g.state in ("성공", "실패"):
                        break
                    self.assertTrue(g.allowed())
                    if a == "B" and "되감기" in g.allowed():
                        g.rewind(len(g.seq) // 2)
                    elif g.state == "진행":
                        src = RIGHT if a == "R" else WRONG_ORD
                        used = {c for c, _ in g.seq}
                        play(g, [x for x in src if x[0] not in used])
                    elif "되감기" in g.allowed():
                        g.rewind(0)
                if g.state not in ("성공", "실패"):
                    self.assertTrue(g.allowed())


class FixedBoards(unittest.TestCase):
    def test_40_고정_판_26개_파싱과_정답_재현(self):
        boards = E.load_fixed()
        self.assertEqual(len(boards), 26)
        cnt = {}
        for b in boards:
            cnt[b["group"]] = cnt.get(b["group"], 0) + 1
            self.assertEqual(E.paint(b["n"], b["ans"]), b["target"], b["id"])
        self.assertEqual(cnt, {"E1가-월화": 1, "E1가-수목": 1, "E1나-금": 5, "E8-금": 2, "E9-덧칠": 1,
                               "E7b-바탕": 9, "E10-색당1개": 1, "E12-토": 3, "E12-일": 3})

    def test_41_고정_판_26개_위치_유일과_깊이1_귀류_풀이(self):
        for b in E.load_fixed():
            self.assertEqual(E.solve_all(b["n"], b["target"], limit=2)[0], 1, b["id"])
            self.assertTrue(all(len(v) == 1 for v in E.level_b(b["n"], b["target"]).values()), b["id"])
            self.assertEqual(sum(len(v) > 1 for v in E.level_a(b["n"], b["target"]).values()),
                             b["need"], b["id"])

    def test_42_정답_순서로_놓으면_전_판_1등급_성공(self):
        for b in E.load_fixed():
            g = play(E.Game(b["n"], b["target"], 1), b["ans"])
            self.assertEqual((g.state, g.grade()), ("성공", 1), b["id"])


class Bots(unittest.TestCase):
    """봇 5종이 규칙 엔진 위에서 허용 행동만 하는지 (RuleError 가 나면 실패)"""

    def test_50_봇_5종_전_고정_판_규칙_준수(self):
        import random
        import sim_bots as B
        rng = random.Random(1)
        for b in E.load_fixed():
            for kind in B.BOTS:
                for S in (0, 1, 2, None):
                    st, u, j = B.play_one(kind, b["n"], b["target"], S, rng)
                    self.assertIn(st, ("성공", "실패", "미완"))
                    if S is not None:
                        self.assertLessEqual(j, S + 1)          # 판정은 최대 S+1 번

    def test_51_갈린_지점_봇은_그_방울을_되감는다(self):
        import random
        import sim_bots as B
        for cls, want in ((B.DivergeBot, 4), (B.DivergeAltBot, 3)):   # 5번째 P / 대안 4번째 B
            bot = cls(N6, T6, random.Random(0))
            bot.start()
            g = E.Game(N6, T6, 3)
            bot.order = [c for c, _ in WRONG_ORD]
            bot.pos = dict(WRONG_ORD)
            play(g, WRONG_ORD)
            self.assertEqual(bot.on_mismatch(g), want)

    def test_52_갈린_지점_봇이_순서_오류를_고친다(self):
        import random
        import sim_bots as B
        bot = B.DivergeAltBot(N6, T6, random.Random(0))
        bot.start()
        bot.order, bot.pos = [c for c, _ in WRONG_ORD], dict(WRONG_ORD)
        bot.plan = list(WRONG_ORD)
        g = play(E.Game(N6, T6, 3), WRONG_ORD)
        g.rewind(bot.on_mismatch(g))
        while g.state == "진행":
            g.drop(*bot.next_drop(g))
        self.assertEqual(g.state, "성공")                      # B 를 P 뒤로 → 정답


class MadeBoards(unittest.TestCase):
    """8팀 제작 판 (연습 2, E10 2방울)과 E9 혼합 판의 풀이 가능·유일"""

    def test_60_연습_판_2개_유일_풀이(self):
        import sim_sheets as SS
        for n, seq in (SS.PRACTICE1, SS.PRACTICE2):
            g = E.paint(n, seq)
            self.assertEqual(E.solve_all(n, g, limit=5), (1, 1))
            self.assertTrue(all(len(v) == 1 for v in E.level_b(n, g).values()))

    def test_61_연습_2_반대_순서면_겹친_칸_삼각(self):
        import sim_sheets as SS
        n, seq = SS.PRACTICE2
        g = E.paint(n, seq)
        i, c, m = E.diverge(n, g, list(reversed(seq)))
        self.assertEqual(set(m.values()), {"△"})

    def test_62_E10_2방울_판_유일(self):
        import sim_sheets as SS
        n, seq = SS.E10_TWO
        sols, total = SS.solve_multi(n, E.paint(n, seq))
        self.assertEqual((len(sols), total), (1, 1))

    def test_63_E9_혼합_판_유일(self):
        import sim_sheets as SS
        n, g = E.parse(SS.E9_MIX_ROWS)
        self.assertEqual(len(SS.solve_mix(n, g, ("R", "B", "Y"))), 1)

    def test_70_안개_판_정답이면_성공_오답이면_기호는_공개_칸만(self):
        import re
        import sim_fog as F
        bs = F.load()
        self.assertEqual(sum(b["set"] for b in bs), 9)
        for b in bs:
            ans = [(c, (int(r) - 1, int(k) - 1)) for c, r, k in re.findall(r"([A-Z])\((\d),(\d)\)", F.raw()[b["i"]]["answer"])]
            self.assertEqual(E.paint(b["n"], ans), b["full"])
            g = F.FogGame(b["n"], b["full"], 2, b["fog"])
            play(g, ans)
            self.assertEqual(g.state, "성공")
            g = F.FogGame(b["n"], b["full"], 2, b["fog"])
            play(g, list(reversed(ans)))
            if g.state == "불일치":
                i, c, m = g.feedback()
                self.assertTrue(m and not (set(m) & b["fog"]))

    def test_71_안개_라_후보에_정답_칸_포함(self):
        import re
        import sim_fog as F
        raw = F.raw()
        for b in F.load():
            ans = {c: (int(r) - 1, int(k) - 1) for c, r, k in re.findall(r"([A-Z])\((\d),(\d)\)", raw[b["i"]]["answer"])}
            cand = F.fog_level_a(b["n"], b["vis"], b["fog"], b["cols"])
            for c, p in ans.items():
                self.assertIn(p, cand[c])


if __name__ == "__main__":
    unittest.main(verbosity=2)
