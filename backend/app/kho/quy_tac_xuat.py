"""Ai lập, ai xác nhận từng loại phiếu xuất (thiết kế backend 9.6–9.10)."""
from __future__ import annotations

from app.chung.xac_thuc import NguoiGoi, co_mot_quyen

LAP = {
    "Trả nhà cung cấp": ("MAY_KHO",),
    "Hủy hàng hỏng": ("MAY_KHO",),
    "Hủy hết hạn": ("MAY_KHO",),
    "Hủy hàng tươi cuối ngày": ("BEP_TRUONG", "DONG_QUAN:Hủy hàng tươi cuối ngày"),
    "Xuất vật tư decor": (),                       # hệ thống lập (lap_phieu_xuat_decor)
}
XAC_NHAN = {
    "Trả nhà cung cấp": ("MAY_KHO",),              # S5: thủ kho tự xác nhận
    "Hủy hàng hỏng": ("QUAN_LY_CA", "CHU_QUAN"),
    "Hủy hết hạn": ("QUAN_LY_CA", "CHU_QUAN"),
    "Hủy hàng tươi cuối ngày": ("QUAN_LY_CA", "DONG_QUAN:Duyệt và chốt báo cáo", "CHU_QUAN"),
    "Xuất vật tư decor": ("QUAN_LY_CA", "CHU_QUAN"),
}
XEM = ("MAY_KHO", "QUAN_LY_CA", "CHU_QUAN", "BEP_TRUONG", "DONG_QUAN:Hủy hàng tươi cuối ngày",
       "DONG_QUAN:Duyệt và chốt báo cáo")


def duoc_lap(conn, loai: str, ng: NguoiGoi) -> bool:
    return bool(LAP[loai]) and co_mot_quyen(conn, ng, *LAP[loai])


def duoc_xac_nhan(conn, loai: str, ng: NguoiGoi) -> bool:
    return co_mot_quyen(conn, ng, *XAC_NHAN[loai])
