# core/visualize.py
from __future__ import annotations
from core.maze import Maze, R, D

try:
    from PIL import Image
    PIL_AVAILABLE = True
except Exception:
    PIL_AVAILABLE = False


def _base_rgb(maze: Maze) -> tuple[int, int, bytearray]:
    """
    원본(1px) 미로 RGB 버퍼 생성:
    - 벽: 검정
    - 통로: 흰색
    """
    n, m = maze.n, maze.m
    H, W = 2 * n + 1, 2 * m + 1
    buf = bytearray(W * H * 3)  # default black

    def set_rgb(x: int, y: int, r: int, g: int, b: int):
        k = (y * W + x) * 3
        buf[k] = r
        buf[k + 1] = g
        buf[k + 2] = b

    def set_white(x: int, y: int):
        set_rgb(x, y, 255, 255, 255)

    # carve paths
    for r in range(n):
        pr = 2 * r + 1
        base = r * m
        for c in range(m):
            i = base + c
            pc = 2 * c + 1
            set_white(pc, pr)
            mask = maze.dirs[i]
            if mask & R:
                set_white(pc + 1, pr)
            if mask & D:
                set_white(pc, pr + 1)

    return W, H, buf


def make_search_gif(
    maze: Maze,
    expanded_order: list[int],
    final_path: list[int] | None,
    out_path: str,
    frame_stride: int = 200,
    duration_ms: int = 30,
    hold_last_frames: int = 16,   # 마지막 프레임을 "N프레임만큼" 멈춘 느낌
) -> bool:
    """
    expanded_order: 확장(pop)된 노드 id 순서
    final_path: 마지막에 찾은 경로(있으면 초록)
    frame_stride: 확장 몇 번마다 한 프레임 저장(클수록 빠름)
    duration_ms: 기본 프레임 지연(ms)
    hold_last_frames: 마지막 프레임 지연을 duration_ms * hold_last_frames로 설정
    """
    if not PIL_AVAILABLE:
        return False

    W, H, base = _base_rgb(maze)

    def set_rgb(buf: bytearray, x: int, y: int, r: int, g: int, b: int):
        k = (y * W + x) * 3
        buf[k] = r
        buf[k + 1] = g
        buf[k + 2] = b

    # visited=파란색, path=초록색
    VIS_R, VIS_G, VIS_B = 80, 150, 255
    PATH_R, PATH_G, PATH_B = 0, 255, 0

    frames: list[Image.Image] = []
    m = maze.m

    # 프레임 생성(샘플링)
    for t in range(0, len(expanded_order), max(1, frame_stride)):
        buf = bytearray(base)

        for u in expanded_order[:t]:
            rr, cc = divmod(u, m)
            x, y = 2 * cc + 1, 2 * rr + 1
            set_rgb(buf, x, y, VIS_R, VIS_G, VIS_B)

        frames.append(Image.frombytes("RGB", (W, H), bytes(buf)))

    # 마지막 프레임: 방문 + 최종 경로 오버레이
    if final_path is not None:
        buf = bytearray(base)

        for u in expanded_order:
            rr, cc = divmod(u, m)
            x, y = 2 * cc + 1, 2 * rr + 1
            set_rgb(buf, x, y, VIS_R, VIS_G, VIS_B)

        # 경로: 셀 + 셀 사이 통로도 초록으로
        if final_path:
            for u in final_path:
                rr, cc = divmod(u, m)
                x, y = 2 * cc + 1, 2 * rr + 1
                set_rgb(buf, x, y, PATH_R, PATH_G, PATH_B)

            for i in range(len(final_path) - 1):
                a, b = final_path[i], final_path[i + 1]
                ar, ac = divmod(a, m)
                br, bc = divmod(b, m)
                ax, ay = 2 * ac + 1, 2 * ar + 1
                bx, by = 2 * bc + 1, 2 * br + 1
                mx, my = (ax + bx) // 2, (ay + by) // 2
                set_rgb(buf, mx, my, PATH_R, PATH_G, PATH_B)

        frames.append(Image.frombytes("RGB", (W, H), bytes(buf)))

    if not frames:
        return False

    # 마지막 프레임만 오래 보여주기(멈춘 느낌)
    durations = [duration_ms] * len(frames)
    if hold_last_frames and hold_last_frames > 1:
        durations[-1] = duration_ms * hold_last_frames

    frames[0].save(
        out_path,
        save_all=True,
        append_images=frames[1:],
        duration=durations,   # 프레임별 duration 적용
        loop=0,
        optimize=False
    )
    return True
