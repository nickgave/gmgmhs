# student/algorithms.py
from __future__ import annotations

from collections import deque
from array import array
from core.types import SearchResult

class Tracker:
    """
    성능 지표 자동 수집기
      - expanded: pop해서 실제 처리한 횟수
      - discovered: 처음 발견해서 frontier에 넣은 횟수(시작 포함 1)
      - frontier_max: frontier(스택/큐) 최대 길이
    """
    __slots__ = ("expanded", "discovered", "frontier_max")

    def __init__(self):
        self.expanded = 0
        self.discovered = 0
        self.frontier_max = 0

    def init_start(self):
        self.discovered = 1
        self.frontier_max = 1

    def on_pop(self):
        self.expanded += 1

    def on_discover(self):
        self.discovered += 1

    def on_frontier(self, size: int):
        if size > self.frontier_max:
            self.frontier_max = size

    def finish(self, path: list[int]) -> SearchResult:
        return SearchResult(
            path=path,
            expanded=self.expanded,
            discovered=self.discovered,
            frontier_max=self.frontier_max,
        )

def reconstruct_path(parent: array, start: int, goal: int) -> list[int]:
    if start == goal:
        return [start]

    if parent[goal] == -1:
        return []

    path: list[int] = []
    cur = goal
    while cur != -1:
        path.append(cur)
        if cur == start:
            break
        cur = parent[cur]

    path.reverse()
    if not path or path[0] != start:
        return []
    return path


def dfs(problem) -> SearchResult:
    n, m = problem.n, problem.m
    V = n * m
    start, goal = problem.start, problem.goal

    parent = array("i", [-1]) * V
    seen = bytearray(V)
    tr = Tracker()

    stack = [start]
    seen[start] = 1
    parent[start] = -1
    tr.init_start()

    while stack:
        tr.on_frontier(len(stack))

        u = stack.pop()
        tr.on_pop()

        if u == goal:
            break

        for v, _ in problem.neighbors(u):
            if not seen[v]:
                seen[v] = 1
                parent[v] = u
                tr.on_discover()
                stack.append(v)

    path = reconstruct_path(parent, start, goal)
    return tr.finish(path)


def bfs(problem) -> SearchResult:
    n, m = problem.n, problem.m
    V = n * m
    start, goal = problem.start, problem.goal

    parent = array("i", [-1]) * V
    seen = bytearray(V)
    tr = Tracker()

    q = deque([start])
    seen[start] = 1
    parent[start] = -1
    tr.init_start()

    while q:
        tr.on_frontier(len(q))

        u = q.popleft()
        tr.on_pop()

        if u == goal:
            break

        for v, _ in problem.neighbors(u):
            if not seen[v]:
                seen[v] = 1
                parent[v] = u
                tr.on_discover()
                q.append(v)

    path = reconstruct_path(parent, start, goal)
    return tr.finish(path)
