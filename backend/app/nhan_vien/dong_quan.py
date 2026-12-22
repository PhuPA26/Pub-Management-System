"""Danh sách đóng quán dùng chung (thiết kế backend 5.4, QT-NV-04)."""
from __future__ import annotations

from datetime import date, timedelta

from app.chung import dong_ho
from app.chung.ket_noi import gia_tri

VIEC_DONG_QUAN = ("Thanh toán bàn cuối", "Chốt ca", "Kiểm kê", "Hủy hàng tươi cuối ngày", "Duyệt và chốt báo cáo")


def _con_hieu_luc(ngay: str, bay_gio: str) -> bool:
    """QT-NV-04: quyền tạm hết chậm nhất 02:00 hôm sau, kể cả khi việc tự động khóa danh sách chưa chạy."""
    return bay_gio < f"{date.fromisoformat(ngay) + timedelta(days=1)} 02:00:00"


def co_ten(conn, nhan_vien_id: int, bay_gio: str) -> bool:
    """Có tên trong danh sách đóng quán còn hiệu lực của ngày kinh doanh hiện tại."""
    return any(co_viec(conn, nhan_vien_id, v, bay_gio) for v in VIEC_DONG_QUAN)


def co_viec(conn, nhan_vien_id: int, viec: str, bay_gio: str) -> bool:
    ngay = dong_ho.ngay_kd_cua(bay_gio)
    if not _con_hieu_luc(ngay, bay_gio):
        return False
    return bool(gia_tri(
        conn, "SELECT 1 FROM danh_sach_dong_quan d JOIN dong_dong_quan l ON l.danh_sach_dong_quan_id = d.id"
              " WHERE d.ngay_kd = ? AND l.nhan_vien_id = ? AND l.viec_duoc_giao = ?"
              " AND (d.thoi_diem_khoa IS NULL OR d.thoi_diem_khoa > ?)", (ngay, nhan_vien_id, viec, bay_gio)))


def danh_dau_xong(conn, nhan_vien_id: int, viec: str, ngay_kd: str | None = None) -> int:
    ngay = ngay_kd or dong_ho.ngay_kd(conn)
    return conn.execute(
        "UPDATE dong_dong_quan SET gio_xong = ? WHERE nhan_vien_id = ? AND viec_duoc_giao = ? AND gio_xong IS NULL"
        " AND danh_sach_dong_quan_id = (SELECT id FROM danh_sach_dong_quan WHERE ngay_kd = ?)",
        (dong_ho.bay_gio(conn), nhan_vien_id, viec, ngay)).rowcount
