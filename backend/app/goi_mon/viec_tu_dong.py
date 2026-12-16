"""Việc quét của F1.2 (thiết kế CSDL mục 8): báo món trễ hạn ra món, báo dòng QR chờ xác nhận lâu."""
from __future__ import annotations

from app.ban.chung import quan_ly_ca_trong_ca, tham_so
from app.chung import dong_ho, thong_bao
from app.chung.ket_noi import nhieu
from app.chung.viec_tu_dong import viec_quet


@viec_quet("goi_mon.bao_tre", "Báo quản lý ca món trễ hạn ra món và dòng QR chờ xác nhận lâu")
def bao_tre(conn, bay_gio: str, nguoi=None) -> dict:
    qlc = quan_ly_ca_trong_ca(conn)
    tre, qr = [], []
    for d in nhieu(conn, "SELECT d.id, m.ten, b.ma FROM dong_order d JOIN mon m ON m.id = d.mon_id"
                         " JOIN don_goi_mon o ON o.id = d.don_goi_mon_id JOIN ban b ON b.id = o.ban_id"
                         " WHERE o.trang_thai = 'Đang mở' AND d.trang_thai IN ('Chờ làm', 'Đang làm') AND d.han_ra_mon < ?",
                   (bay_gio,)):
        if thong_bao.gui(conn, qlc, "Món trễ", f"Bàn {d['ma']}: {d['ten']} quá hạn ra món", "dong_order", d["id"],
                         mot_lan_moi_ngay=True):
            tre.append(d["id"])
    moc = dong_ho.cong_phut(bay_gio, -tham_so(conn, "PHUT_CHO_XAC_NHAN_QR", 5))
    for d in nhieu(conn, "SELECT d.id, m.ten, b.ma FROM dong_order d JOIN mon m ON m.id = d.mon_id"
                         " JOIN don_goi_mon o ON o.id = d.don_goi_mon_id JOIN ban b ON b.id = o.ban_id"
                         " WHERE o.trang_thai = 'Đang mở' AND d.trang_thai = 'Chờ xác nhận' AND d.thoi_diem_goi <= ?", (moc,)):
        if thong_bao.gui(conn, qlc, "QR chờ lâu", f"Bàn {d['ma']}: {d['ten']} gọi qua QR chưa được xác nhận", "dong_order",
                         d["id"], mot_lan_moi_ngay=True):
            qr.append(d["id"])
    return {"monTre": tre, "qrChoLau": qr, "soBanGhi": len(tre) + len(qr)}
