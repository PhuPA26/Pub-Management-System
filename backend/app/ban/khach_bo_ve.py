"""Khách đi mà không trả tiền (QT-HD-12): đi khi chưa gọi món, hoặc ăn xong bỏ về.

Bỏ về thì phục vụ hoặc thu ngân báo, quản lý ca duyệt. Khi duyệt: món chưa làm trả tồn giữ, món đã làm xuất hao hụt,
số tiền không thu được ghi vào báo cáo thất thoát, order đóng và bàn chờ dọn.
"""
from __future__ import annotations

from app.ban.chung import kiem_khu_cua_ban, lay_ban, order_mo_cua_ban, quan_ly_ca_trong_ca
from app.chung import dong_ho, nhat_ky, thong_bao
from app.chung.ket_noi import gia_tri, giao_dich, mot, nhieu, them
from app.chung.kieu import nguoi as kieu_nguoi
from app.chung.loi import khong_tim_thay, vi_pham, xung_dot
from app.chung.xac_thuc import NguoiGoi, co_mot_quyen
from app.goi_mon import dich_vu as gm
from app.hoa_don.hoa_don_tam import huy_hoa_don_tam

CHUA_LAM = ("Chờ xác nhận", "Chờ làm")


def _order(conn, b: dict) -> dict:
    o = order_mo_cua_ban(conn, b["id"])
    if o is None:
        raise xung_dot(f"Bàn {b['ma']} không có order đang mở", "QT-HD-12")
    return o


def _con_no(conn, order_id: int) -> list[dict]:
    """Các dòng chưa tính tiền đủ, kèm số phần còn nợ."""
    return nhieu(conn, "SELECT d.*, c.so_luong_can_tinh - c.so_luong_da_tinh AS con_no FROM v_dong_order_chua_tinh_tien c"
                       " JOIN v_dong_order d ON d.id = c.dong_order_id WHERE c.don_goi_mon_id = ? ORDER BY d.id", (order_id,))


def _decor_con_no(conn, o: dict) -> tuple[int, int | None]:
    """(phí decor chưa vào hóa đơn đã trả trừ cọc đang giữ, id yêu cầu decor)."""
    y = mot(conn, "SELECT id, phi_decor FROM yeu_cau_decor WHERE dat_ban_id = ? AND trang_thai <> 'Đã hủy'", (o["dat_ban_id"],)) \
        if o["dat_ban_id"] else None
    if y is None or gia_tri(conn, "SELECT 1 FROM hoa_don WHERE yeu_cau_decor_id = ? AND trang_thai = 'Đã thanh toán'", (y["id"],)):
        return 0, None
    coc = gia_tri(conn, "SELECT coalesce(sum(so_tien), 0) FROM phieu_thu_coc WHERE yeu_cau_decor_id = ?"
                        " AND trang_thai = 'Đang giữ'", (y["id"],))
    return max(0, y["phi_decor"] - coc), y["id"]


def _tien_mat(conn, o: dict) -> int:
    return sum(d["con_no"] * d["gia_luc_goi"] for d in _con_no(conn, o["id"]) if d["trang_thai"] not in CHUA_LAM) \
        + _decor_con_no(conn, o)[0]


def _dong_order(conn, o: dict, ly_do_dong: str) -> None:
    conn.execute("UPDATE de_nghi_giam_gia SET trang_thai = 'Đã hủy' WHERE don_goi_mon_id = ? AND trang_thai = 'Chờ duyệt'", (o["id"],))
    conn.execute("UPDATE don_goi_mon SET trang_thai = 'Đã đóng', ly_do_dong = ?, thoi_diem_dong = ?, phien_ban = phien_ban + 1"
                 " WHERE id = ?", (ly_do_dong, dong_ho.bay_gio(conn), o["id"]))


