# core/runner.py
from __future__ import annotations
import time
import traceback
import multiprocessing as mp

from core.types import Metrics, SearchResult
from core.maze import Maze
from core.problem import GridProblem


def _validate_path(problem: GridProblem, path: list[int]) -> bool:
    if not path:
        return False
    if path[0] != problem.start or path[-1] != problem.goal:
        return False

    for i in range(len(path) - 1):
        a = path[i]
        b = path[i + 1]
        ok = False
        for v, _ in problem.neighbors(a):
            if v == b:
                ok = True
                break
        if not ok:
            return False
    return True


def _validate_search_result(res: SearchResult) -> None:
    if not isinstance(res, SearchResult):
        raise TypeError("Must return core.types.SearchResult")

    if not isinstance(res.path, list):
        raise TypeError("SearchResult.path must be list[int]")

    for x in (res.expanded, res.discovered, res.frontier_max):
        if not isinstance(x, int):
            raise TypeError("expanded/discovered/frontier_max must be int")
        if x < 0:
            raise ValueError("expanded/discovered/frontier_max must be >= 0")


def _algo_worker(algo_name: str, n: int, m: int, maze_bytes: bytes, out_q: mp.Queue):
    """
    별도 프로세스에서 학생 코드를 실행하고 SearchResult를 받아서 반환.
    """
    try:
        from todo import algorithms  # 학생 파일
        maze = Maze.from_bytes(n, m, maze_bytes)
        problem = GridProblem(maze)

        fn = getattr(algorithms, algo_name)

        t0 = time.perf_counter()
        res = fn(problem)
        t1 = time.perf_counter()

        _validate_search_result(res)

        ok = _validate_path(problem, res.path)
        path_len = (len(res.path) - 1) if ok else -1

        out_q.put({
            "status": "OK",
            "found": ok,
            "path_len": path_len,
            "time_ms": (t1 - t0) * 1000.0,
            "expanded": res.expanded,
            "discovered": res.discovered,
            "frontier_max": res.frontier_max,
            "path": res.path if ok else [],
            "error": "",
        })
    except Exception as e:
        out_q.put({
            "status": "ERR",
            "found": False,
            "path_len": -1,
            "time_ms": 0.0,
            "expanded": -1,
            "discovered": -1,
            "frontier_max": -1,
            "path": [],
            "error": "".join(traceback.format_exception_only(type(e), e)).strip(),
        })


def run_algorithm_timeout(
    algo_name: str,
    maze: Maze,
    timeout_sec: float = 5.0
) -> tuple[Metrics, list[int]]:
    """
    timeout_sec 초 지나면 terminate => TLE
    """
    ctx = mp.get_context("spawn")
    q: mp.Queue = ctx.Queue()

    p = ctx.Process(
        target=_algo_worker,
        args=(algo_name, maze.n, maze.m, maze.to_bytes(), q),
        daemon=True
    )

    p.start()
    p.join(timeout=timeout_sec)

    if p.is_alive():
        p.terminate()
        p.join(timeout=0.2)
        met = Metrics(
            status="TLE",
            found=False,
            path_len=-1,
            time_ms=timeout_sec * 1000.0,
            expanded=-1,
            discovered=-1,
            frontier_max=-1,
            error=""
        )
        return met, []

    try:
        data = q.get_nowait()
    except Exception:
        met = Metrics(
            status="ERR",
            found=False,
            path_len=-1,
            time_ms=0.0,
            expanded=-1,
            discovered=-1,
            frontier_max=-1,
            error="No result returned"
        )
        return met, []

    met = Metrics(
        status=data["status"],
        found=bool(data["found"]),
        path_len=int(data["path_len"]),
        time_ms=float(data["time_ms"]),
        expanded=int(data.get("expanded", -1)),
        discovered=int(data.get("discovered", -1)),
        frontier_max=int(data.get("frontier_max", -1)),
        error=str(data.get("error", ""))[:200],
    )
    return met, data.get("path", [])
