from __future__ import annotations
from pathlib import Path
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font
from openpyxl.utils import get_column_letter


def export_runs_to_xlsx(rows: list[dict], out_path: Path):
    out_path.parent.mkdir(parents=True, exist_ok=True)

    wb = Workbook()
    ws = wb.active
    ws.title = "runs"

    headers = [
        "run_id",
        "start_osm", "goal_osm",
        "start_lat", "start_lon",
        "goal_lat", "goal_lon",

        "dij_status", "dij_found", "dij_cost_m", "dij_time_ms", "dij_expanded", "dij_discovered", "dij_frontier_max",
        "ast_status", "ast_found", "ast_cost_m", "ast_time_ms", "ast_expanded", "ast_discovered", "ast_frontier_max",

        "cost_match",
        "time_speedup",
        "expanded_reduction",
    ]
    ws.append(headers)
    ws.freeze_panes = "A2"

    header_font = Font(bold=True)
    for c in range(1, len(headers) + 1):
        ws.cell(row=1, column=c).font = header_font
        ws.cell(row=1, column=c).alignment = Alignment(horizontal="center")

    for i, row in enumerate(rows, start=2):
        for j, key in enumerate(headers, start=1):
            val = row.get(key)
            if key.endswith("_found") and val is not None:
                val = int(bool(val))
            ws.cell(i, j, val)

    widths = {
        1: 8,
        2: 14, 3: 14,
        4: 10, 5: 10, 6: 10, 7: 10,
        8: 10, 9: 9, 10: 12, 11: 12, 12: 12, 13: 14, 14: 16,
        15: 10, 16: 9, 17: 12, 18: 12, 19: 12, 20: 14, 21: 16,
        22: 10, 23: 12, 24: 18,
    }
    for col, w in widths.items():
        ws.column_dimensions[get_column_letter(col)].width = w

    wb.save(out_path)