def khach_di(conn, ng: NguoiGoi, ma: str, ly_do: str) -> dict:
    from app.ban.dich_vu_ban import ban
    b = lay_ban(conn, ma)
    kiem_khu_cua_ban(conn, ng, b)
    with giao_dich(conn):
        o = _order(conn, b)
        if _con_no(conn, o["id"]):
            raise vi_pham("QT-HD-12", "Bàn còn món chưa tính tiền; hủy món nếu khách chưa dùng, hoặc báo khách bỏ về")
        if _decor_con_no(conn, o)[1]:
            raise vi_pham("QT-HD-12", "Phòng còn phí decor chưa thu; lập hóa đơn, hoặc báo khách bỏ về")
        huy_hoa_don_tam(conn, [o["id"]], "Khách đi, chưa gọi món")
        _dong_order(conn, o, "Khách đi, chưa gọi món")
        nhat_ky.ghi(conn, ng, "don_goi_mon", o["id"], "Khách đi, chưa gọi món", ly_do=ly_do)
    return ban(conn, ban_id=b["id"])[0]


def bao(conn, ng: NguoiGoi, ma: str, ly_do: str) -> int:
    b = lay_ban(conn, ma)
    if not co_mot_quyen(conn, ng, "THU_NGAN"):
        kiem_khu_cua_ban(conn, ng, b)
    with giao_dich(conn):
        o = _order(conn, b)
        if not _con_no(conn, o["id"]) and not _decor_con_no(conn, o)[1]:
            raise vi_pham("QT-HD-12", "Bàn không còn món phải tính tiền; dùng Khách đi, chưa gọi món")
        if gia_tri(conn, "SELECT 1 FROM phieu_khach_bo_ve WHERE don_goi_mon_id = ? AND trang_thai = 'Chờ duyệt'", (o["id"],)):
            raise xung_dot("Bàn đã được báo khách bỏ về, đang chờ quản lý ca duyệt", "QT-HD-12")
        id_ = them(conn, "phieu_khach_bo_ve", {"don_goi_mon_id": o["id"], "nguoi_bao_id": ng.nhan_vien_id,
                                               "thoi_diem_bao": dong_ho.bay_gio(conn), "ly_do": ly_do})
        thong_bao.gui(conn, quan_ly_ca_trong_ca(conn), "Chờ duyệt",
                      f"Bàn {b['ma']}: khách bỏ về không trả tiền, còn nợ {_tien_mat(conn, o):,} đ".replace(",", ".") + f" ({ly_do})",
                      "phieu_khach_bo_ve", id_)
        nhat_ky.ghi(conn, ng, "phieu_khach_bo_ve", id_, "Thêm", moi={"order": o["so_order"]}, ly_do=ly_do)
    return id_


def cho_duyet(conn) -> list[dict]:
    kq = []
    for p in nhieu(conn, "SELECT p.*, o.so_order, o.so_khach, o.dat_ban_id, o.thoi_diem_mo, b.ma AS ban, nv.ho_ten FROM phieu_khach_bo_ve p"
                         " JOIN don_goi_mon o ON o.id = p.don_goi_mon_id JOIN ban b ON b.id = o.ban_id"
                         " JOIN nhan_vien nv ON nv.id = p.nguoi_bao_id WHERE p.trang_thai = 'Chờ duyệt' ORDER BY p.id"):
        kq.append({"id": p["id"], "ban": p["ban"], "soOrder": p["so_order"], "soKhach": p["so_khach"], "gioVao": p["thoi_diem_mo"],
                   "lyDo": p["ly_do"], "nguoiBao": kieu_nguoi(p["nguoi_bao_id"], p["ho_ten"]), "thoiDiem": p["thoi_diem_bao"],
                   "soTien": _tien_mat(conn, {"id": p["don_goi_mon_id"], "dat_ban_id": p["dat_ban_id"]})})
    return kq


def _phieu(conn, id_: int) -> dict:
    p = mot(conn, "SELECT * FROM phieu_khach_bo_ve WHERE id = ?", (id_,))
    if p is None:
        raise khong_tim_thay("phiếu khách bỏ về")
    if p["trang_thai"] != "Chờ duyệt":
        raise xung_dot(f"Phiếu đang {p['trang_thai']}", "QT-HD-12")
    return p


