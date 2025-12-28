# core/render.py
from __future__ import annotations
from core.maze import Maze, R, D

PIL_AVAILABLE = True
try:
    from PIL import Image
except Exception:
    PIL_AVAILABLE = False


def save_maze_image_png(
    maze: Maze,
    out_path: str,
    path: list[int] | None = None,
) -> bool:
    """
    [중요]
    - 이미지 해상도 = (2M+1) x (2N+1) 원본 그대로 저장
    - 리사이즈/스케일링 없음 => 선 두께 1px 고정
    - 벽: 검정, 통로: 흰색, 경로: 녹색(셀+셀사이 통로)
    """
    if not PIL_AVAILABLE:
        return False

    n, m = maze.n, maze.m
    H, W = 2 * n + 1, 2 * m + 1

    buf = bytearray(W * H * 3)  # 기본 0(검정)

    def set_rgb(x: int, y: int, r: int, g: int, b: int):
        k = (y * W + x) * 3
        buf[k] = r
        buf[k + 1] = g
        buf[k + 2] = b

    def set_white(x: int, y: int):
        set_rgb(x, y, 255, 255, 255)

    def set_green(x: int, y: int):
        set_rgb(x, y, 0, 255, 0)

    # 통로 carve (흰색)
    for r in range(n):
        pr = 2 * r + 1
        base = r * m
        for c in range(m):
            i = base + c
            pc = 2 * c + 1
            set_white(pc, pr)  # cell center

            mask = maze.dirs[i]
            if mask & R:
                set_white(pc + 1, pr)  # corridor to right
            if mask & D:
                set_white(pc, pr + 1)  # corridor to down

    # 경로 오버레이(녹색): 셀 + 셀 사이 통로
    if path:
        for u in path:
            rr, cc = divmod(u, m)
            x, y = 2 * cc + 1, 2 * rr + 1
            set_green(x, y)

        for i in range(len(path) - 1):
            a = path[i]
            b = path[i + 1]
            ar, ac = divmod(a, m)
            br, bc = divmod(b, m)
            ax, ay = 2 * ac + 1, 2 * ar + 1
            bx, by = 2 * bc + 1, 2 * br + 1
            mx, my = (ax + bx) // 2, (ay + by) // 2
            set_green(mx, my)

    img = Image.frombytes("RGB", (W, H), bytes(buf))
    img.save(out_path)
    return True
