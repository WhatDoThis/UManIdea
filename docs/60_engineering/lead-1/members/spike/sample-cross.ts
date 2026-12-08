// 타입 제거 실행 확인용 최소 TS (overpaint-engine.js cross·paint 와 같은 규칙을 타입 붙여 다시 씀)
type Drop = { color: string; r: number; c: number };

function cross(n: number, r: number, c: number): number[] {
  const out: number[] = [];
  const dirs: Array<[number, number]> = [[0, 0], [-1, 0], [1, 0], [0, -1], [0, 1]];
  for (const [dr, dc] of dirs) {
    const rr = r + dr, cc = c + dc;
    if (rr >= 0 && rr < n && cc >= 0 && cc < n) out.push(rr * n + cc);
  }
  return out;
}

function paint(n: number, drops: Drop[]): (string | null)[] {
  const g: (string | null)[] = new Array(n * n).fill(null);
  for (const d of drops) for (const i of cross(n, d.r, d.c)) g[i] = d.color;
  return g;
}

const g = paint(3, [{ color: 'R', r: 1, c: 1 }, { color: 'B', r: 0, c: 0 }]);
console.log(g.map((x) => x ?? '.').join(''));
