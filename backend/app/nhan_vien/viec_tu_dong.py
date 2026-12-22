"""Việc tự động của nhánh nhân viên (thiết kế backend 6.8)."""
from __future__ import annotations

from datetime import date, timedelta

from app.chung import dong_ho, nhat_ky, xac_thuc
from app.chung.ket_noi import nhieu
from app.chung.viec_tu_dong import viec_dinh_ky


@viec_dinh_ky("nhan_vien.khoa_dong_quan", "Khóa quyền tạm của danh sách đóng quán", luc="02:00")
def khoa_dong_quan(conn, ky: str, nguoi=None) -> dict:
    """QT-NV-04: lúc 02:00 ngày `ky` khóa danh sách của ngày kinh doanh trước."""
    ngay_kd = (date.fromisoformat(ky) - timedelta(days=1)).isoformat()
    gio = f"{ky} 02:00:00"
    so = conn.execute("UPDATE danh_sach_dong_quan SET thoi_diem_khoa = ? WHERE ngay_kd = ? AND thoi_diem_khoa IS NULL",
                      (min(gio, dong_ho.bay_gio(conn)), ngay_kd)).rowcount
    return {"soBanGhi": so, "ngayKd": ngay_kd}


# QT-NV-01: khóa từ ngày nghỉ, tức từ 00:00 của ngày đó
@viec_dinh_ky("nhan_vien.cap_nhat_nghi_viec", "Chuyển nhân viên đến ngày nghỉ việc sang Đã nghỉ", luc="00:00")
def cap_nhat_nghi_viec(conn, ky: str, nguoi=None) -> dict:
    ds = nhieu(conn, "SELECT id, ngay_nghi_viec FROM nhan_vien WHERE trang_thai = 'Đang làm' AND ngay_nghi_viec <= ?", (ky,))
    for nv in ds:
        conn.execute("UPDATE nhan_vien SET trang_thai = 'Đã nghỉ', sua_luc = ? WHERE id = ?", (dong_ho.bay_gio(conn), nv["id"]))
        xac_thuc.khoa_tai_khoan_cua_nhan_vien(conn, nv["id"], f"Nghỉ việc từ {nv['ngay_nghi_viec']}")
        nhat_ky.ghi(conn, None, "nhan_vien", nv["id"], "Đổi trạng thái", {"trang_thai": "Đang làm"},
                    {"trang_thai": "Đã nghỉ"}, "Việc tự động: đến ngày nghỉ việc")
    return {"soBanGhi": len(ds)}
