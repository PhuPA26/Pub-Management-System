"""Đồng hồ hệ thống: một nguồn giờ duy nhất là view v_bay_gio (thiết kế backend 6.2)."""
from __future__ import annotations

from datetime import date, datetime, timedelta

from .ket_noi import gia_tri, mot

DINH_DANG = "%Y-%m-%d %H:%M:%S"
THU = ["Thứ Hai", "Thứ Ba", "Thứ Tư", "Thứ Năm", "Thứ Sáu", "Thứ Bảy", "Chủ nhật"]


def bay_gio(conn) -> str:
    return gia_tri(conn, "SELECT bay_gio FROM v_bay_gio")


def ngay_kd(conn, thoi_diem: str | None = None) -> str:
    """Ngày kinh doanh chứa thoi_diem (06:00 đến 05:59 hôm sau)."""
    if thoi_diem is None:
        return gia_tri(conn, "SELECT ngay_kd FROM v_bay_gio")
    return ngay_kd_cua(thoi_diem)


def ngay_kd_cua(thoi_diem: str) -> str:
    return (doc(thoi_diem) - timedelta(hours=6)).date().isoformat()


def khoang_ngay_kd(ngay: str) -> tuple[str, str]:
    d = date.fromisoformat(ngay)
    return f"{d} 06:00:00", f"{d + timedelta(days=1)} 05:59:59"


def doc(thoi_diem: str) -> datetime:
    return datetime.strptime(thoi_diem[:19], DINH_DANG)


def viet(t: datetime) -> str:
    return t.strftime(DINH_DANG)


def cong_phut(thoi_diem: str, phut: float) -> str:
    return viet(doc(thoi_diem) + timedelta(minutes=phut))


def so_phut(tu: str, den: str) -> int:
    """Số phút giữa hai thời điểm, tính theo phút đồng hồ (bỏ giây) như bảng công."""
    return int((doc(den[:16] + ":00") - doc(tu[:16] + ":00")).total_seconds() // 60)


def da_chot_bao_cao(conn, ngay: str) -> bool:
    """QT-NV-04, QT-BC-04: báo cáo của ngày kinh doanh đã chốt (tính đến giờ hiện tại của hệ thống)."""
    from .ket_noi import gia_tri
    return bool(gia_tri(conn, "SELECT 1 FROM bao_cao_ngay WHERE ngay_kd = ? AND trang_thai = 'Đã chốt' AND thoi_diem_chot <= ?",
                        (ngay, bay_gio(conn))))


def so_giay(tu: str, den: str) -> int:
    return int((doc(den) - doc(tu)).total_seconds())


def thu_hai(ngay: str) -> str:
    d = date.fromisoformat(ngay)
    return (d - timedelta(days=d.weekday())).isoformat()


def ten_thu(ngay: str) -> str:
    return THU[date.fromisoformat(ngay).weekday()]


def dat_moc(conn, gio_gia_lap: str | None) -> None:
    """Đặt mốc giả lập. Giờ giả lập = mốc + (giờ thật hiện tại − giờ thật lúc đặt)."""
    if gio_gia_lap:
        gio_gia_lap = viet(doc(gio_gia_lap))
    conn.execute(
        "UPDATE dong_ho_he_thong SET moc_gia_lap = ?, "
        "moc_thuc = CASE WHEN ? IS NULL THEN NULL ELSE datetime('now', 'localtime') END WHERE id = 1",
        (gio_gia_lap, gio_gia_lap),
    )


def moc_tiep_tuc(conn, gio_gia_lap: str | None) -> str | None:
    """Mốc giả lập khi khởi động: CSDL đang dùng dở thì chạy tiếp từ lúc tắt (mốc do ghi_moc lưu lại).

    Quay về đúng GIO_GIA_LAP thì giờ lùi lại trước dữ liệu đã ghi, không đổi được người trực máy.
    """
    if not gio_gia_lap:
        return None
    moc = gia_tri(conn, "SELECT moc_gia_lap FROM dong_ho_he_thong WHERE id = 1 AND moc_thuc IS NOT NULL")
    dau = viet(doc(gio_gia_lap))
    return max(dau, cong_phut(moc, 1)) if moc and moc > dau else dau


def ghi_moc(conn) -> None:
    """Dời mốc giả lập về hiện tại, không đổi giờ đang chạy; gọi ở mỗi vòng việc nền."""
    if gia_tri(conn, "SELECT moc_gia_lap FROM dong_ho_he_thong WHERE id = 1"):
        dat_moc(conn, bay_gio(conn))


def thong_tin(conn) -> dict:
    d = mot(conn, "SELECT moc_gia_lap, moc_thuc FROM dong_ho_he_thong WHERE id = 1")
    t = mot(conn, "SELECT bay_gio, ngay_kd FROM v_bay_gio")
    return {
        "bayGio": t["bay_gio"], "ngayKd": t["ngay_kd"], "thu": ten_thu(t["bay_gio"][:10]),
        "gioGiaLap": d["moc_gia_lap"] is not None,
        "mocGiaLap": d["moc_gia_lap"], "mocThuc": d["moc_thuc"],
    }
