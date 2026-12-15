"""Tạo quan_nhau.db: db/schema.sql → sql/bo-sung.sql → db/seed.sql, bật WAL.

    python tao_csdl.py                 # theo DUONG_DAN_CSDL
    python tao_csdl.py duong/dan.db    # tạo ở chỗ khác
    python tao_csdl.py --khong-mau     # không nạp dữ liệu mẫu
"""
from __future__ import annotations

import sqlite3
import sys
from pathlib import Path

from app.chung import bo_sung_csdl, cau_hinh
from app.chung.ket_noi import NOI_DUNG_KET_NOI_SQL


def tao(duong_dan: Path, du_lieu_mau: bool = True) -> Path:
    duong_dan = Path(duong_dan)
    for duoi in ("", "-wal", "-shm"):
        p = Path(str(duong_dan) + duoi)
        if p.exists():
            p.unlink()
    duong_dan.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(duong_dan), isolation_level=None)
    try:
        conn.executescript(NOI_DUNG_KET_NOI_SQL)
        conn.executescript((cau_hinh.THU_MUC_REPO / "db" / "schema.sql").read_text(encoding="utf-8"))
        bo_sung_csdl.ap_dung(conn)
        if du_lieu_mau:
            conn.executescript((cau_hinh.THU_MUC_REPO / "db" / "seed.sql").read_text(encoding="utf-8"))
        conn.execute("PRAGMA journal_mode = WAL")
    finally:
        conn.close()
    return duong_dan


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")      # bảng mã mặc định của PowerShell không in được tiếng Việt
    tham_so = [a for a in sys.argv[1:] if not a.startswith("--")]
    dich = Path(tham_so[0]) if tham_so else cau_hinh.lay().duong_dan_csdl
    print("Đã tạo", tao(dich, "--khong-mau" not in sys.argv))
