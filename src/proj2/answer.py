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
    return math.hypot(dx, dy)


def _reconstruct(parent: list[int], start: int, goal: int) -> list[int]:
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
        if len(pq) > frontier_max:
            frontier_max = len(pq)

        du, u = heapq.heappop(pq)
        if closed[u] or du != dist[u]:
            continue

        closed[u] = 1
        expanded += 1
        if u == t:
            break

        for v, w in problem.neighbors(u):
            if closed[v]:
                continue
            nd = du + float(w)
            if nd < dist[v]:
                if dist[v] == INF:
                    discovered += 1
                dist[v] = nd
                parent[v] = u
                if trace is not None:
                    trace(u, v)  # relax 성공한 edge 기록
                heapq.heappush(pq, (nd, v))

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
        if len(pq) > frontier_max:
            frontier_max = len(pq)

        f, gu, u = heapq.heappop(pq)
        if closed[u] or gu != g[u]:
            continue

        closed[u] = 1
        expanded += 1
        if u == t:
            break

        for v, w in problem.neighbors(u):
            if closed[v]:
                continue
            ng = gu + float(w)
            if ng < g[v]:
                if g[v] == INF:
                    discovered += 1
                g[v] = ng
                parent[v] = u
                if trace is not None:
                    trace(u, v)
                hv = float(heuristic(problem, v))
                heapq.heappush(pq, (ng + hv, ng, v))

    path = _reconstruct(parent, s, t)
    return SearchResult(path=path, expanded=expanded, discovered=discovered, frontier_max=frontier_max)
