# core/trace_algorithms.py
from __future__ import annotations
from collections import deque
from array import array


def _reconstruct_path(parent: array, start: int, goal: int) -> list[int]:
    if goal != start and parent[goal] == -1:
        return []
    path = []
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


def bfs_with_trace(problem):
    """
    return: (expanded_order, final_path)
    expanded_order: 큐에서 pop(popleft)된 순서
    """
    n, m = problem.n, problem.m
    V = n * m
    start, goal = problem.start, problem.goal

    parent = array("i", [-1]) * V
    seen = bytearray(V)

    q = deque([start])
    seen[start] = 1
    parent[start] = -1

    expanded_order: list[int] = []

    while q:
        u = q.popleft()
        expanded_order.append(u)

        if u == goal:
            break

        for v, _ in problem.neighbors(u):
            if not seen[v]:
                seen[v] = 1
                parent[v] = u
                q.append(v)

    path = _reconstruct_path(parent, start, goal) if seen[goal] else []
    return expanded_order, path


def dfs_with_trace(problem):
    """
    return: (expanded_order, final_path)
    expanded_order: 스택에서 pop된 순서
    """
    n, m = problem.n, problem.m
    V = n * m
    start, goal = problem.start, problem.goal

    parent = array("i", [-1]) * V
    seen = bytearray(V)

    stack = [start]
    seen[start] = 1
    parent[start] = -1

    expanded_order: list[int] = []

    while stack:
        u = stack.pop()
        expanded_order.append(u)

        if u == goal:
            break

        for v, _ in problem.neighbors(u):
            if not seen[v]:
                seen[v] = 1
                parent[v] = u
                stack.append(v)

    path = _reconstruct_path(parent, start, goal) if seen[goal] else []
    return expanded_order, path
