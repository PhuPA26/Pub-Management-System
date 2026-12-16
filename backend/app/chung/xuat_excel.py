"""Dựng file .xlsx từ bảng dữ liệu cho nút "Xuất Excel" (thiết kế backend 4.4)."""
from __future__ import annotations

from io import BytesIO
from urllib.parse import quote

from fastapi.responses import Response
from openpyxl import Workbook
from openpyxl.styles import Font


def tao(ten_tep: str, tieu_de: str, cot: list[tuple[str, str]], dong: list[dict]) -> Response:
    wb = Workbook()
    ws = wb.active
    # Tên trang tính tối đa 31 ký tự, không chứa \ / ? * [ ] :
    ws.title = ("".join("-" if c in '\\/?*[]:' else c for c in tieu_de)[:31]).strip() or "Báo cáo"
    ws.append([tieu_de])
    ws["A1"].font = Font(bold=True, size=13)
    ws.append([nhan for _, nhan in cot])
    for c in ws[2]:
        c.font = Font(bold=True)
    for d in dong:
        ws.append([d.get(khoa) for khoa, _ in cot])
    for i, (_, nhan) in enumerate(cot, start=1):
        ws.column_dimensions[ws.cell(row=2, column=i).column_letter].width = max(12, len(nhan) + 4)
    buf = BytesIO()
    wb.save(buf)
    return Response(
        buf.getvalue(),
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": f"attachment; filename*=UTF-8''{quote(ten_tep)}"},
    )