def duyet(conn, ng: NguoiGoi, id_: int) -> dict:
    with giao_dich(conn):
        p = _phieu(conn, id_)
        if p["nguoi_bao_id"] == ng.nhan_vien_id:
            raise vi_pham("QT-HD-12", "Không tự duyệt phiếu mình báo")
        o = mot(conn, "SELECT * FROM don_goi_mon WHERE id = ?", (p["don_goi_mon_id"],))
        bay_gio = dong_ho.bay_gio(conn)
        huy_hoa_don_tam(conn, [o["id"]], "Khách bỏ về")
        # Đề nghị hủy đang chờ được phiếu này thay thế. Đề nghị do chính quản lý ca đang duyệt gửi thì không tự xử lý được
        # (QT-BG-04), nên đứng tên người báo khách bỏ về và ghi rõ người gửi ban đầu trong lý do.
        conn.execute("UPDATE huy_mon SET trang_thai = 'Từ chối', nguoi_duyet_id = ?1, thoi_diem_duyet = ?2,"
                     " ly_do_tu_choi = 'Khách bỏ về' || CASE WHEN nguoi_de_nghi_id = ?1 THEN '; quản lý ca tự gửi đề nghị' ELSE '' END,"
                     " nguoi_de_nghi_id = CASE WHEN nguoi_de_nghi_id = ?1 THEN ?3 ELSE nguoi_de_nghi_id END"
                     " WHERE trang_thai = 'Chờ duyệt' AND dong_order_id IN (SELECT id FROM dong_order WHERE don_goi_mon_id = ?4)",
                     (ng.nhan_vien_id, bay_gio, p["nguoi_bao_id"], o["id"]))
        so_tien = _tien_mat(conn, o)
        for d in _con_no(conn, o["id"]):
            if d["trang_thai"] in CHUA_LAM:
                gm.huy_ngay(conn, ng, gm.dong(conn, d["id"]), d["con_no"], "Trước chế biến", "Khách bỏ về")
                continue
            h = them(conn, "huy_mon", {"dong_order_id": d["id"], "so_luong": d["con_no"], "giai_doan": "Sau chế biến",
                                       "ly_do": "Khách bỏ về không trả tiền", "nguoi_de_nghi_id": p["nguoi_bao_id"],
                                       "thoi_diem_de_nghi": bay_gio, "trang_thai": "Chờ duyệt", "cach_xu_ly": "Khách bỏ về"})
            gm.huy_sau_che_bien(conn, ng, mot(conn, "SELECT * FROM huy_mon WHERE id = ?", (h,)))
        yc = _decor_con_no(conn, o)[1]
        if yc:                                           # phòng đã trang trí và khách đã dùng: cọc vào doanh thu
            conn.execute("UPDATE phieu_thu_coc SET trang_thai = 'Đã chuyển doanh thu', ngay_kd_ghi_doanh_thu = ?"
                         " WHERE yeu_cau_decor_id = ? AND trang_thai = 'Đang giữ'", (dong_ho.ngay_kd_cua(bay_gio), yc))
        conn.execute("UPDATE phieu_khach_bo_ve SET trang_thai = 'Đã duyệt', nguoi_duyet_id = ?, thoi_diem_duyet = ?, so_tien = ?"
                     " WHERE id = ?", (ng.nhan_vien_id, bay_gio, so_tien, id_))
        _dong_order(conn, o, "Khách bỏ về không trả tiền")
        thong_bao.gui(conn, [p["nguoi_bao_id"]], "Khách bỏ về", "Quản lý ca đã duyệt khách bỏ về, bàn chờ dọn", "phieu_khach_bo_ve", id_)
        nhat_ky.ghi(conn, ng, "phieu_khach_bo_ve", id_, "Duyệt", moi={"soTien": so_tien})
    return {"trangThai": "Đã duyệt", "soTien": so_tien}


def tu_choi(conn, ng: NguoiGoi, id_: int, ly_do: str) -> dict:
    with giao_dich(conn):
        p = _phieu(conn, id_)
        conn.execute("UPDATE phieu_khach_bo_ve SET trang_thai = 'Từ chối', nguoi_duyet_id = ?, thoi_diem_duyet = ?, ly_do_tu_choi = ?"
                     " WHERE id = ?", (ng.nhan_vien_id, dong_ho.bay_gio(conn), ly_do, id_))
        thong_bao.gui(conn, [p["nguoi_bao_id"]], "Khách bỏ về", f"Quản lý ca không duyệt khách bỏ về: {ly_do}", "phieu_khach_bo_ve", id_)
        nhat_ky.ghi(conn, ng, "phieu_khach_bo_ve", id_, "Từ chối", ly_do=ly_do)
    return {"trangThai": "Từ chối"}
