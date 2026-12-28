"""Danh sách đóng quán dùng chung (thiết kế backend 5.4, QT-NV-04)."""
from __future__ import annotations

from datetime import date, timedelta

from app.chung import dong_ho
from app.chung.ket_noi import gia_tri, nhieu

PHUC_VU_BAN_CUOI = "Phục vụ bàn cuối"
VIEC_DONG_QUAN = (PHUC_VU_BAN_CUOI, "Thanh toán bàn cuối", "Chốt ca", "Kiểm kê", "Hủy hàng tươi cuối ngày", "Duyệt và chốt báo cáo")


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


def ca_dang_lam(conn, bay_gio: str, nhan_vien_id: int | None = None, *viec: str) -> list[dict]:
    """Các dòng ca đang làm lúc bay_gio, kể cả ca đã hết giờ mà người đó còn ở lại đóng quán (QT-NV-04):
    phục vụ, bếp, bar có việc "Phục vụ bàn cuối" (hoặc `viec`) và chưa chấm công ra; quản lý ca của ca đóng quán.
    Phần ở lại hết khi chốt báo cáo ngày, chậm nhất 02:00. `o_lai` = 1: ca đã hết giờ, đang ở lại."""
    ngay = dong_ho.ngay_kd_cua(bay_gio)
    con = int(_con_hieu_luc(ngay, bay_gio) and not dong_ho.da_chot_bao_cao(conn, ngay))
    viec = (PHUC_VU_BAN_CUOI, *viec)
    return nhieu(
        conn, "SELECT * FROM (SELECT k.*, v.ma AS ma_vi_tri, k.ket_thuc <= ? AS o_lai,"
              " d.thoi_diem_khoa IS NULL OR d.thoi_diem_khoa > ? AS chua_khoa,"
              " v.ma = 'QUAN_LY_CA' AND c.co_ds_dong_quan = 1 OR ((c.co_ds_dong_quan = 1 OR c.vi_tri_id IS NOT NULL)"
              f" AND EXISTS (SELECT 1 FROM dong_dong_quan l WHERE l.danh_sach_dong_quan_id = d.id AND l.nhan_vien_id = k.nhan_vien_id"
              f" AND l.viec_duoc_giao IN ({','.join('?' for _ in viec)}))"
              " AND NOT EXISTS (SELECT 1 FROM cham_cong r WHERE r.phan_ca_id = k.phan_ca_id AND r.gio_ra <= ?)) AS duoc_o_lai"
              " FROM v_phan_ca_khung_gio k JOIN vi_tri v ON v.id = k.vi_tri_id JOIN ca_lam_viec c ON c.ma = k.ca"
              " LEFT JOIN danh_sach_dong_quan d ON d.ngay_kd = k.ngay"
              " WHERE k.bat_dau <= ? AND (? IS NULL OR k.nhan_vien_id = ?))"
              " WHERE NOT o_lai OR (? AND ngay = ? AND chua_khoa AND duoc_o_lai) ORDER BY o_lai, bat_dau DESC",
        (bay_gio, bay_gio, *viec, bay_gio, bay_gio, nhan_vien_id, nhan_vien_id, con, ngay))


def danh_dau_xong(conn, nhan_vien_id: int, viec: str, ngay_kd: str | None = None) -> int:
    ngay = ngay_kd or dong_ho.ngay_kd(conn)
    return conn.execute(
        "UPDATE dong_dong_quan SET gio_xong = ? WHERE nhan_vien_id = ? AND viec_duoc_giao = ? AND gio_xong IS NULL"
        " AND danh_sach_dong_quan_id = (SELECT id FROM danh_sach_dong_quan WHERE ngay_kd = ?)",
        (dong_ho.bay_gio(conn), nhan_vien_id, viec, ngay)).rowcount
