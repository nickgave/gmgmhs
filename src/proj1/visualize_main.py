# visualize_run.py
from __future__ import annotations
import os
import random

from core.maze import make_maze
from core.problem import GridProblem
from core.trace_algorithms import bfs_with_trace, dfs_with_trace
from core.visualize import make_search_gif


def auto_stride(expanded_len: int, target_frames: int = 120) -> int:
    """
    프레임 수가 너무 많아지면 GIF 생성이 무거워지니까
    expanded_len 기준으로 stride 자동 결정.
    """
    if expanded_len <= 0:
        return 1
    return max(1, expanded_len // max(1, target_frames))


def run_multi_seeds_gif(
    case_name: str,
    n: int,
    m: int,
    seeds: list[int],
    extra_edge_prob: float,
    out_dir: str = "images",
    duration_ms: int = 25,
    hold_last_frames: int = 16,
    target_frames: int = 120,
):
    os.makedirs(out_dir, exist_ok=True)

    for seed in seeds:
        maze = make_maze(case_name, n, m, seed, extra_edge_prob)
        problem = GridProblem(maze)

        # DFS
        dfs_expanded, dfs_path = dfs_with_trace(problem)
        dfs_stride = auto_stride(len(dfs_expanded), target_frames=target_frames)
        dfs_out = os.path.join(out_dir, f"anim_dfs_{case_name}_{n}x{m}_seed{seed}.gif")
        make_search_gif(
            maze=maze,
            expanded_order=dfs_expanded,
            final_path=dfs_path,         # 못 찾으면 []로 들어감
            out_path=dfs_out,
            frame_stride=dfs_stride,
            duration_ms=duration_ms,
            hold_last_frames=hold_last_frames,
        )

        # BFS
        bfs_expanded, bfs_path = bfs_with_trace(problem)
        bfs_stride = auto_stride(len(bfs_expanded), target_frames=target_frames)
        bfs_out = os.path.join(out_dir, f"anim_bfs_{case_name}_{n}x{m}_seed{seed}.gif")
        make_search_gif(
            maze=maze,
            expanded_order=bfs_expanded,
            final_path=bfs_path,
            out_path=bfs_out,
            frame_stride=bfs_stride,
            duration_ms=duration_ms,
            hold_last_frames=hold_last_frames,
        )

        print(f"[OK] seed={seed} -> {dfs_out}, {bfs_out}")


if __name__ == "__main__":
    # 원하는 설정만 바꿔서 돌리면 됨
    CASE = "cycle"          # "acyclic" or "cycle"
    N, M = 300, 300           # 시각화는 보통 15~60 정도가 적당
    SEEDS = random.sample(range(1, 10001), 3) # 여러 시드
    EXTRA_P = 0.06          # cycle일 때 루프 밀도

    run_multi_seeds_gif(
        case_name=CASE,
        n=N, m=M,
        seeds=SEEDS,
        extra_edge_prob=EXTRA_P,
        out_dir="images",
        duration_ms=25,
        hold_last_frames=16,
        target_frames=120,   # 대충 120프레임 내외로 자동 샘플링
    )
