# -*- coding: utf-8 -*-
"""풀이기·생성기 테스트 (8팀 팀원 4). 표준 라이브러리 unittest 만 사용.
실행: python docs/80_gameplay/tools/gen_test.py   (출력 보존: tools/output/gen_test.txt)

대조 기준(읽기 전용): docs/10_idea/tools/board_check.py, board_check_output.txt, experiment_boards_output.txt
- 1팀 모듈은 바이트코드 파일을 만들지 않도록 sys.dont_write_bytecode 를 켠 뒤 import (1팀 폴더 무수정)
"""
import os
import random
import sys
import unittest

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
IDEA = os.path.join(ROOT, "docs", "10_idea", "tools")
sys.path.insert(0, HERE)
sys.path.insert(1, IDEA)

import board_check as BC  # noqa: E402  1팀 원본 (대조용)
import gen_core as G  # noqa: E402

EX6 = [". . G . . .", "O G G G . .", "O R G B B .", "O Y Y B . .", ". . P P P .", ". . . P . ."]
EX5 = [". R B . .", "R B Y B .", ". Y Y Y .", ". . Y . .", ". . . . ."]
FIXED = os.path.join(IDEA, "experiment_boards_output.txt")


def to_bc(n, g):
    """gen_core 판 -> 1팀 board_check 판({(r,c): 색 글자})"""
    return {(q // n, q % n): G.COLS[v] for q, v in enumerate(g) if v >= 0}


class Example(unittest.TestCase):
    def test_ex6_unique_and_R_stages(self):
        n, g = G.parse_rows(EX6)
        self.assertEqual(G.count_positions(n, g, 6, 5), 1)
        r = G.solve_noguess(n, g, 6)
        R = G.COLS.index("R")
        stages = [len(x[R]) for x in (r["cand_shape"], r["cand_blank"], r["cand_a"], r["cand"])]
        self.assertEqual(stages, [5, 3, 2, 1])          # 모양 5 -> 빈칸 3 -> 점유 2 -> 순서 1
        self.assertTrue(r["solved"])
        self.assertEqual(r["need"], 1)
        ans = G.parse_seq(n, "O(3,1) -> R(3,3) -> Y(4,3) -> P(5,4) -> B(3,4) -> G(2,3)")
        self.assertEqual(G.paint(n, ans), g)
        self.assertEqual(G.depth(n, ans), 4)
        pos = [c[0] for c in r["cand"]]
        self.assertEqual(sorted(pos), sorted(p for _, p in ans))

    def test_ex5(self):
        n, g = G.parse_rows(EX5)
        k = len(set(v for v in g if v >= 0))
        self.assertEqual(k, 3)
        self.assertEqual(G.count_positions(n, g, k, 5), 1)
        self.assertEqual(G.solve_noguess(n, g, k)["need"], 0)


class Fixed26(unittest.TestCase):
    def test_fixed26_matches_team1(self):
        boards = G.load_fixed26(FIXED)
        self.assertEqual(len(boards), 26)
        for b in boards:
            n, k, g = b["n"], b["k"], b["g"]
            with self.subTest(board=b["name"]):
                self.assertEqual(G.paint(n, b["seq"]), g)
                self.assertEqual(G.count_positions(n, g, k, 2), 1)
                r = G.solve_noguess(n, g, k)
                self.assertEqual(r["need"], b["need"])
                self.assertEqual(G.depth(n, b["seq"]), b["depth"])
                self.assertEqual(sum(v >= 0 for v in g), b["covered"])
                self.assertTrue(r["solved"])
                # 1팀 구현과도 직접 대조
                bg = to_bc(n, g)
                self.assertEqual(BC.solve_all(n, bg, limit=2)[0], 1)
                self.assertEqual(sum(len(v) > 1 for v in BC.level_a(n, bg).values()), b["need"])


class CrossCheckRandom(unittest.TestCase):
    def test_random_vs_team1(self):
        """사양 6종 x 250판: 위치 유일 여부, 순서 추론 필요 색 수, 깊이 1 귀류 풀림이 1팀 구현과 일치"""
        rng = random.Random(777)
        checked = 0
        for n, k in ((4, 5), (4, 6), (5, 5), (5, 6), (6, 6), (3, 4)):
            for _ in range(250):
                seq = G.random_seq(n, k, rng)
                g = G.paint(n, seq)
                if len(set(v for v in g if v >= 0)) < k:
                    continue
                bg = to_bc(n, g)
                u1 = BC.solve_all(n, bg, limit=2)[0] == 1
                u2 = G.count_positions(n, g, k, 2) == 1
                self.assertEqual(u1, u2, (n, k, seq))
                if u1:
                    r = G.solve_noguess(n, g, k)
                    self.assertEqual(r["need"], sum(len(v) > 1 for v in BC.level_a(n, bg).values()))
                    self.assertEqual(r["solved"], all(len(v) == 1 for v in BC.level_b(n, bg).values()))
                checked += 1
        self.assertGreater(checked, 1000)

    def test_replicate_survey_seed(self):
        """1팀 board_check.py survey(시드 20261204, 7사양 x 6,000판)의 위치 유일 수·분포를 그대로 재현"""
        expect = {(7, 6): (5184, {0: 5149, 1: 35}), (6, 6): (4297, {0: 4191, 1: 102, 2: 4}),
                  (6, 5): (5189, {0: 5138, 1: 50, 2: 1}), (5, 4): (5172, {0: 5126, 1: 46}),
                  (5, 5): (3940, {0: 3837, 1: 99, 2: 3, 3: 1}), (5, 6): (2314, {0: 2112, 1: 191, 2: 11}),
                  (4, 5): (1092, {0: 879, 1: 189, 2: 22, 3: 2})}
        rng = random.Random(20261204)
        for n, k in ((7, 6), (6, 6), (6, 5), (5, 4), (5, 5), (5, 6), (4, 5)):
            uniq, hist = 0, {}
            for _ in range(6000):
                b = G.check_board(n, k, G.random_seq(n, k, rng))
                if b and b["unique"]:
                    uniq += 1
                    hist[b["need"]] = hist.get(b["need"], 0) + 1
                    self.assertTrue(b["solved"])
            self.assertEqual((uniq, hist), expect[(n, k)], (n, k))


class Rejects(unittest.TestCase):
    def test_non_unique_rejected(self):
        # 서로 닿지 않는 두 십자가 같은 색으로 보이는 판은 만들 수 없으므로, 대칭으로 위치가 2개인 판을 씀:
        # 3x3 에서 R 이 가운데, B 가 (1,1)... 대신 전수 탐색이 2개 이상을 돌려주는 무작위 판을 찾아 확인
        rng = random.Random(5)
        found = 0
        while found < 20:
            n, k = 4, 6
            seq = G.random_seq(n, k, rng)
            g = G.paint(n, seq)
            if len(set(v for v in g if v >= 0)) < k:
                continue
            if G.count_positions(n, g, k, 2) == 2:
                found += 1
                self.assertFalse(G.solve_noguess(n, g, k)["solved"])

    def test_depth2_board_rejected(self):
        """깊이 2 이상이 필요한 판: 무추측 불통과 + 가정 후 전파(solve_depth2)로는 풀림.
        안개 없는 판에서는 미발견(gen_depth2.txt). 안개 판에서 찾은 사례를 고정 판으로 씀(gen_depth2.py 출력)."""
        path = os.path.join(HERE, "output", "gen_depth2_case.txt")
        if not os.path.exists(path):
            self.skipTest("깊이 2 사례 미발견")
        with open(path, encoding="utf-8") as f:
            rows = [ln.strip() for ln in f if ln.strip() and not ln.startswith("#")]
        n, h = G.parse_rows(rows)
        k = 6
        self.assertFalse(G.solve_noguess(n, h, k)["solved"])
        self.assertTrue(G.solve_depth2(n, h, k))
        boards, _, capped = G.fog_full_boards(n, h, k, 2)
        self.assertEqual(len(boards), 1)
        self.assertFalse(capped)


class Fog(unittest.TestCase):
    def test_fog_ok_and_bad(self):
        n, g = G.parse_rows(EX6)
        ok = G.fog_check(n, g, 6, [0, 1])            # 빈칸 2개 가림: 여전히 유일 + 무추측
        self.assertTrue(ok["ok"])
        bad = G.fog_check(n, g, 6, [13, 14, 20])     # R 이 보이는 유일 칸 등을 가림
        self.assertFalse(bad["ok"])

    def test_fog_matches_bruteforce(self):
        """안개 판의 '전체 결과판 유일' 판정을 순수 전수(모든 칸 조합 x 모든 순서)와 대조. 3x3·3, 40개 마스크"""
        import itertools
        rng = random.Random(11)
        n, k = 3, 3
        done = 0
        while done < 40:
            seq = G.random_seq(n, k, rng)
            g = G.paint(n, seq)
            if len(set(v for v in g if v >= 0)) < k or G.count_positions(n, g, k, 2) != 1:
                continue
            cells = rng.sample(range(n * n), rng.randint(1, 4))
            h = G.apply_mask(g, cells)
            fulls = set()
            for combo in itertools.permutations(range(n * n), k):
                for perm in itertools.permutations(range(k)):
                    r = G.paint(n, [(x, combo[x]) for x in perm])
                    if all(h[q] == G.FOG or h[q] == r[q] for q in range(n * n)):
                        fulls.add(tuple(r))
            boards, _, _ = G.fog_full_boards(n, h, k, 99)
            self.assertEqual(boards, fulls)
            done += 1


class Shapes(unittest.TestCase):
    def test_other_shapes_vs_bruteforce(self):
        """십자 외 모양(cross2, block3)에서 위치 유일 판정을 순수 전수(칸 순열 x 순서)와 대조. 4x4·3, 모양당 40판"""
        import itertools
        for shape in ("cross2", "block3"):
            rng = random.Random(13)
            n, k = 4, 3
            for _ in range(40):
                seq = G.random_seq(n, k, rng)
                g = G.paint(n, seq, shape)
                if len(set(v for v in g if v >= 0)) < k:
                    continue
                pos = set()
                for combo in itertools.permutations(range(n * n), k):
                    for perm in itertools.permutations(range(k)):
                        if G.paint(n, [(x, combo[x]) for x in perm], shape) == g:
                            pos.add(combo)
                            break
                self.assertEqual(min(len(pos), 2), G.count_positions(n, g, k, 2, shape), (shape, seq))
                if len(pos) == 1:
                    r = G.solve_noguess(n, g, k, shape)
                    if r["solved"]:
                        self.assertEqual(tuple(c[0] for c in r["cand"]), next(iter(pos)))


class BundleCheck(unittest.TestCase):
    """boards/ 의 판 묶음 전수 재판정: 정답 재현, 위치 유일, 무추측 통과, 사양 조건, 덮인 비율 85% 이하, 동형 중복 0"""
    def test_bundles(self):
        import json
        sys.path.insert(0, HERE)
        import gen_boards as GB
        bdir = os.path.join(HERE, "..", "boards")
        files = ["daily_2027.json", "daily_2028.json", "campaign_v1.json"]
        if not all(os.path.exists(os.path.join(bdir, f)) for f in files):
            self.skipTest("묶음 없음: gen_boards.py 먼저 실행")
        seen = set()
        total = 0
        for fn in files:
            with open(os.path.join(bdir, fn), encoding="utf-8") as f:
                data = json.load(f)
            for b in data["boards"]:
                n, k = b["n"], b["k"]
                g = [G.BLANK if ch == "." else G.COLS.index(ch) for ch in b["target"]]
                seq = [(G.COLS.index(t[0]), (int(t[1]) - 1) * n + int(t[2]) - 1) for t in b["answer"].split()]
                with self.subTest(board=b["id"]):
                    self.assertEqual(G.paint(n, seq), g)
                    self.assertEqual(G.count_positions(n, g, k, 2), 1)
                    r = G.solve_noguess(n, g, k)
                    self.assertTrue(r["solved"])
                    self.assertEqual(r["need"], b["m"]["need"])
                    self.assertLessEqual(sum(v >= 0 for v in g) / (n * n), 0.85)
                    if "spec" in b:
                        m = G.metrics(n, g, k, seq, res=r)
                        self.assertTrue(GB.DAILY[b["spec"]][3](m))
                    key = GB.canon(n, g)
                    if k > 1:
                        self.assertNotIn(key, seen)
                    seen.add(key)
                total += 1
            if data["kind"] == "daily":
                ys = data["boards"]
                self.assertEqual(len(ys), 366 if data["year"] % 4 == 0 else 365)   # 2028 은 윤년
                self.assertEqual(sum(1 for a, c in zip(ys, ys[1:]) if a["m"]["prof"] == c["m"]["prof"]), 0)
        self.assertEqual(total, 365 + 366 + 60)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    unittest.main(verbosity=2)
