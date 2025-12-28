# core/types.py
from __future__ import annotations
from dataclasses import dataclass

@dataclass
class SearchResult:
    path: list[int]
    expanded: int
    discovered: int
    frontier_max: int

@dataclass
class Metrics:
    status: str         # "OK" | "TLE" | "ERR"
    found: bool
    path_len: int
    time_ms: float

    expanded: int       # 실패/TLE면 -1
    discovered: int
    frontier_max: int

    error: str = ""     # ERR일 때 메시지(짧게)

@dataclass
class RunResult:
    case_name: str
    n: int
    m: int
    seed: int
    extra_edge_prob: float

    # 이미지(전부 images/ 아래)
    maze_img_path: str = ""
    dfs_img_path: str = ""
    bfs_img_path: str = ""

    dfs: Metrics | None = None
    bfs: Metrics | None = None
