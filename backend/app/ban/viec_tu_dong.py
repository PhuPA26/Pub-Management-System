"""Việc quét của F1.1 (thiết kế CSDL mục 8): nhả đặt bàn quá giờ, giữ bàn khi tới mốc, hủy đặt phòng quá hạn cọc,
báo phòng VIP có cọc quá giờ, báo decor chưa xong."""
from __future__ import annotations

from app.ban.chung import quan_ly_ca_trong_ca, tham_so
from app.chung import dong_ho, thong_bao
from app.chung.ket_noi import gia_tri, nhieu
from app.chung.viec_tu_dong import viec_quet


@viec_quet("ban.dat_ban", "Nhả và giữ bàn theo đặt trước, hủy đặt phòng quá hạn cọc")
def quet_dat_ban(conn, bay_gio: str, nguoi=None) -> dict:
    giu = tham_so(conn, "PHUT_GIU_DAT_BAN", 15)
    giu_vip = tham_so(conn, "PHUT_GIU_PHONG_VIP_CO_COC", 60)
    kq = {"khongDen": [], "giuBan": [], "huyQuaHanCoc": [], "baoVipQuaGio": [], "baoDecorTre": []}
    # Hủy đặt phòng quá hạn cọc (QT-BG-11)
    for y in nhieu(conn, "SELECT y.id, y.so_phieu, y.dat_ban_id FROM yeu_cau_decor y JOIN dat_ban d ON d.id = y.dat_ban_id"
                         " WHERE y.trang_thai = 'Chờ cọc' AND y.han_coc < ? AND d.trang_thai = 'Chờ đến'", (bay_gio,)):
        from app.ban.dich_vu_dat_ban import huy
        huy(conn, None, y["dat_ban_id"], "Quá hạn đặt cọc decor", "Hệ thống")
        kq["huyQuaHanCoc"].append(y["so_phieu"])
    # Bàn thường quá giờ hẹn + 15 phút: Không đến, nhả bàn (QT-BG-02)
    for d in nhieu(conn, "SELECT d.id, d.so_phieu, d.ban_id FROM v_dat_ban d WHERE d.trang_thai = 'Chờ đến'"
                         " AND d.loai = 'Đặt trước' AND d.loai_ban = 'Thường' AND datetime(d.gio_hen, '+' || ? || ' minutes') < ?",
                   (int(giu), bay_gio)):
        conn.execute("UPDATE dat_ban SET trang_thai = 'Không đến' WHERE id = ?", (d["id"],))
        conn.execute("UPDATE ban SET trang_thai = 'Trống' WHERE id = ? AND trang_thai = 'Đã đặt'", (d["ban_id"],))
        kq["khongDen"].append(d["so_phieu"])
    # Tới mốc giữ: bàn Trống → Đã đặt. Phòng có decor từ giờ bắt đầu chuẩn bị (chan_tu), bàn thường giờ hẹn − 15 phút
    for d in nhieu(conn, "SELECT d.id, d.so_phieu, d.ban_id, d.gio_hen, d.chan_tu, d.loai_ban FROM v_dat_ban d"
                         " JOIN ban b ON b.id = d.ban_id WHERE d.trang_thai = 'Chờ đến' AND b.trang_thai = 'Trống'"
                         " AND d.loai = 'Đặt trước'"):
        moc = d["chan_tu"] if d["chan_tu"] and d["chan_tu"] < d["gio_hen"] else dong_ho.cong_phut(d["gio_hen"], -giu)
        het = dong_ho.cong_phut(d["gio_hen"], giu_vip if d["loai_ban"] == "VIP" else giu)
        if moc <= bay_gio < het:
            conn.execute("UPDATE ban SET trang_thai = 'Đã đặt' WHERE id = ?", (d["ban_id"],))
            kq["giuBan"].append(d["so_phieu"])
    # Phòng VIP có cọc quá giờ hẹn + 60 phút: báo quản lý ca liên hệ khách (không tự hủy)
    for d in nhieu(conn, "SELECT d.id, d.so_phieu, d.ten_khach, d.sdt_khach FROM v_dat_ban d WHERE d.trang_thai = 'Chờ đến'"
                         " AND d.loai_ban = 'VIP' AND datetime(d.gio_hen, '+' || ? || ' minutes') < ?", (int(giu_vip), bay_gio)):
        if thong_bao.gui(conn, quan_ly_ca_trong_ca(conn), "Khách chưa đến",
                         f"{d['so_phieu']}: {d['ten_khach']} ({d['sdt_khach']}) quá giờ hẹn {int(giu_vip)} phút; liên hệ"
                         " khách rồi xác nhận Không đến", "dat_ban", d["id"], mot_lan_moi_ngay=True):
            kq["baoVipQuaGio"].append(d["so_phieu"])
    # Decor tới giờ phải xong mà chưa hoàn tất: báo đỏ (QT-BG-12)
    for y in nhieu(conn, "SELECT y.id, y.so_phieu, b.ma FROM yeu_cau_decor y JOIN dat_ban d ON d.id = y.dat_ban_id"
                         " LEFT JOIN ban b ON b.id = d.ban_id WHERE y.trang_thai IN ('Đã xác nhận', 'Đang làm')"
                         " AND y.gio_phai_xong <= ?", (bay_gio,)):
        if thong_bao.gui(conn, quan_ly_ca_trong_ca(conn), "Decor trễ",
                         f"Decor {y['ma']} ({y['so_phieu']}) chưa hoàn tất, khách sắp đến", "yeu_cau_decor", y["id"],
                         mot_lan_moi_ngay=True):
            kq["baoDecorTre"].append(y["so_phieu"])
    kq["soBanGhi"] = sum(len(v) for v in kq.values() if isinstance(v, list))
    return kq
