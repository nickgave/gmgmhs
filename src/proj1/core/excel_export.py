# core/excel_export.py
from __future__ import annotations
from openpyxl import Workbook
from openpyxl.utils import get_column_letter

from core.types import RunResult

XL_IMAGE_AVAILABLE = True
try:
    from openpyxl.drawing.image import Image as XLImage
except Exception:
    XL_IMAGE_AVAILABLE = False


def export_results_xlsx(results: list[RunResult], out_path: str):
    wb = Workbook()
    ws = wb.active
    ws.title = "Results"

    headers = [
        "Case", "N", "M", "Seed", "extra_edge_prob",
        "MazeImage", "DFSImage", "BFSImage",

        "DFS_status", "DFS_found", "DFS_pathLen", "DFS_time_ms", "DFS_expanded", "DFS_discovered", "DFS_frontierMax", "DFS_error",
        "BFS_status", "BFS_found", "BFS_pathLen", "BFS_time_ms", "BFS_expanded", "BFS_discovered", "BFS_frontierMax", "BFS_error",
    ]
    ws.append(headers)

    # column widths
    widths = {
        1: 10, 2: 6, 3: 6, 4: 8, 5: 14,
        6: 16, 7: 16, 8: 16,
        9: 10, 10: 8, 11: 10, 12: 10, 13: 12, 14: 12, 15: 14, 16: 30,
        17: 10, 18: 8, 19: 10, 20: 10, 21: 12, 22: 12, 23: 14, 24: 30,
    }
    for col, w in widths.items():
        ws.column_dimensions[get_column_letter(col)].width = w

    def _add_img(img_path: str, anchor_cell: str, width: int = 120, height: int = 120):
        if not (XL_IMAGE_AVAILABLE and img_path):
            return
        try:
            img = XLImage(img_path)
            img.width = width
            img.height = height
            ws.add_image(img, anchor=anchor_cell)
        except Exception:
            pass

    row = 2
    for r in results:
        ws.cell(row=row, column=1, value=r.case_name)
        ws.cell(row=row, column=2, value=r.n)
        ws.cell(row=row, column=3, value=r.m)
        ws.cell(row=row, column=4, value=r.seed)
        ws.cell(row=row, column=5, value=r.extra_edge_prob)

        # 이미지 3장 삽입 (F,G,H)
        _add_img(r.maze_img_path, f"F{row}")
        _add_img(r.dfs_img_path, f"G{row}")
        _add_img(r.bfs_img_path, f"H{row}")

        if XL_IMAGE_AVAILABLE and (r.maze_img_path or r.dfs_img_path or r.bfs_img_path):
            ws.row_dimensions[row].height = 95

        def write_algo(start_col: int, met):
            ws.cell(row=row, column=start_col + 0, value=met.status)
            ws.cell(row=row, column=start_col + 1, value=int(met.found))
            ws.cell(row=row, column=start_col + 2, value=met.path_len)
            ws.cell(row=row, column=start_col + 3, value=round(met.time_ms, 3))
            ws.cell(row=row, column=start_col + 4, value=met.expanded)
            ws.cell(row=row, column=start_col + 5, value=met.discovered)
            ws.cell(row=row, column=start_col + 6, value=met.frontier_max)
            ws.cell(row=row, column=start_col + 7, value=met.error or "")

        # DFS metrics 시작 = 9, BFS 시작 = 17
        write_algo(9, r.dfs)
        write_algo(17, r.bfs)

        row += 1

    wb.save(out_path)
