"""Tạo quan_nhau.db: db/schema.sql → sql/bo-sung.sql → db/seed.sql, bật WAL.

    python tao_csdl.py                 # theo DUONG_DAN_CSDL
    python tao_csdl.py duong/dan.db    # tạo ở chỗ khác
    python tao_csdl.py --khong-mau     # không nạp dữ liệu mẫu
"""
from __future__ import annotations

import sqlite3
import sys
from pathlib import Path

from app.chung import bo_sung_csdl, cau_hinh, mat_khau
from app.chung.ket_noi import NOI_DUNG_KET_NOI_SQL


def dat_mat_khau_mau(conn) -> None:
    """Dữ liệu mẫu chỉ ghi chỗ giữ chỗ CHUA_DAT_MAT_KHAU, CHUA_DAT_PIN (seed.sql). Đặt mật khẩu và PIN mẫu
    (MAT_KHAU_MAU, PIN_MAU) để đăng nhập được khi demo. Mọi tài khoản mẫu dùng chung một giá trị băm cho nhanh;
    tài khoản tạo sau qua F1.0.2 có muối riêng."""
    ch = cau_hinh.lay()
    mk, pin = mat_khau.bam(ch.mat_khau_mau), mat_khau.bam(ch.pin_mau)
    conn.execute("UPDATE tai_khoan SET mat_khau_bam = ? WHERE mat_khau_bam = 'CHUA_DAT_MAT_KHAU'", (mk,))
    conn.execute("UPDATE tai_khoan SET ma_pin_bam = ? WHERE ma_pin_bam = 'CHUA_DAT_PIN'", (pin,))
    conn.execute("UPDATE tai_khoan_khach SET mat_khau_bam = ? WHERE mat_khau_bam = 'CHUA_DAT_MAT_KHAU'", (mk,))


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
            dat_mat_khau_mau(conn)
        conn.execute("PRAGMA journal_mode = WAL")
    finally:
        conn.close()
    return duong_dan


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")      # bảng mã mặc định của PowerShell không in được tiếng Việt
    tham_so = [a for a in sys.argv[1:] if not a.startswith("--")]
    dich = Path(tham_so[0]) if tham_so else cau_hinh.lay().duong_dan_csdl
    print("Đã tạo", tao(dich, "--khong-mau" not in sys.argv))
