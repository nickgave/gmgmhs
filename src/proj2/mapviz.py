from __future__ import annotations
from pathlib import Path
from datetime import datetime, timedelta, timezone

import folium
from folium.plugins import TimestampedGeoJson


def add_roads_only_layer_geojson(m: folium.Map, problem, color="#666666", weight=1, opacity=0.35):
    # undirected dedup 해서 좀 덜 무겁게
    seen = set()
    lines = []

    for u in range(problem.n):
        u_lon, u_lat = problem.lon[u], problem.lat[u]
        for v, _w in problem.neighbors(u):
            a, b = (u, v) if u < v else (v, u)
            if (a, b) in seen:
                continue
            seen.add((a, b))

            v_lon, v_lat = problem.lon[v], problem.lat[v]
            lines.append([[u_lon, u_lat], [v_lon, v_lat]])

    geo = {
        "type": "Feature",
        "geometry": {"type": "MultiLineString", "coordinates": lines},
        "properties": {},
    }

    folium.GeoJson(
        geo,
        style_function=lambda _f: {"color": color, "weight": weight, "opacity": opacity},
        name="roads",
    ).add_to(m)


def save_edge_animation_html(
    problem,
    edge_events: list[tuple[int, int]],
    final_path: list[int],
    out_path: Path,
    algo_name: str,
    zoom_start: int = 12,
    sample_every: int = 1,
    max_speed: int = 240,
):
    out_path.parent.mkdir(parents=True, exist_ok=True)

    c_lat = (problem.lat[problem.start] + problem.lat[problem.goal]) * 0.5
    c_lon = (problem.lon[problem.start] + problem.lon[problem.goal]) * 0.5

    m = folium.Map(location=[c_lat, c_lon], zoom_start=zoom_start, tiles=None, control_scale=True)
    add_roads_only_layer_geojson(m, problem)

    folium.CircleMarker([problem.lat[problem.start], problem.lon[problem.start]],
                        radius=5, color="black", fill=True, fill_opacity=1.0,
                        tooltip="START").add_to(m)
    folium.CircleMarker([problem.lat[problem.goal], problem.lon[problem.goal]],
                        radius=5, color="black", fill=True, fill_opacity=1.0,
                        tooltip="GOAL").add_to(m)

    if final_path:
        coords = [[problem.lat[i], problem.lon[i]] for i in final_path]
        folium.PolyLine(coords, color="green", weight=6, opacity=0.9, tooltip=f"{algo_name} final").add_to(m)

    base = datetime(2025, 1, 1, tzinfo=timezone.utc)
    feats = []
    sampled = edge_events[::max(1, sample_every)]

    # TimestampedGeoJson: properties["times"] (리스트) 필수
    for k, (u, v) in enumerate(sampled):
        t = base + timedelta(seconds=k)
        ts = t.isoformat().replace("+00:00", "Z")
        feats.append({
            "type": "Feature",
            "geometry": {
                "type": "LineString",
                "coordinates": [
                    [problem.lon[u], problem.lat[u]],
                    [problem.lon[v], problem.lat[v]],
                ],
            },
            "properties": {
                "times": [ts, ts],
                "style": {"color": "blue", "weight": 2, "opacity": 0.65},
            },
        })

    geojson = {"type": "FeatureCollection", "features": feats}

    TimestampedGeoJson(
        data=geojson,
        period="PT1S",
        transition_time=0,
        auto_play=True,
        loop=False,
        add_last_point=False,
        min_speed=1,
        max_speed=max_speed,
        loop_button=True,
        time_slider_drag_update=True,
        duration="PT100000H",
    ).add_to(m)

    folium.LayerControl().add_to(m)
    m.save(str(out_path))
