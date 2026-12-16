"""Ghi nhat_ky_thao_tac trong cùng giao dịch (NFR-03, thiết kế backend 6.3)."""
from __future__ import annotations

import json

from . import dong_ho


def ghi(conn, nguoi, bang: str, ban_ghi_id: int, hanh_dong: str,
        cu: dict | None = None, moi: dict | None = None, ly_do: str | None = None) -> None:
    conn.execute(
        "INSERT INTO nhat_ky_thao_tac (thoi_diem, nhan_vien_id, tai_khoan_id, bang, ban_ghi_id, hanh_dong,"
        " du_lieu_cu, du_lieu_moi, ly_do) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
        (dong_ho.bay_gio(conn),
         getattr(nguoi, "nhan_vien_id", None), getattr(nguoi, "tai_khoan_id", None),
         bang, ban_ghi_id, hanh_dong,
         json.dumps(cu, ensure_ascii=False, default=str) if cu else None,
         json.dumps(moi, ensure_ascii=False, default=str) if moi else None,
         ly_do),
    )
