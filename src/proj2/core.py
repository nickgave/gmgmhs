from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import math
import random

import osmnx as ox
import networkx as nx


# ---------- OSMnx settings ----------
ox.settings.use_cache = True
ox.settings.log_console = True

PLACE = "Gumi-si, Gyeongsangbuk-do, South Korea"


# ---------- distance (fast euclid approx) ----------
M_PER_DEG_LAT = 111_320.0

def euclid_m(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    lat0 = (lat1 + lat2) * 0.5
    m_per_deg_lon = M_PER_DEG_LAT * max(0.2, math.cos(math.radians(lat0)))
    dx = (lon2 - lon1) * m_per_deg_lon
    dy = (lat2 - lat1) * M_PER_DEG_LAT
    return math.hypot(dx, dy)


# ---------- graph loader ----------
def load_or_build_graph(graphml_path: Path) -> nx.MultiDiGraph:
    if graphml_path.exists():
        return ox.load_graphml(graphml_path)

    gdf = ox.geocode_to_gdf(PLACE)
    poly = gdf.geometry.iloc[0]

    G = ox.graph_from_polygon(
        poly,
        network_type="drive",
        simplify=True,
        retain_all=False,
        truncate_by_edge=True,
    )

    try:
        G = ox.distance.add_edge_lengths(G)
    except Exception:
        pass

    ox.save_graphml(G, graphml_path)
    return G


# ---------- nearest (no scipy/sklearn) ----------
@dataclass
class SpatialIndex:
    min_lat: float
    min_lon: float
    cell_lat: float
    cell_lon: float
    buckets: dict[tuple[int, int], list[int]]  # cell -> osm node ids
    lat: dict[int, float]
    lon: dict[int, float]

    @staticmethod
    def build(G: nx.MultiDiGraph, cell_size_m: float = 250.0) -> "SpatialIndex":
        lats: list[float] = []
        lons: list[float] = []
        lat_map: dict[int, float] = {}
        lon_map: dict[int, float] = {}

        for nid, data in G.nodes(data=True):
            nid = int(nid)
            lat = float(data["y"])
            lon = float(data["x"])
            lat_map[nid] = lat
            lon_map[nid] = lon
            lats.append(lat)
            lons.append(lon)

        min_lat = min(lats)
        max_lat = max(lats)
        min_lon = min(lons)
        max_lon = max(lons)
        lat0 = (min_lat + max_lat) * 0.5

        cell_lat = cell_size_m / M_PER_DEG_LAT
        cell_lon = cell_size_m / (M_PER_DEG_LAT * max(0.2, math.cos(math.radians(lat0))))

        buckets: dict[tuple[int, int], list[int]] = {}
        for nid in lat_map.keys():
            lat = lat_map[nid]
            lon = lon_map[nid]
            cy = int((lat - min_lat) / cell_lat)
            cx = int((lon - min_lon) / cell_lon)
            buckets.setdefault((cy, cx), []).append(nid)

        return SpatialIndex(min_lat, min_lon, cell_lat, cell_lon, buckets, lat_map, lon_map)

    def nearest(self, q_lat: float, q_lon: float, max_ring: int = 50) -> int:
        cy = int((q_lat - self.min_lat) / self.cell_lat)
        cx = int((q_lon - self.min_lon) / self.cell_lon)

        best_id = -1
        best_d = float("inf")

        for r in range(0, max_ring + 1):
            found_any = False
            for dy in range(-r, r + 1):
                for dx in range(-r, r + 1):
                    if abs(dy) != r and abs(dx) != r:
                        continue
                    key = (cy + dy, cx + dx)
                    ids = self.buckets.get(key)
                    if not ids:
                        continue
                    found_any = True
                    for nid in ids:
                        d = euclid_m(q_lat, q_lon, self.lat[nid], self.lon[nid])
                        if d < best_d:
                            best_d = d
                            best_id = nid
            if found_any and best_id != -1:
                return best_id

        # fallback full scan
        for nid in self.lat.keys():
            d = euclid_m(q_lat, q_lon, self.lat[nid], self.lon[nid])
            if d < best_d:
                best_d = d
                best_id = nid
        return best_id


# ---------- internal road graph ----------
@dataclass
class RoadGraph:
    n: int
    adj: list[list[tuple[int, float]]]
    wmap: list[dict[int, float]]  # for cost calc
    lat: list[float]
    lon: list[float]
    idx_to_osm: list[int]
    osm_to_idx: dict[int, int]


class Problem:
    __slots__ = ("g", "start", "goal", "n", "lat", "lon")

    def __init__(self, g: RoadGraph, start: int, goal: int):
        self.g = g
        self.start = start
        self.goal = goal
        self.n = g.n
        self.lat = g.lat
        self.lon = g.lon

    def neighbors(self, u: int):
        return self.g.adj[u]

    def coord(self, u: int) -> tuple[float, float]:
        return (self.lat[u], self.lon[u])

    def goal_coord(self) -> tuple[float, float]:
        return (self.lat[self.goal], self.lon[self.goal])


def build_road_graph(G: nx.MultiDiGraph, weight_attr: str = "length") -> RoadGraph:
    osm_nodes = list(G.nodes())
    idx_to_osm = [int(x) for x in osm_nodes]
    osm_to_idx = {osm: i for i, osm in enumerate(idx_to_osm)}
    n = len(idx_to_osm)

    lat = [0.0] * n
    lon = [0.0] * n
    for osm, i in osm_to_idx.items():
        data = G.nodes[osm]
        lat[i] = float(data["y"])
        lon[i] = float(data["x"])

    wmap: list[dict[int, float]] = [dict() for _ in range(n)]
    for u_osm, v_osm, data in G.edges(data=True):
        u = osm_to_idx[int(u_osm)]
        v = osm_to_idx[int(v_osm)]
        w = data.get(weight_attr)
        if w is None:
            continue
        w = float(w)
        prev = wmap[u].get(v)
        if prev is None or w < prev:
            wmap[u][v] = w

    adj: list[list[tuple[int, float]]] = [[] for _ in range(n)]
    for u in range(n):
        adj[u] = list(wmap[u].items())

    return RoadGraph(n=n, adj=adj, wmap=wmap, lat=lat, lon=lon, idx_to_osm=idx_to_osm, osm_to_idx=osm_to_idx)


def make_problem(g: RoadGraph, osm_start: int, osm_goal: int) -> Problem:
    s = g.osm_to_idx[int(osm_start)]
    t = g.osm_to_idx[int(osm_goal)]
    return Problem(g, s, t)


def path_cost_m(g: RoadGraph, path: list[int]) -> float:
    if not path or len(path) == 1:
        return 0.0
    total = 0.0
    for u, v in zip(path, path[1:]):
        w = g.wmap[u].get(v)
        if w is None:
            return float("inf")
        total += w
    return total


def random_od_by_nodes(g: RoadGraph, rng: random.Random) -> tuple[int, int]:
    osm_nodes = g.idx_to_osm
    a = rng.choice(osm_nodes)
    b = rng.choice(osm_nodes)
    while b == a:
        b = rng.choice(osm_nodes)
    return int(a), int(b)
