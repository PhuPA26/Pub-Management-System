"""Áp sql/bo-sung.sql và đổi 8 chỗ lấy giờ thật trong view, trigger sang v_bay_gio (S1)."""
from __future__ import annotations

from . import cau_hinh

THAY_THE = [
    ("date('now', 'localtime', '-6 hours')", "(SELECT ngay_kd FROM v_bay_gio)"),
    ("datetime('now', 'localtime')", "(SELECT bay_gio FROM v_bay_gio)"),
    ("date('now', 'localtime')", "(SELECT date(bay_gio) FROM v_bay_gio)"),
]
SO_CHO_CAN_DOI = 8


def ap_dung(conn) -> int:
    conn.executescript((cau_hinh.THU_MUC_BACKEND / "sql" / "bo-sung.sql").read_text(encoding="utf-8"))
    doi = 0
    doi_tuong = conn.execute(
        "SELECT type, name, sql FROM sqlite_master WHERE type IN ('view', 'trigger') AND name <> 'v_bay_gio'"
        " AND sql LIKE '%''now''%'").fetchall()
    for loai, ten, sql in doi_tuong:
        moi = sql
        for cu, thay in THAY_THE:
            doi += moi.count(cu)
            moi = moi.replace(cu, thay)
        conn.execute(f"DROP {loai.upper()} {ten}")
        conn.execute(moi)
    if doi != SO_CHO_CAN_DOI:
        raise RuntimeError(f"S1: mong đổi {SO_CHO_CAN_DOI} chỗ lấy giờ thật trong view, trigger nhưng đổi {doi}."
                           " Schema đã thay đổi, xem lại bo_sung_csdl.THAY_THE.")
    return doi
