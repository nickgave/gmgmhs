# core/problem.py
from __future__ import annotations
from core.maze import Maze

class GridProblem:
    """
    Node: int (0..n*m-1)
    start=0 (0,0), goal=n*m-1 (n-1,m-1)
    """
    __slots__ = ("maze", "n", "m", "start", "goal")

    def __init__(self, maze: Maze):
        self.maze = maze
        self.n = maze.n
        self.m = maze.m
        self.start = 0
        self.goal = self.n * self.m - 1

    def is_goal(self, u: int) -> bool:
        return u == self.goal

    def neighbors(self, u: int):
        return self.maze.neighbors(u)