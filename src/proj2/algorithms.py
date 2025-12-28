# algorithms.py
from __future__ import annotations

from dataclasses import dataclass
import heapq
import math

@dataclass
class SearchResult:
    path: list[int]
    expanded: int
    discovered: int
    frontier_max: int

M_PER_DEG_LAT = 111_320.0
LAT0 = 36.1
M_PER_DEG_LON = M_PER_DEG_LAT * math.cos(math.radians(LAT0))

def heuristic(problem, u: int) -> float:
    lat_u, lon_u = problem.coord(u)
    lat_g, lon_g = problem.goal_coord()
    dx = (lon_g - lon_u) * M_PER_DEG_LON
    dy = (lat_g - lat_u) * M_PER_DEG_LAT

    #TODO: dx, dy로 적절한 휴리스틱 함수 만들기
    ret = None 
    return ret


def _reconstruct(parent: list[int], start: int, goal: int) -> list[int]:
    # 역추적은 프로젝트 1에서 구현했으므로 여기선 생략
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


def dijkstra(problem, trace=None) -> SearchResult:
    n = problem.n
    s = problem.start
    t = problem.goal

    INF = float("inf")
    dist = [INF] * n
    parent = [-1] * n
    closed = bytearray(n)

    dist[s] = 0.0
    discovered = 1
    expanded = 0
    frontier_max = 1

    pq: list[tuple[float, int]] = [(0.0, s)]

    while pq:
        #TODO: 다익스트라 알고리즘 구현하기
        pass

    path = _reconstruct(parent, s, t)
    return SearchResult(path=path, expanded=expanded, discovered=discovered, frontier_max=frontier_max)


def astar(problem, trace=None) -> SearchResult:
    n = problem.n
    s = problem.start
    t = problem.goal

    INF = float("inf")
    g = [INF] * n
    parent = [-1] * n
    closed = bytearray(n)

    g[s] = 0.0
    discovered = 1
    expanded = 0
    frontier_max = 1

    pq: list[tuple[float, float, int]] = [(float(heuristic(problem, s)), 0.0, s)]

    while pq:
        #TODO: A* 알고리즘 구현하기
        pass

    path = _reconstruct(parent, s, t)
    return SearchResult(path=path, expanded=expanded, discovered=discovered, frontier_max=frontier_max)
