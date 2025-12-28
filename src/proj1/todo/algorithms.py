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

# 이웃 노드: problem.neighbors
# 각 반복문 마다 tr.on_frontier(len) 호출
# pop 할 때 마다 tr.on_pop() 호출
# 갈 수 있는 노드 발견 마다 tr.on_discover() 호출

def reconstruct_path(parent: array, start: int, goal: int) -> list[int]:
    if start == goal:
        return [start]

    if parent[goal] == -1:
        return []

    path: list[int] = []

    # TODO 역추적 로직 구현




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
    tr.init_start()

    #TODO: DFS 로직 구현




    path = reconstruct_path(parent, start, goal)
    return tr.finish(path)


def bfs(problem) -> SearchResult:
    n, m = problem.n, problem.m
    V = n * m
    start, goal = problem.start, problem.goal

    parent = array("i", [-1]) * V
    seen = bytearray(V)
    tr = Tracker()
    tr.init_start()

    #TODO: BFS 로직 구현





    path = reconstruct_path(parent, start, goal)
    return tr.finish(path)
