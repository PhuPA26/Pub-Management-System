"""Việc quét của F1.1 (thiết kế CSDL mục 8): nhả đặt bàn quá giờ, giữ bàn khi tới mốc, hủy đặt phòng quá hạn cọc,
báo phòng VIP có cọc quá giờ, báo decor chưa xong."""
from __future__ import annotations

from app.ban.chung import nha_ban, quan_ly_ca_trong_ca, tham_so, thu_ngan_trong_ca
from app.chung import dong_ho, nhat_ky, thong_bao
from app.chung.ket_noi import gia_tri, nhieu
from app.chung.viec_tu_dong import viec_quet


@viec_quet("ban.dat_ban", "Nhả và giữ bàn theo đặt trước, hủy đặt phòng quá hạn cọc")
def quet_dat_ban(conn, bay_gio: str, nguoi=None) -> dict:
    giu = tham_so(conn, "PHUT_GIU_DAT_BAN", 15)
    giu_vip = tham_so(conn, "PHUT_GIU_PHONG_VIP_CO_COC", 60)
    kq = {"khongDen": [], "giuBan": [], "huyQuaHanCoc": [], "baoVipQuaGio": [], "baoDecorTre": [], "baoBanChuaTrong": [], "baoChuaBuCoc": []}
    # Hủy đặt phòng quá hạn cọc (QT-BG-11)
    from app.ban.dich_vu_dat_ban import CO_COC, huy
    for y in nhieu(conn, "SELECT y.id, y.so_phieu, y.dat_ban_id, (SELECT ma FROM ban WHERE id = d.ban_id) AS ban"
                         " FROM yeu_cau_decor y JOIN dat_ban d ON d.id = y.dat_ban_id"
                         " WHERE y.trang_thai = 'Chờ cọc' AND y.han_coc < ? AND d.trang_thai = 'Chờ đến'"
                         f" AND NOT {CO_COC}", (bay_gio,)):
        huy(conn, None, y["dat_ban_id"], "Quá hạn đặt cọc decor", "Hệ thống")
        thong_bao.gui(conn, quan_ly_ca_trong_ca(conn), "Hủy quá hạn cọc",
                      f"{y['so_phieu']} phòng {y['ban']}: quá hạn đặt cọc, yêu cầu decor và đặt phòng đã tự hủy", "dat_ban", y["dat_ban_id"])
        kq["huyQuaHanCoc"].append(y["so_phieu"])
    # Đổi gói sau khi cọc mà chưa thu bù: quán đang giữ tiền của khách nên không tự hủy, báo quản lý ca
    for y in nhieu(conn, "SELECT y.id, y.so_phieu FROM yeu_cau_decor y JOIN dat_ban d ON d.id = y.dat_ban_id"
                         f" WHERE y.trang_thai = 'Chờ cọc' AND y.han_coc < ? AND d.trang_thai = 'Chờ đến' AND {CO_COC}", (bay_gio,)):
        if thong_bao.gui(conn, quan_ly_ca_trong_ca(conn), "Thu bù cọc", f"{y['so_phieu']} đã tới giờ chuẩn bị decor mà chưa thu"
                         " đủ cọc của gói mới; liên hệ khách", "yeu_cau_decor", y["id"], mot_lan_moi_ngay=True):
            kq["baoChuaBuCoc"].append(y["so_phieu"])
    # Bàn thường, và phòng VIP không có cọc, quá giờ hẹn + 15 phút: Không đến, nhả bàn (QT-BG-02)
    for d in nhieu(conn, "SELECT d.id, d.so_phieu, d.ban_id FROM v_dat_ban d WHERE d.trang_thai = 'Chờ đến'"
                         f" AND d.loai = 'Đặt trước' AND NOT (d.loai_ban = 'VIP' AND {CO_COC})"
                         " AND datetime(d.gio_hen, '+' || ? || ' minutes') < ?", (int(giu), bay_gio)):
        conn.execute("UPDATE dat_ban SET trang_thai = 'Không đến' WHERE id = ?", (d["id"],))
        nhat_ky.ghi(conn, None, "dat_ban", d["id"], "Không đến", ly_do="Hệ thống: quá giờ giữ bàn")
        nha_ban(conn, None, d["ban_id"], f"Hệ thống: {d['so_phieu']} quá giờ giữ bàn")
        kq["khongDen"].append(d["so_phieu"])
    # Tới mốc giữ: bàn Trống → Đã đặt. Phòng có decor từ giờ bắt đầu chuẩn bị (chan_tu), bàn thường giờ hẹn − 15 phút
    for d in nhieu(conn, "SELECT d.id, d.so_phieu, d.ban_id, d.gio_hen, d.chan_tu, d.loai_ban, b.ma AS ban, b.trang_thai AS tt_ban,"
                         f" {CO_COC} AS co_coc FROM v_dat_ban d"
                         " JOIN ban b ON b.id = d.ban_id WHERE d.trang_thai = 'Chờ đến' AND b.trang_thai <> 'Đã đặt'"
                         " AND d.loai = 'Đặt trước'"):
        moc = d["chan_tu"] if d["chan_tu"] and d["chan_tu"] < d["gio_hen"] else dong_ho.cong_phut(d["gio_hen"], -giu)
        het = dong_ho.cong_phut(d["gio_hen"], giu_vip if d["loai_ban"] == "VIP" and d["co_coc"] else giu)
        if moc <= bay_gio < het and d["tt_ban"] != "Trống":         # bàn còn khách: báo người được xếp bàn đó đổi bàn
            nhan = quan_ly_ca_trong_ca(conn) if d["loai_ban"] == "VIP" else thu_ngan_trong_ca(conn, "Phụ trách bàn", "Cả hai")
            if thong_bao.gui(conn, nhan, "Bàn đặt chưa trống", f"{d['so_phieu']} hẹn {d['gio_hen'][11:16]} ở {d['ban']} nhưng bàn"
                             f" đang {d['tt_ban'].lower()}; đổi bàn cho khách đặt", "dat_ban", d["id"], mot_lan_moi_ngay=True):
                kq["baoBanChuaTrong"].append(d["so_phieu"])
        elif moc <= bay_gio < het:
            conn.execute("UPDATE ban SET trang_thai = 'Đã đặt' WHERE id = ?", (d["ban_id"],))
            nhat_ky.ghi(conn, None, "ban", d["ban_id"], "Đổi trạng thái", {"trang_thai": "Trống"}, {"trang_thai": "Đã đặt"},
                        ly_do=f"Hệ thống: giữ bàn cho {d['so_phieu']}")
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
