# main.py
from __future__ import annotations
import os
import random

from core.maze import make_maze
from core.render import save_maze_image_png, PIL_AVAILABLE
from core.runner import run_algorithm_timeout
from core.types import RunResult
from core.excel_export import export_results_xlsx

def run_suite(
    cases: list[str],
    sizes: list[tuple[int, int]],
    seeds: list[int],
    extra_edge_prob_map: dict[str, float],
    timeout_sec: float = 5.0,
    out_xlsx: str = "proj1_results.xlsx",
    image_dir: str = "images/proj1",
):
    results: list[RunResult] = []
    os.makedirs(image_dir, exist_ok=True)

    def img_path(name: str) -> str:
        return os.path.join(image_dir, name)

    for case_name in cases:
        extra_p = extra_edge_prob_map.get(case_name, 0.05)

        for (n, m) in sizes:
            for seed in seeds:
                maze = make_maze(case_name, n, m, seed, extra_p)

                rr = RunResult(
                    case_name=case_name,
                    n=n, m=m,
                    seed=seed,
                    extra_edge_prob=extra_p,
                )

                # 항상 원본(1px) 미로 이미지
                if PIL_AVAILABLE:
                    rr.maze_img_path = img_path(f"maze_{case_name}_{n}x{m}_seed{seed}.png")
                    save_maze_image_png(maze, rr.maze_img_path, path=None)

                # DFS/BFS만 실행(각각 timeout)
                dfs_met, dfs_path = run_algorithm_timeout("dfs", maze, timeout_sec=timeout_sec)
                bfs_met, bfs_path = run_algorithm_timeout("bfs", maze, timeout_sec=timeout_sec)

                rr.dfs = dfs_met
                rr.bfs = bfs_met

                # 경로 오버레이 이미지(녹색)
                if PIL_AVAILABLE:
                    rr.dfs_img_path = img_path(f"dfs_{case_name}_{n}x{m}_seed{seed}.png")
                    rr.bfs_img_path = img_path(f"bfs_{case_name}_{n}x{m}_seed{seed}.png")

                    save_maze_image_png(maze, rr.dfs_img_path, path=dfs_path if dfs_met.found else None)
                    save_maze_image_png(maze, rr.bfs_img_path, path=bfs_path if bfs_met.found else None)

                results.append(rr)
                print(f"[*] {case_name:^7} | seed: {seed:4} | {n}x{m}")

    export_results_xlsx(results, out_xlsx)

if __name__ == "__main__":
    CASES = ["acyclic", "cycle"]
    SIZES = [(5, 5), (15, 15), (35, 35), (100, 100), (300, 300)]
    SEEDS = random.sample(range(1, 10001), 3)

    EXTRA_EDGE_PROB = {
        "acyclic": 0.0,
        "cycle": 0.06,
    }

    run_suite(
        cases=CASES,
        sizes=SIZES,
        seeds=SEEDS,
        extra_edge_prob_map=EXTRA_EDGE_PROB,
        timeout_sec=5.0,
        out_xlsx="results.xlsx",
        image_dir="images",
    )