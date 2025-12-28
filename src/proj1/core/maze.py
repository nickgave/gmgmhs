# core/maze.py
from __future__ import annotations
import random

# 방향 비트: U R D L
U, R, D, L = 1, 2, 4, 8
DR = {U: (-1, 0), R: (0, 1), D: (1, 0), L: (0, -1)}
OPP = {U: D, D: U, L: R, R: L}

class Maze:
    __slots__ = ("n", "m", "dirs")

    def __init__(self, n: int, m: int):
        self.n = n
        self.m = m
        self.dirs = bytearray(n * m)

    def idx(self, r: int, c: int) -> int:
        return r * self.m + c

    def rc(self, i: int):
        return divmod(i, self.m)

    def connect(self, a: int, b: int, direction_from_a: int):
        self.dirs[a] |= direction_from_a
        self.dirs[b] |= OPP[direction_from_a]

    def neighbors(self, i: int):
        # (neighbor, cost=1)
        n, m = self.n, self.m
        mask = self.dirs[i]
        if mask & U: yield (i - m, 1)
        if mask & R: yield (i + 1, 1)
        if mask & D: yield (i + m, 1)
        if mask & L: yield (i - 1, 1)

    def to_bytes(self) -> bytes:
        return bytes(self.dirs)

    @staticmethod
    def from_bytes(n: int, m: int, data: bytes) -> "Maze":
        z = Maze(n, m)
        z.dirs[:] = data
        return z


def generate_perfect_maze(n: int, m: int, seed: int) -> Maze:
    rng = random.Random(seed)
    maze = Maze(n, m)
    V = n * m
    visited = bytearray(V)

    stack = [0]
    visited[0] = 1

    while stack:
        cur = stack[-1]
        r, c = divmod(cur, m)

        cand = []
        # 방향 순서 고정(재현성)
        for d, (dr, dc) in DR.items():
            nr, nc = r + dr, c + dc
            if 0 <= nr < n and 0 <= nc < m:
                nxt = nr * m + nc
                if not visited[nxt]:
                    cand.append((d, nxt))

        if not cand:
            stack.pop()
            continue

        d, nxt = rng.choice(cand)
        maze.connect(cur, nxt, d)
        visited[nxt] = 1
        stack.append(nxt)

    return maze


def add_cycles(maze: Maze, seed: int, extra_edge_prob: float):
    rng = random.Random(seed ^ 0x9E3779B1)
    n, m = maze.n, maze.m

    for r in range(n):
        for c in range(m):
            a = r * m + c
            # 오른쪽/아래만 검사해서 중복 방지
            if c + 1 < m:
                b = a + 1
                if not (maze.dirs[a] & R):
                    if rng.random() < extra_edge_prob:
                        maze.connect(a, b, R)
            if r + 1 < n:
                b = a + m
                if not (maze.dirs[a] & D):
                    if rng.random() < extra_edge_prob:
                        maze.connect(a, b, D)


def make_maze(case_name: str, n: int, m: int, seed: int, extra_edge_prob: float) -> Maze:
    maze = generate_perfect_maze(n, m, seed)
    if case_name == "cycle":
        add_cycles(maze, seed, extra_edge_prob)
    return maze