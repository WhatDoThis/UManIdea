# 1팀 팀장 (검수 1회차 Q5 반영): 안2 연쇄 번짐 6판의 '추론 없는 봇' 성공률 (표준 라이브러리만)
# 실행: PYTHONIOENCODING=utf-8 python docs/10_idea/fun-audit/members/tools/chain_bot.py > docs/10_idea/fun-audit/members/tools/output/chain_bot.txt
# 판 데이터·번짐 규칙 = m07_check_samples.js 와 같은 값 (samples/chain-bloom.html 사본)
import random
N = 6
SH = {'K': [(0,0),(-1,0),(1,0),(0,-1),(0,1)], 'R': [(0,0),(-1,0),(1,0),(0,-1),(0,1)],
      'B': [(0,0),(0,-1),(0,-2),(0,1),(0,2)], 'Y': [(0,0),(-1,0),(-2,0),(1,0),(2,0)],
      'G': [(0,0),(-1,-1),(-1,1),(1,-1),(1,1)]}
CHAIN = [
  [(2,2,'R'),(3,3,'R')], [(2,1,'R'),(2,3,'B'),(2,5,'B')], [(1,4,'R'),(3,0,'B'),(3,2,'Y'),(1,2,'B')],
  [(2,3,'R'),(2,5,'Y'),(0,5,'B'),(0,3,'R')], [(4,5,'R'),(4,3,'B'),(2,1,'R'),(4,1,'B')],
  [(4,2,'B'),(2,0,'Y'),(0,0,'G'),(2,4,'R'),(4,4,'B'),(4,0,'Y')]]
TRIES = 3
def sim(blobs, tr, tc):
    m = {(r, c): k for r, c, k in blobs}
    if (tr, tc) in m: return None
    burst = set(); q = [(tr, tc, 'K')]
    while q:
        nq = []
        for r, c, k in q:
            for dr, dc in SH[k]:
                p = (r+dr, c+dc)
                if p in m and p not in burst:
                    burst.add(p); nq.append((p[0], p[1], m[p]))
        q = nq
    return len(burst)
def first_hit(blobs, r, c):
    m = {(a, b) for a, b, _ in blobs}
    return sum((r+dr, c+dc) in m for dr, dc in SH['K'])
def bot_random(cells, win):  # 비복원 무작위 3회: 정확 확률
    n, w = len(cells), len(win); p_fail = 1.0
    for i in range(TRIES): p_fail *= (n - w - i) / (n - i)
    return 1 - p_fail
def bot_greedy(blobs, cells, win, runs=20000, seed=7):  # 첫 번짐이 닿는 알 수 최다 칸부터, 동점은 무작위
    rnd = random.Random(seed); ok = 0
    for _ in range(runs):
        order = sorted(cells, key=lambda x: (-first_hit(blobs, *x), rnd.random()))
        if any(x in win for x in order[:TRIES]): ok += 1
    return ok / runs
print("판 | 빈 칸 | 정답 칸 | 무작위 3회 | 닿기 최다 봇 3회")
sr = sg = 0
for i, L in enumerate(CHAIN, 1):
    cells = [(r, c) for r in range(N) for c in range(N) if sim(L, r, c) is not None]
    win = {x for x in cells if sim(L, *x) == len(L)}
    a, b = bot_random(cells, win), bot_greedy(L, cells, win)
    sr += a; sg += b
    print(f"{i} | {len(cells)} | {len(win)} | {a*100:.1f}% | {b*100:.1f}%")
print(f"6판 평균 | - | - | {sr/6*100:.1f}% | {sg/6*100:.1f}%")
