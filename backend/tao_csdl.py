"""Tạo quan_nhau.db: db/schema.sql → sql/bo-sung.sql → db/seed.sql → db/mo-ta-mon.sql, bật WAL.

    python tao_csdl.py                 # theo DUONG_DAN_CSDL
    python tao_csdl.py duong/dan.db    # tạo ở chỗ khác
    python tao_csdl.py --khong-mau     # không nạp dữ liệu mẫu
    python tao_csdl.py --ghi-de        # xóa CSDL đang có rồi tạo lại
    python tao_csdl.py --nang-cap      # giữ dữ liệu, đưa CSDL đang có lên định nghĩa mới nhất (tự sao lưu trước)
"""
from __future__ import annotations

import sqlite3
import sys
import time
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


def dien_mo_ta_mon(conn) -> int:
    """Mô tả cho khách của các món mẫu (F1.3.2); chỉ điền món còn trống. Trả số món đã điền."""
    return conn.execute((cau_hinh.THU_MUC_REPO / "db" / "mo-ta-mon.sql").read_text(encoding="utf-8")).rowcount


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
            dien_mo_ta_mon(conn)
            dat_mat_khau_mau(conn)
            bo_sung_csdl.dien_gio_chi_cu(conn)
        conn.execute("PRAGMA journal_mode = WAL")
    finally:
        conn.close()
    return duong_dan


def nang_cap(duong_dan: Path) -> tuple[list[str], Path | None]:
    """Sao lưu ra file .truoc-nang-cap-<giờ>.db rồi nâng cấp tại chỗ. Trả (các thay đổi, file sao lưu)."""
    duong_dan = Path(duong_dan)
    conn = sqlite3.connect(str(duong_dan), isolation_level=None)
    try:
        conn.executescript(NOI_DUNG_KET_NOI_SQL)
        ten = f"{duong_dan.stem}.truoc-nang-cap-{time.strftime('%Y%m%d-%H%M%S')}"
        sao_luu, lan = duong_dan.with_name(f"{ten}.db"), 1
        while sao_luu.exists():          # chạy hai lần trong một giây: không ghi đè bản sao lưu của lần trước
            lan += 1
            sao_luu = duong_dan.with_name(f"{ten}-{lan}.db")
        dich = sqlite3.connect(str(sao_luu))
        try:
            conn.backup(dich)
        finally:
            dich.close()
        da_doi = bo_sung_csdl.nang_cap(conn)
        if not conn.execute("SELECT 1 FROM mon WHERE mo_ta IS NOT NULL").fetchone() and (so := dien_mo_ta_mon(conn)):
            da_doi.append(f"điền mô tả cho {so} món mẫu")
    finally:
        conn.close()
    if not da_doi:                       # không có gì để đổi thì không để lại file thừa
        sao_luu.unlink()
        return [], None
    return da_doi, sao_luu


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")      # bảng mã mặc định của PowerShell không in được tiếng Việt
    tham_so = [a for a in sys.argv[1:] if not a.startswith("--")]
    dich = Path(tham_so[0]) if tham_so else cau_hinh.lay().duong_dan_csdl
    if "--nang-cap" in sys.argv:
        if not Path(dich).exists():
            sys.exit(f"Không có {dich} để nâng cấp.")
        da_doi, sao_luu = nang_cap(dich)
        print("\n".join(da_doi) + f"\nĐã nâng cấp {dich}; bản trước khi đổi: {sao_luu}" if da_doi else f"{dich} đã mới nhất.")
        sys.exit()
    if Path(dich).exists() and Path(dich).stat().st_size and "--ghi-de" not in sys.argv:
        sys.exit(f"Đã có {dich}. Tạo lại sẽ xóa hết dữ liệu trong đó; thêm --ghi-de để xác nhận.")
    print("Đã tạo", tao(dich, "--khong-mau" not in sys.argv))
