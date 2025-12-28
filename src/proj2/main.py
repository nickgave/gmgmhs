from __future__ import annotations

from pathlib import Path
import random
import time

import core
from excel_export import export_runs_to_xlsx
from mapviz import save_edge_animation_html

import algorithms


def _input_int(prompt: str, default: int) -> int:
    s = input(f"{prompt} (default {default}): ").strip()
    return default if s == "" else int(s)

def _input_float(prompt: str, default: float) -> float:
    s = input(f"{prompt} (default {default}): ").strip()
    return default if s == "" else float(s)

def _run_one(algo_fn, problem, soft_timeout_sec: float):
    t0 = time.perf_counter()
    try:
        res = algo_fn(problem)
        ms = (time.perf_counter() - t0) * 1000.0
        status = "TLE_SOFT" if (ms / 1000.0) > soft_timeout_sec else "OK"
        return status, res, round(ms, 3)
    except Exception as e:
        ms = (time.perf_counter() - t0) * 1000.0
        return "ERR", None, round(ms, 3)


def menu():
    graphml = Path("gumi_drive.graphml")

    while True:
        print()
        print("=== proj2 menu ===")
        print("1) 그래프 준비(다운로드/캐시)")
        print("2) 랜덤 OD 반복 -> 엑셀")
        print("3) 한 케이스 시각화(도로-only + edge 애니메이션)")
        print("0) 종료")
        cmd = input("> ").strip()

        if cmd == "0":
            return

        if cmd == "1":
            G = core.load_or_build_graph(graphml)
            print(f"[OK] graph ready: {graphml}  nodes={len(G.nodes())}, edges={len(G.edges())}")
            continue

        if cmd == "2":
            runs = _input_int("runs", 50)
            seed = _input_int("seed", 7)
            soft_timeout = _input_float("soft timeout sec", 5.0)
            out = input("output xlsx path (default out/results_gumi.xlsx): ").strip() or "out/results_gumi.xlsx"

            G = core.load_or_build_graph(graphml)
            g = core.build_road_graph(G, weight_attr="length")

            rng = random.Random(seed)
            rows = []
            run_id = 0
            trials = 0
            max_trials = runs * 30

            while run_id < runs and trials < max_trials:
                trials += 1
                osm_s, osm_t = core.random_od_by_nodes(g, rng)
                problem = core.make_problem(g, osm_s, osm_t)

                st_d, res_d, ms_d = _run_one(lambda p: algorithms.dijkstra(p), problem, soft_timeout)
                st_a, res_a, ms_a = _run_one(lambda p: algorithms.astar(p), problem, soft_timeout)

                d_path = getattr(res_d, "path", []) if res_d else []
                a_path = getattr(res_a, "path", []) if res_a else []

                d_cost = core.path_cost_m(g, d_path) if d_path else None
                a_cost = core.path_cost_m(g, a_path) if a_path else None

                if d_cost is None and a_cost is None:
                    continue

                s_idx = g.osm_to_idx[int(osm_s)]
                t_idx = g.osm_to_idx[int(osm_t)]

                d_exp = getattr(res_d, "expanded", None) if res_d else None
                d_dis = getattr(res_d, "discovered", None) if res_d else None
                d_fr  = getattr(res_d, "frontier_max", None) if res_d else None

                a_exp = getattr(res_a, "expanded", None) if res_a else None
                a_dis = getattr(res_a, "discovered", None) if res_a else None
                a_fr  = getattr(res_a, "frontier_max", None) if res_a else None

                cost_match = None
                time_speedup = None
                expanded_reduction = None

                if d_cost is not None and a_cost is not None:
                    cost_match = int(abs(float(d_cost) - float(a_cost)) <= 1e-6)
                    if ms_a > 0:
                        time_speedup = round(ms_d / ms_a, 3)
                    if a_exp and a_exp > 0 and d_exp is not None:
                        expanded_reduction = round(float(d_exp) / float(a_exp), 3)

                rows.append({
                    "run_id": run_id,
                    "start_osm": int(osm_s),
                    "goal_osm": int(osm_t),
                    "start_lat": g.lat[s_idx],
                    "start_lon": g.lon[s_idx],
                    "goal_lat": g.lat[t_idx],
                    "goal_lon": g.lon[t_idx],

                    "dij_status": st_d,
                    "dij_found": bool(d_path),
                    "dij_cost_m": None if d_cost is None else round(float(d_cost), 3),
                    "dij_time_ms": ms_d,
                    "dij_expanded": d_exp,
                    "dij_discovered": d_dis,
                    "dij_frontier_max": d_fr,

                    "ast_status": st_a,
                    "ast_found": bool(a_path),
                    "ast_cost_m": None if a_cost is None else round(float(a_cost), 3),
                    "ast_time_ms": ms_a,
                    "ast_expanded": a_exp,
                    "ast_discovered": a_dis,
                    "ast_frontier_max": a_fr,

                    "cost_match": cost_match,
                    "time_speedup": time_speedup,
                    "expanded_reduction": expanded_reduction,
                })
                run_id += 1

            export_runs_to_xlsx(rows, Path(out))
            print(f"[OK] saved: {out}  (runs={len(rows)}, trials={trials})")
            continue

        if cmd == "3":
            # 좌표 입력(위경도)
            start_lon = _input_float("start lon", 128.35)
            start_lat = _input_float("start lat", 36.12)
            goal_lon  = _input_float("goal lon", 128.42)
            goal_lat  = _input_float("goal lat", 36.10)
            algo = input("algo (dijkstra/astar) default astar: ").strip() or "astar"
            out = input("output html (default out_html/anim.html): ").strip() or "out_html/anim.html"
            sample_every = _input_int("sample every (1 = heavy)", 1)
            max_speed = _input_int("max speed", 240)

            G = core.load_or_build_graph(graphml)
            g = core.build_road_graph(G, weight_attr="length")

            sidx = core.SpatialIndex.build(G, cell_size_m=250.0)
            osm_s = sidx.nearest(start_lat, start_lon)
            osm_t = sidx.nearest(goal_lat, goal_lon)
            problem = core.make_problem(g, osm_s, osm_t)

            edge_events = []
            def trace(u: int, v: int):
                edge_events.append((u, v))

            # 학생 코드가 trace 파라미터를 안 받으면(구현 안 했으면) path만 그려줌
            if algo.lower() == "dijkstra":
                try:
                    res = algorithms.dijkstra(problem, trace=trace)
                except TypeError:
                    res = algorithms.dijkstra(problem)
                name = "Dijkstra"
            else:
                try:
                    res = algorithms.astar(problem, trace=trace)
                except TypeError:
                    res = algorithms.astar(problem)
                name = "A*"

            final_path = getattr(res, "path", []) if res else []
            save_edge_animation_html(
                problem=problem,
                edge_events=edge_events,
                final_path=final_path,
                out_path=Path(out),
                algo_name=name,
                sample_every=sample_every,
                max_speed=max_speed,
            )
            print(f"[OK] saved: {out}  (edges={len(edge_events)}, path_len={len(final_path)})")
            continue

        print("unknown command")


if __name__ == "__main__":
    menu()
