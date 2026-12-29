"""F1.5 Hóa đơn và thanh toán (thiết kế CSDL 7.6–7.8, 7.12, 7.14; QT-HD-01…11).

Thanh toán: ứng dụng ghi khoản thanh toán rồi đổi hóa đơn sang Đã thanh toán bằng câu lệnh có điều kiện phiên bản;
xuất kho theo định mức, tích điểm, dùng voucher, trừ cọc, đóng order đều do trigger trg_hoa_don_sau_thanh_toan làm.
"""
from __future__ import annotations

from app.ban.chung import mon_chua_ra, quan_ly_ca_trong_ca, tham_so, thu_ngan_trong_ca
from app.chung import dong_ho, nhat_ky, so_chung_tu, thong_bao
from app.chung.ket_noi import gia_tri, giao_dich, mot, nhieu, them
from app.chung.kieu import bo_dau, che_sdt, mau_like
from app.chung.kieu import nguoi as kieu_nguoi
from app.chung.loi import khong_du_quyen, khong_hop_le, khong_tim_thay, vi_pham, xung_dot
from app.chung.xac_thuc import NguoiGoi, co_mot_quyen
from app.chung.xac_thuc import tu_choi as tu_choi_quyen
from app.hoa_don import tinh_tien
from app.hoa_don.hoa_don_tam import BAN_HOA_DON, huy_hoa_don_tam
from app.khach_hang.dich_vu import chinh_sach_hien_hanh
from app.kho import ton_kho


def ca_thu_tien(conn, ng: NguoiGoi) -> int:
    """Ca ghi nhận tiền: ca đang hiệu lực; ngoài ca (danh sách đóng quán) thì ca cuối của người đó trong ngày kinh doanh."""
    if ng.phan_ca_id:
        return ng.phan_ca_id
    p = gia_tri(conn, "SELECT p.id FROM phan_ca p JOIN ca_lam_viec c ON c.id = p.ca_lam_viec_id WHERE p.nhan_vien_id = ?"
                      " AND p.ngay = ? AND p.trang_thai = 'Hiệu lực' ORDER BY c.gio_bat_dau DESC LIMIT 1",
                (ng.nhan_vien_id, dong_ho.ngay_kd(conn)))
    if p is None:
        raise vi_pham("QT-NV-04", "Bạn không có ca hôm nay để ghi nhận tiền")
    return p


def _ca_con_mo(conn, ng: NguoiGoi) -> int:
    """Ca ghi nhận tiền thu, chi. QT-HD-07: ca đã lập phiếu chốt thì không thu, chi thêm, nếu không tiền lọt ngoài mọi phiếu.
    QT-NV-04: báo cáo ngày đã chốt thì không ghi thêm tiền vào ngày đó."""
    ca = ca_thu_tien(conn, ng)
    so = gia_tri(conn, "SELECT so_phieu FROM phieu_chot_ca WHERE phan_ca_id = ? AND thoi_diem_chot <= ?",
                 (ca, dong_ho.bay_gio(conn)))
    if so:
        raise vi_pham("QT-HD-07", f"Ca của bạn đã chốt (phiếu {so}), không thu chi thêm vào ca này")
    if dong_ho.da_chot_bao_cao(conn, dong_ho.ngay_kd(conn)):
        raise vi_pham("QT-NV-04", "Báo cáo của ngày kinh doanh này đã chốt, không thu chi thêm được")
    return ca


def _chan_hoan_khi_da_chot(conn, ngay_kd: str) -> None:
    """QT-BC-04: phiếu hoàn tính vào ngày kinh doanh của phiếu. Báo cáo ngày đó đã chốt thì khoản hoàn không còn hiện ở đâu."""
    if dong_ho.da_chot_bao_cao(conn, ngay_kd):
        raise vi_pham("QT-BC-04", f"Báo cáo ngày {'/'.join(reversed(ngay_kd.split('-')))} đã chốt, không hoàn tiền vào ngày này được."
                                  " Lập phiếu hoàn mới trong ngày kinh doanh sau")


def _ma_giao_dich(pt: dict, ma: str | None) -> str | None:
    """QT-HD-04: chuyển khoản, thẻ phải có mã giao dịch; chuỗi rỗng hay khoảng trắng coi như chưa nhập."""
    ma = (ma or "").strip() or None
    if pt["bat_buoc_ma_gd"] and not ma:
        raise vi_pham("QT-HD-04", "Chuyển khoản, thẻ phải ghi mã giao dịch")
    return ma


def _hoa_don(conn, h_id: int) -> dict:
    h = mot(conn, "SELECT * FROM v_hoa_don WHERE id = ?", (h_id,))
    if h is None:
        raise khong_tim_thay("hóa đơn")
    return h


# --------------------------------------------------------------------------- F1.5.1, F1.5.2 lập hóa đơn
def ban_cho_thanh_toan(conn) -> list[dict]:
    kq = []
    for o in nhieu(conn, "SELECT o.*, b.ma AS ban, b.trang_thai AS tt_ban FROM don_goi_mon o JOIN ban b ON b.id = o.ban_id"
                         " WHERE o.trang_thai = 'Đang mở' AND b.trang_thai IN ('Chờ thanh toán', 'Đang phục vụ')"
                         " ORDER BY (b.trang_thai <> 'Chờ thanh toán'), (SELECT max(t.thoi_diem) FROM thong_bao t"
                         " WHERE t.loai = 'Chờ thanh toán' AND t.bang_lien_quan = 'don_goi_mon' AND t.ban_ghi_lien_quan_id = o.id),"
                         " o.thoi_diem_mo"):
        tam = nhieu(conn, "SELECT id, so_hoa_don FROM hoa_don WHERE don_goi_mon_id = ? AND trang_thai = 'Tạm'", (o["id"],))
        g = mot(conn, "SELECT * FROM de_nghi_giam_gia WHERE don_goi_mon_id = ? ORDER BY id DESC LIMIT 1", (o["id"],))
        chua_ra = mon_chua_ra(conn, o["id"])
        kq.append({"orderId": o["id"], "soOrder": o["so_order"], "ban": o["ban"], "trangThaiBan": o["tt_ban"],
                   "monChuaRa": chua_ra,
                   "soKhach": o["so_khach"], "gioVao": o["thoi_diem_mo"],
                   "tamTinh": gia_tri(conn, "SELECT coalesce(sum(so_luong_tinh * gia_luc_goi), 0) FROM v_dong_order"
                                            " WHERE don_goi_mon_id = ?", (o["id"],)),
                   "hoaDonTam": [{"id": t["id"], "soHoaDon": t["so_hoa_don"]} for t in tam],
                   "deNghiGiam": {"id": g["id"], "soTienGiam": g["so_tien_giam"], "capDuyet": g["cap_duyet"],
                                  "trangThai": g["trang_thai"], "lyDoTuChoi": g["ly_do_tu_choi"],
                                  "thoiDiem": g["thoi_diem_de_nghi"]} if g else None})
    return kq


def lap(conn, ng: NguoiGoi, order_id: int, tach: list[list[dict]] | None, ma_thanh_vien: str | None, sdt: str | None,
        voucher_id: int | None, khach_cua: int | None = None) -> list[int]:
    with giao_dich(conn):
        if khach_cua is not None:           # lập lại hóa đơn: giữ khách và cách gắn của hóa đơn cũ
            cu = _hoa_don(conn, khach_cua)
            if cu["don_goi_mon_id"] != order_id:
                raise khong_hop_le("Hóa đơn không thuộc order này")
            khach = (cu["tai_khoan_khach_id"], cu["cach_gan_tai_khoan"]) if cu["tai_khoan_khach_id"] else None
        else:
            khach = tinh_tien.tim_khach(conn, ma_thanh_vien, sdt)
        ids = tinh_tien.lap_hoa_don(conn, ng, order_id, tach, khach, voucher_id)
        nhat_ky.ghi(conn, ng, "don_goi_mon", order_id, "Lập hóa đơn tạm", moi={"hoaDon": ids, "voucherId": voucher_id})
    return ids


def gan_khach(conn, ng: NguoiGoi, order_id: int, h_id: int, ma_thanh_vien: str | None, sdt: str | None) -> int:
    if _hoa_don(conn, h_id)["don_goi_mon_id"] != order_id:
        raise khong_hop_le("Hóa đơn không thuộc order này")
    with giao_dich(conn):
        khach = tinh_tien.tim_khach(conn, ma_thanh_vien, sdt)
        tinh_tien.gan_khach(conn, h_id, khach)
        nhat_ky.ghi(conn, ng, "hoa_don", h_id, "Gắn khách" if khach else "Bỏ gắn khách",
                    moi={"taiKhoanKhachId": khach[0]} if khach else None)
    return h_id


def uu_dai(conn, h_id: int) -> dict:
    """Ưu đãi xem được trên màn F1.5.1: chương trình hợp lệ và voucher dùng được của khách đã gắn."""
    h = _hoa_don(conn, h_id)
    bay_gio = dong_ho.bay_gio(conn)
    tam_tinh_order = gia_tri(conn, "SELECT coalesce(sum(so_luong_tinh * gia_luc_goi), 0) FROM v_dong_order"
                                   " WHERE don_goi_mon_id = ?", (h["don_goi_mon_id"],))
    return {"chuongTrinh": [{"id": c["id"], "ma": c["ma"], "ten": c["ten"]}
                            for c in tinh_tien.chuong_trinh_hop_le(conn, bay_gio, tam_tinh_order)],
            "voucher": [{"id": v["id"], "ma": v["ma_voucher"], "loaiGiam": v["loai_giam"], "mucGiam": v["muc_giam"],
                         "giamToiDa": v["giam_toi_da"], "hoaDonToiThieu": v["hoa_don_toi_thieu"],
                         "phamVi": v["ten_nhom"] or v["pham_vi"],
                         "hanDung": v["han_dung"]}
                        for v in tinh_tien.voucher_dung_duoc(conn, h["tai_khoan_khach_id"], h["ngay_kd"])],
            "chiDungVoucherKhiQuetQr": h["cach_gan_tai_khoan"] != "QR"}


def huy(conn, ng: NguoiGoi, h_id: int, ly_do: str) -> None:
    h = _hoa_don(conn, h_id)
    if h["trang_thai"] != "Tạm":
        raise xung_dot(f"Hóa đơn đang {h['trang_thai']}", "QT-HD-05")
    with giao_dich(conn):
        conn.execute("UPDATE voucher SET trang_thai = 'Còn hiệu lực', hoa_don_id = NULL WHERE hoa_don_id = ?", (h_id,))
        conn.execute("UPDATE hoa_don SET trang_thai = 'Đã hủy', ly_do_huy = ?, thoi_diem_huy = ?, phien_ban = phien_ban + 1"
                     " WHERE id = ?", (ly_do, dong_ho.bay_gio(conn), h_id))
        nhat_ky.ghi(conn, ng, "hoa_don", h_id, "Hủy", ly_do=ly_do)


def in_hoa_don(conn, ng: NguoiGoi, h_id: int) -> dict:
    """Tăng số lần in; trả nội dung in khổ 80 mm (F1.5.1 tạm tính, F1.5.3 thanh toán, F1.5.5 in lại)."""
    h = _hoa_don(conn, h_id)
    with giao_dich(conn):
        conn.execute("UPDATE hoa_don SET so_lan_in = so_lan_in + 1 WHERE id = ?", (h_id,))
        if h["so_lan_in"] >= 1 and h["trang_thai"] == "Đã thanh toán":
            nhat_ky.ghi(conn, ng, "hoa_don", h_id, "In lại")
    ct = tinh_tien.chi_tiet(conn, h_id)
    ck = mot(conn, "SELECT * FROM phuong_thuc_tt WHERE ma = 'CK' AND so_tai_khoan IS NOT NULL")
    return {**ct, "tieuDe": "HÓA ĐƠN THANH TOÁN" if h["trang_thai"] == "Đã thanh toán" else "HÓA ĐƠN TẠM TÍNH",
            "banIn": "BẢN IN LẠI" if h["so_lan_in"] >= 1 and h["trang_thai"] == "Đã thanh toán" else None,
            "chuyenKhoan": _qr_ck(ck, h["so_hoa_don"], h["tong_phai_tra"]) if ck and h["trang_thai"] == "Tạm" else None}


def _qr_ck(ck: dict, so_hoa_don: str, so_tien: int) -> dict:
    noi_dung = (ck["mau_noi_dung_ck"] or "{so_hoa_don}").replace("{so_hoa_don}", so_hoa_don)
    return {"nganHang": ck["ngan_hang"], "soTaiKhoan": ck["so_tai_khoan"], "chuTaiKhoan": ck["chu_tai_khoan"],
            "soTien": so_tien, "noiDung": noi_dung,
            "chuoiQr": f"{ck['ngan_hang']}|{ck['so_tai_khoan']}|{so_tien}|{noi_dung}"}


# --------------------------------------------------------------------------- F1.5.3 thanh toán (7.7)
def thanh_toan(conn, ng: NguoiGoi, h_id: int, phien_ban: int, khoan: list[dict]) -> dict:
    h = _hoa_don(conn, h_id)
    if h["trang_thai"] != "Tạm":
        raise xung_dot(f"Hóa đơn đang {h['trang_thai']}", "QT-HD-04")
    tong = sum(k["so_tien"] for k in khoan)
    if tong != h["tong_phai_tra"]:
        raise vi_pham("QT-HD-04", f"Tổng các khoản {tong:,} khác tổng phải trả {h['tong_phai_tra']:,}".replace(",", "."))
    with giao_dich(conn):
        bay_gio = dong_ho.bay_gio(conn)
        ca = _ca_con_mo(conn, ng)
        canh_bao = []
        for k in khoan:
            # Gửi cả hai mà lệch nhau thì tiền ghi sai phương thức, lệch két khi chốt ca (QT-HD-07)
            if (k.get("phuong_thuc_tt_id") is None) == (k.get("ma") is None):
                raise khong_hop_le("Mỗi khoản thanh toán gửi đúng một trong hai: phuongThucTtId hoặc ma")
            pt = mot(conn, "SELECT * FROM phuong_thuc_tt WHERE id = ? OR ma = ?", (k.get("phuong_thuc_tt_id"), k.get("ma")))
            if pt is None or not pt["dang_dung"]:
                raise khong_hop_le("Phương thức thanh toán không có hoặc đã ngừng dùng")
            k["ma_giao_dich"] = _ma_giao_dich(pt, k.get("ma_giao_dich"))
            trung = k["ma_giao_dich"] and gia_tri(
                conn, "SELECT group_concat(DISTINCT h.so_hoa_don) FROM khoan_thanh_toan x JOIN hoa_don h ON h.id = x.hoa_don_id"
                      " WHERE x.ma_giao_dich = ? AND x.phuong_thuc_tt_id = ? AND x.hoa_don_id <> ?", (k["ma_giao_dich"], pt["id"], h_id))
            if trung:
                canh_bao.append(f"Mã giao dịch {k['ma_giao_dich']} đã ghi ở hóa đơn {trung}, kiểm tra lại sao kê")
            if pt["la_tien_mat"] and k.get("tien_khach_dua") is None:
                k["tien_khach_dua"] = k["so_tien"]
            them(conn, "khoan_thanh_toan", {"hoa_don_id": h_id, "phuong_thuc_tt_id": pt["id"], "so_tien": k["so_tien"],
                                            "tien_khach_dua": k.get("tien_khach_dua") if pt["la_tien_mat"] else None,
                                            "ma_giao_dich": k.get("ma_giao_dich"), "thoi_diem": bay_gio,
                                            "thu_ngan_id": ng.nhan_vien_id})
        diem = 0
        if h["tai_khoan_khach_id"]:
            cs = chinh_sach_hien_hanh(conn)
            if cs:
                diem = (h["tong_phai_tra"] - h["phi_decor"] + h["tru_coc"]) // cs["so_tien_moi_diem"]
        n = conn.execute("UPDATE hoa_don SET trang_thai = 'Đã thanh toán', thoi_diem_thanh_toan = ?, phan_ca_id = ?, ngay_kd = ?,"
                         " diem_cong = ?, phien_ban = phien_ban + 1 WHERE id = ? AND trang_thai = 'Tạm' AND phien_ban = ?",
                         (bay_gio, ca, dong_ho.ngay_kd_cua(bay_gio), diem, h_id, phien_ban)).rowcount
        if n == 0:
            raise xung_dot("Hóa đơn vừa thay đổi ở máy khác; tải lại rồi thanh toán", "NFR-05")
        nl = [r["nguyen_lieu_id"] for r in nhieu(conn, "SELECT DISTINCT g.nguyen_lieu_id FROM dong_hoa_don dh JOIN giu_ton g"
                                                      " ON g.dong_order_id = dh.dong_order_id WHERE dh.hoa_don_id = ?", (h_id,))]
        if nl:
            ton_kho.sau_khi_doi_ton(conn, nl, "Xuất kho", ng)
        dong = gia_tri(conn, "SELECT trang_thai FROM don_goi_mon WHERE id = ?", (h["don_goi_mon_id"],)) == "Đã đóng"
        if dong and not co_mot_quyen(conn, ng, "THU_NGAN_TT") and not gia_tri(
                conn, "SELECT 1 FROM don_goi_mon WHERE trang_thai = 'Đang mở' AND ngay_kd = ?", (h["ngay_kd"],)):
            from app.nhan_vien import dong_quan
            dong_quan.danh_dau_xong(conn, ng.nhan_vien_id, "Thanh toán bàn cuối", h["ngay_kd"])
        nhat_ky.ghi(conn, ng, "hoa_don", h_id, "Thanh toán", moi={"khoan": khoan, "diemCong": diem})
    kq = tinh_tien.chi_tiet(conn, h_id)
    kq["orderDaDong"] = dong
    kq["canhBao"] = canh_bao
    return kq


# --------------------------------------------------------------------------- F1.5.4 giảm giá ngoài chương trình
def de_nghi_giam_gia(conn, ng: NguoiGoi, order_id: int, d: dict) -> int:
    o = mot(conn, "SELECT * FROM don_goi_mon WHERE id = ?", (order_id,))
    if o is None:
        raise khong_tim_thay("order")
    if o["trang_thai"] != "Đang mở":
        raise xung_dot("Order không còn mở")
    if "khach quen" in " ".join(bo_dau(d["ly_do_chi_tiet"]).split()):
        raise vi_pham("QT-KQ-04", "Không nhận lý do khách quen: ưu đãi cho khách quen dùng voucher trong ví của khách")
    with giao_dich(conn):
        if gia_tri(conn, "SELECT 1 FROM de_nghi_giam_gia WHERE don_goi_mon_id = ? AND trang_thai IN ('Chờ duyệt', 'Đã duyệt')",
                   (order_id,)):
            raise xung_dot("Order đã có đề nghị giảm giá chờ duyệt hoặc đã duyệt")
        tam_tinh = gia_tri(conn, "SELECT coalesce(sum(so_luong_tinh * gia_luc_goi), 0) FROM v_dong_order WHERE don_goi_mon_id = ?",
                           (order_id,))
        if tam_tinh <= 0:
            raise vi_pham("QT-HD-02", "Order chưa có món tính tiền")
        so_tien = tinh_tien.lam_tron(conn, tam_tinh * d["muc_giam"] / 100) if d["loai_giam"] == "%" else int(d["muc_giam"])
        if so_tien <= 0 or so_tien > tam_tinh:
            raise khong_hop_le("Mức giảm không hợp lệ")
        ty_le = round(so_tien * 100 / tam_tinh, 2)
        # so bằng tiền, không so tỷ lệ đã làm tròn 2 số lẻ: 40.001 trên 200.000 là vượt 20%;
        # so cả tỷ lệ đã nhập: làm tròn tiền có thể kéo 20,01% về đúng 20%
        nguong = tham_so(conn, "NGUONG_GIAM_GIA_QLC", 20)
        vuot = so_tien * 100 > tam_tinh * nguong or (d["loai_giam"] == "%" and d["muc_giam"] > nguong)
        cap = "Chủ quán" if vuot else "Quản lý ca"
        id_ = them(conn, "de_nghi_giam_gia", {
            "don_goi_mon_id": order_id, "loai_giam": d["loai_giam"], "muc_giam": d["muc_giam"], "so_tien_giam": so_tien,
            "ty_le_tren_tam_tinh": ty_le, "nhom_ly_do": d["nhom_ly_do"], "ly_do_chi_tiet": d["ly_do_chi_tiet"],
            "nguoi_de_nghi_id": ng.nhan_vien_id, "thoi_diem_de_nghi": dong_ho.bay_gio(conn), "cap_duyet": cap})
        nhan = thong_bao.nguoi_co_vai_tro(conn, "CHU_QUAN") if cap == "Chủ quán" else quan_ly_ca_trong_ca(conn)
        ban = gia_tri(conn, "SELECT ma FROM ban WHERE id = ?", (o["ban_id"],))
        thong_bao.gui(conn, nhan, "Chờ duyệt", f"Bàn {ban} đề nghị giảm {so_tien:,}đ ({ty_le:g}%): {d['ly_do_chi_tiet']}"
                      .replace(",", "."), "de_nghi_giam_gia", id_)
        nhat_ky.ghi(conn, ng, "de_nghi_giam_gia", id_, "Thêm", moi=d)
    return id_


def giam_gia(conn, trang_thai: str | None = "Chờ duyệt") -> list[dict]:
    return [{"id": r["id"], "orderId": r["don_goi_mon_id"], "ban": r["ban"], "loaiGiam": r["loai_giam"], "mucGiam": r["muc_giam"],
             "soTienGiam": r["so_tien_giam"], "tyLeTrenTamTinh": r["ty_le_tren_tam_tinh"], "nhomLyDo": r["nhom_ly_do"],
             "lyDoChiTiet": r["ly_do_chi_tiet"], "nguoiDeNghi": kieu_nguoi(r["nguoi_de_nghi_id"], r["ho_ten"]),
             "thoiDiem": r["thoi_diem_de_nghi"], "capDuyet": r["cap_duyet"], "trangThai": r["trang_thai"],
             "lyDoTuChoi": r["ly_do_tu_choi"]} for r in nhieu(
        conn, "SELECT g.*, b.ma AS ban, nv.ho_ten FROM de_nghi_giam_gia g JOIN don_goi_mon o ON o.id = g.don_goi_mon_id"
              " JOIN ban b ON b.id = o.ban_id JOIN nhan_vien nv ON nv.id = g.nguoi_de_nghi_id"
              + (" WHERE g.trang_thai = ?" if trang_thai else "") + " ORDER BY g.thoi_diem_de_nghi DESC",
        (trang_thai,) if trang_thai else ())]


def duyet_giam_gia(conn, ng: NguoiGoi, id_: int, duyet: bool, ly_do: str | None) -> None:
    g = mot(conn, "SELECT * FROM de_nghi_giam_gia WHERE id = ?", (id_,))
    if g is None:
        raise khong_tim_thay("đề nghị giảm giá")
    if g["trang_thai"] != "Chờ duyệt":
        raise xung_dot(f"Đề nghị đang {g['trang_thai']}")
    if g["cap_duyet"] == "Chủ quán" and not co_mot_quyen(conn, ng, "CHU_QUAN"):
        raise khong_du_quyen("QT-HD-02: giảm giá trên ngưỡng do chủ quán duyệt")
    if g["nguoi_de_nghi_id"] == ng.nhan_vien_id:
        raise vi_pham("QT-HD-02", "Không tự duyệt đề nghị của mình")
    with giao_dich(conn):
        conn.execute("UPDATE de_nghi_giam_gia SET trang_thai = ?, nguoi_duyet_id = ?, thoi_diem_duyet = ?, ly_do_tu_choi = ?"
                     " WHERE id = ?", ("Đã duyệt" if duyet else "Từ chối", ng.nhan_vien_id, dong_ho.bay_gio(conn),
                                       None if duyet else ly_do, id_))
        if duyet:
            huy_hoa_don_tam(conn, [g["don_goi_mon_id"]], "Có giảm giá ngoài chương trình được duyệt")
        thong_bao.gui(conn, [g["nguoi_de_nghi_id"]], "Giảm giá", "Đề nghị giảm giá " + ("đã được duyệt; lập lại hóa đơn"
                                                                                       if duyet else f"bị từ chối: {ly_do}"),
                      "de_nghi_giam_gia", id_)
        nhat_ky.ghi(conn, ng, "de_nghi_giam_gia", id_, "Duyệt" if duyet else "Từ chối", ly_do=ly_do)


# --------------------------------------------------------------------------- F1.5.5 tra cứu
def tra_cuu(conn, so: str | None, ban: str | None, ngay_kd: str | None, phan_ca_id: int | None,
            trang_thai: str | None, ca: str | None = None) -> list[dict]:
    dk, ts = [], []
    if so:
        dk.append("h.so_hoa_don LIKE ? ESCAPE '\\'"); ts.append(mau_like(so.strip()))
    if ban:
        dk.append("b.ma = ?"); ts.append(ban.upper())
    if ngay_kd:
        dk.append("h.ngay_kd = ?"); ts.append(ngay_kd)
    for cot, gt in (("phan_ca_id", phan_ca_id), ("ca", ca)):
        if gt:      # hóa đơn tạm, hủy chưa gắn ca thu tiền: lấy ca của người lập lúc lập
            dk.append(f"EXISTS (SELECT 1 FROM v_phan_ca_khung_gio k WHERE k.{cot} = ? AND (k.phan_ca_id = h.phan_ca_id OR"
                      " (h.phan_ca_id IS NULL AND k.nhan_vien_id = h.nguoi_lap_id AND h.thoi_diem_lap >= k.bat_dau"
                      " AND h.thoi_diem_lap < k.ket_thuc)))"); ts.append(gt)
    if trang_thai:
        dk.append("h.trang_thai = ?"); ts.append(trang_thai)
    return [{"id": r["id"], "soHoaDon": r["so_hoa_don"], "ban": r["ma"], "ngayKd": r["ngay_kd"], "trangThai": r["trang_thai"],
             "tongPhaiTra": r["tong_phai_tra"], "thoiDiemThanhToan": r["thoi_diem_thanh_toan"], "soLanIn": r["so_lan_in"],
             "phanCaId": r["phan_ca_id"], "coHoanTien": bool(r["hoan"])} for r in nhieu(
        conn, "SELECT h.*, b.ma, (SELECT count(*) FROM phieu_hoan_tien p WHERE p.hoa_don_id = h.id) AS hoan FROM v_hoa_don h"
              " JOIN ban b ON b.id = " + BAN_HOA_DON + (" WHERE " + " AND ".join(dk) if dk else "")
              + " ORDER BY h.thoi_diem_lap DESC, h.id DESC", ts)]


# --------------------------------------------------------------------------- F1.5.6 hoàn tiền (7.8)
def _da_ra_ban(dong_order: dict) -> bool:
    return dong_order["trang_thai"] == "Đã phục vụ" or dong_order["thoi_diem_phuc_vu"] is not None


def lap_hoan_tien(conn, ng: NguoiGoi, h_id: int, d: dict) -> int:
    h = _hoa_don(conn, h_id)
    if h["trang_thai"] != "Đã thanh toán":
        raise vi_pham("QT-HD-05", "Chỉ hoàn tiền cho hóa đơn đã thanh toán")
    pt = mot(conn, "SELECT * FROM phuong_thuc_tt WHERE id = ?", (d["phuong_thuc_tt_id"],))
    if pt is None:
        raise khong_hop_le("Phương thức hoàn tiền không hợp lệ", [{"truong": "phuongThucTtId", "message": "Không có phương thức này"}])
    ma_gd = (d.get("ma_giao_dich") or "").strip() or None
    with giao_dich(conn):
        _chan_hoan_khi_da_chot(conn, dong_ho.ngay_kd(conn))
        dong, tong = [], 0
        con = h["tong_cong"] - gia_tri(conn, "SELECT coalesce(sum(so_tien_hoan), 0) FROM phieu_hoan_tien WHERE hoa_don_id = ?"
                                             " AND trang_thai <> 'Từ chối'", (h_id,))
        for i, x in enumerate(d["dong"]):
            dh = mot(conn, "SELECT dh.*, d.gia_luc_goi, d.trang_thai, d.thoi_diem_phuc_vu FROM dong_hoa_don dh"
                           " JOIN dong_order d ON d.id = dh.dong_order_id WHERE dh.id = ? AND dh.hoa_don_id = ?",
                     (x["dong_hoa_don_id"], h_id))
            if dh is None:
                raise khong_hop_le("Dòng không thuộc hóa đơn", [{"truong": f"dong[{i}]", "message": "Không thuộc hóa đơn"}])
            da_tra = dh["so_luong"] * dh["gia_luc_goi"] - dh["giam_gia_phan_bo"] + dh["phu_thu_phan_bo"]
            # QT-HD-04: tiền hoàn làm tròn như hóa đơn; làm tròn lên không được vượt phần còn lại của hóa đơn
            phan = da_tra * x["so_luong"] / dh["so_luong"]
            so_tien = x.get("so_tien") or min(tinh_tien.lam_tron(conn, phan) or int(phan), max(con - tong, 0))
            # QT-HD-06: hệ thống đã ghi là phục vụ thì người lập phiếu không đổi được, nếu không kho cộng lại món đã ra bàn
            da_phuc_vu = _da_ra_ban(dh) or bool(x.get("da_phuc_vu"))
            dong.append({"dong_hoa_don_id": dh["id"], "so_luong": x["so_luong"], "so_tien": so_tien,
                         "da_phuc_vu": int(da_phuc_vu), "hoan_nhap_kho": int(not da_phuc_vu)})
            tong += so_tien
        if tong <= 0:
            raise khong_hop_le("Số tiền hoàn phải lớn hơn 0")
        cap = "Quản lý ca" if dong_ho.ngay_kd(conn) == h["ngay_kd"] else "Chủ quán"
        diem_tru = 0
        if h["tai_khoan_khach_id"] and h["diem_cong"]:
            # theo mức đã dùng để cộng điểm cho hóa đơn này: đổi chính sách ở giữa thì hoàn hết tiền vẫn thu lại đủ điểm (QT-KQ-03)
            cs = chinh_sach_hien_hanh(conn, h["ngay_kd"])
            diem_tru = min(tong // (cs["so_tien_moi_diem"] if cs else 10000), h["diem_cong"],
                           gia_tri(conn, "SELECT diem_hien_co FROM tai_khoan_khach WHERE id = ?", (h["tai_khoan_khach_id"],)))
        bay_gio = dong_ho.bay_gio(conn)
        id_ = them(conn, "phieu_hoan_tien", {
            "so_phieu": so_chung_tu.cap_so(conn, "HT", dong_ho.ngay_kd_cua(bay_gio), "phieu_hoan_tien"), "hoa_don_id": h_id,
            "ngay_kd": dong_ho.ngay_kd_cua(bay_gio), "so_tien_hoan": tong, "phuong_thuc_tt_id": pt["id"],
            "ma_giao_dich": ma_gd if pt["bat_buoc_ma_gd"] else None,
            "ly_do": d["ly_do"], "nguoi_de_nghi_id": ng.nhan_vien_id, "thoi_diem_lap": bay_gio, "cap_duyet": cap,
            "phan_ca_id": ca_thu_tien(conn, ng), "diem_tru": diem_tru})
        for x in dong:
            them(conn, "dong_hoan", {"phieu_hoan_tien_id": id_, **x})
        nhan = thong_bao.nguoi_co_vai_tro(conn, "CHU_QUAN") if cap == "Chủ quán" else quan_ly_ca_trong_ca(conn)
        thong_bao.gui(conn, nhan, "Chờ duyệt", f"Phiếu hoàn tiền {tong:,}đ cho {h['so_hoa_don']}: {d['ly_do']}".replace(",", "."),
                      "phieu_hoan_tien", id_)
        nhat_ky.ghi(conn, ng, "phieu_hoan_tien", id_, "Thêm", moi={**d, "soTien": tong})
    return id_


def chi_tiet_hoan_tien(conn, id_: int) -> dict:
    p = mot(conn, "SELECT p.*, h.so_hoa_don, t.ten AS ten_pt, t.bat_buoc_ma_gd, nv.ho_ten, c.id AS nguoi_chi_id,"
                  " c.ho_ten AS ten_chi FROM phieu_hoan_tien p"
                  " JOIN hoa_don h ON h.id = p.hoa_don_id JOIN phuong_thuc_tt t ON t.id = p.phuong_thuc_tt_id"
                  " JOIN nhan_vien nv ON nv.id = p.nguoi_de_nghi_id LEFT JOIN phan_ca pc ON pc.id = p.phan_ca_id"
                  " LEFT JOIN nhan_vien c ON c.id = pc.nhan_vien_id"
                  " WHERE p.id = ?", (id_,))
    if p is None:
        raise khong_tim_thay("phiếu hoàn tiền")
    return {"id": p["id"], "soPhieu": p["so_phieu"], "hoaDon": {"id": p["hoa_don_id"], "soHoaDon": p["so_hoa_don"]},
            "ngayKd": p["ngay_kd"], "soTienHoan": p["so_tien_hoan"], "phuongThuc": p["ten_pt"], "lyDo": p["ly_do"],
            "nguoiDeNghi": kieu_nguoi(p["nguoi_de_nghi_id"], p["ho_ten"]), "thoiDiemLap": p["thoi_diem_lap"],
            "capDuyet": p["cap_duyet"], "trangThai": p["trang_thai"], "diemTru": p["diem_tru"],
            "maGiaoDich": p["ma_giao_dich"], "canMaGiaoDich": bool(p["bat_buoc_ma_gd"]), "lyDoTuChoi": p["ly_do_tu_choi"],
            "daChi": p["thoi_diem_chi"] is not None, "thoiDiemChi": p["thoi_diem_chi"],
            "nguoiChi": kieu_nguoi(p["nguoi_chi_id"], p["ten_chi"]) if p["thoi_diem_chi"] else None,      # chủ của ca chi tiền
            "dong": [{"dongHoaDonId": r["dong_hoa_don_id"], "mon": r["ten"], "soLuong": r["so_luong"], "soTien": r["so_tien"],
                      "daPhucVu": bool(r["da_phuc_vu"]), "hoanNhapKho": bool(r["hoan_nhap_kho"])} for r in nhieu(
                conn, "SELECT x.*, m.ten FROM dong_hoan x JOIN dong_hoa_don dh ON dh.id = x.dong_hoa_don_id JOIN dong_order d"
                      " ON d.id = dh.dong_order_id JOIN mon m ON m.id = d.mon_id WHERE x.phieu_hoan_tien_id = ?", (id_,))]}


def hoan_tien(conn, trang_thai: str | None) -> list[dict]:
    return [chi_tiet_hoan_tien(conn, r["id"]) for r in nhieu(
        conn, "SELECT id FROM phieu_hoan_tien" + (" WHERE trang_thai = ?" if trang_thai else "") + " ORDER BY id DESC",
        (trang_thai,) if trang_thai else ())]


def _tieu_diem(conn, khach_id: int, so: int) -> None:
    """Trừ diem_con_lai của các dòng Tích theo hạn gần nhất trước (QT-KQ-03)."""
    for r in nhieu(conn, "SELECT id, diem_con_lai FROM giao_dich_diem WHERE tai_khoan_khach_id = ? AND loai = 'Tích'"
                         " AND diem_con_lai > 0 ORDER BY han_diem, id", (khach_id,)):
        if so <= 0:
            break
        lay = min(so, r["diem_con_lai"])
        conn.execute("UPDATE giao_dich_diem SET diem_con_lai = diem_con_lai - ? WHERE id = ?", (lay, r["id"]))
        so -= lay


def chi_hoan_tien(conn, ng: NguoiGoi, id_: int, ma_giao_dich: str | None = None) -> None:
    """QT-HD-05: phiếu đã duyệt thì thu ngân thanh toán chi tiền cho khách, trừ vào ca đang mở của người chi."""
    p = mot(conn, "SELECT * FROM phieu_hoan_tien WHERE id = ?", (id_,))
    if p is None:
        raise khong_tim_thay("phiếu hoàn tiền")
    with giao_dich(conn):
        p = mot(conn, "SELECT * FROM phieu_hoan_tien WHERE id = ?", (id_,))
        if p["trang_thai"] != "Đã duyệt":
            raise xung_dot(f"Phiếu đang {p['trang_thai']}", "QT-HD-05")
        if p["thoi_diem_chi"]:
            raise xung_dot("Phiếu này đã chi tiền cho khách", "QT-HD-05")
        # hoàn qua chuyển khoản, thẻ phải đối chiếu được như lúc thu (QT-HD-04, 05)
        ma = _ma_giao_dich(mot(conn, "SELECT * FROM phuong_thuc_tt WHERE id = ?", (p["phuong_thuc_tt_id"],)),
                           ma_giao_dich or p["ma_giao_dich"])
        conn.execute("UPDATE phieu_hoan_tien SET thoi_diem_chi = ?, phan_ca_id = ?, ma_giao_dich = ?"
                     " WHERE id = ?", (dong_ho.bay_gio(conn), _ca_con_mo(conn, ng), ma, id_))
        nhat_ky.ghi(conn, ng, "phieu_hoan_tien", id_, "Chi tiền", moi={"maGiaoDich": ma})


def duyet_hoan_tien(conn, ng: NguoiGoi, id_: int, duyet: bool, ly_do: str | None = None) -> None:
    p = mot(conn, "SELECT * FROM phieu_hoan_tien WHERE id = ?", (id_,))
    if p is None:
        raise khong_tim_thay("phiếu hoàn tiền")
    if p["trang_thai"] != "Chờ duyệt":
        raise xung_dot(f"Phiếu đang {p['trang_thai']}")
    if p["cap_duyet"] == "Chủ quán" and not co_mot_quyen(conn, ng, "CHU_QUAN"):
        raise khong_du_quyen("QT-HD-05: hoàn tiền quá ngày kinh doanh của hóa đơn do chủ quán duyệt")
    if p["nguoi_de_nghi_id"] == ng.nhan_vien_id:
        raise vi_pham("QT-HD-05", "Không tự duyệt phiếu của mình")
    with giao_dich(conn):
        bay_gio = dong_ho.bay_gio(conn)
        diem_tru = p["diem_tru"]
        kh = gia_tri(conn, "SELECT tai_khoan_khach_id FROM hoa_don WHERE id = ?", (p["hoa_don_id"],))
        if duyet:
            _chan_hoan_khi_da_chot(conn, p["ngay_kd"])
            # QT-KQ-03: khách có thể đã tiêu điểm sau lúc lập phiếu; điểm không đủ thì về 0
            diem_tru = min(diem_tru, gia_tri(conn, "SELECT diem_hien_co FROM tai_khoan_khach WHERE id = ?", (kh,)) or 0)
            # hóa đơn tách: order còn mở nên món có thể đã ra bàn sau lúc lập phiếu, không hoàn nhập kho nữa (QT-HD-06)
            conn.execute("UPDATE dong_hoan SET da_phuc_vu = 1, hoan_nhap_kho = 0 WHERE phieu_hoan_tien_id = ? AND hoan_nhap_kho = 1"
                         " AND EXISTS (SELECT 1 FROM dong_hoa_don dh JOIN dong_order d ON d.id = dh.dong_order_id"
                         " WHERE dh.id = dong_hoan.dong_hoa_don_id AND (d.trang_thai = 'Đã phục vụ' OR d.thoi_diem_phuc_vu IS NOT NULL))", (id_,))
        conn.execute("UPDATE phieu_hoan_tien SET trang_thai = ?, nguoi_duyet_id = ?, thoi_diem_duyet = ?,"
                     " diem_tru = ?, ly_do_tu_choi = ? WHERE id = ?", ("Đã duyệt" if duyet else "Từ chối", ng.nhan_vien_id, bay_gio,
                                                                       diem_tru, None if duyet else ly_do, id_))
        goc = mot(conn, "SELECT so_hoa_don, ngay_kd FROM hoa_don WHERE id = ?", (p["hoa_don_id"],))
        if duyet:
            nl = set()
            for x in nhieu(conn, "SELECT * FROM dong_hoan WHERE phieu_hoan_tien_id = ? AND hoan_nhap_kho = 1", (id_,)):
                dh = mot(conn, "SELECT * FROM dong_hoa_don WHERE id = ?", (x["dong_hoa_don_id"],))
                for g in nhieu(conn, "SELECT * FROM giu_ton WHERE dong_order_id = ?", (dh["dong_order_id"],)):
                    can = round(x["so_luong"] * g["luong_moi_don_vi"], 3)
                    for gd in nhieu(conn, "SELECT ma_lo, -sum(so_luong) AS sl, max(gia_von) AS gia_von FROM giao_dich_kho"
                                          " WHERE dong_hoa_don_id = ? AND nguyen_lieu_id = ? AND loai = 'Xuất bán'"
                                          " GROUP BY ma_lo ORDER BY ma_lo DESC", (dh["id"], g["nguyen_lieu_id"])):
                        lay = round(min(can, gd["sl"]), 3)
                        if lay <= 0:
                            continue
                        conn.execute("INSERT INTO giao_dich_kho (thoi_diem, ngay_kd, nguyen_lieu_id, ma_lo, loai, so_luong, gia_von,"
                                     " dong_hoan_id, nhan_vien_id) VALUES (?, ?, ?, ?, 'Hoàn nhập', ?, ?, ?, ?)",
                                     (bay_gio, dong_ho.ngay_kd_cua(bay_gio), g["nguyen_lieu_id"], gd["ma_lo"], lay,
                                      gd["gia_von"], x["id"], ng.nhan_vien_id))
                        can = round(can - lay, 3)
                        nl.add(g["nguyen_lieu_id"])
            if nl:
                ton_kho.sau_khi_doi_ton(conn, nl, "Nhập hàng", ng)
            if diem_tru:
                them(conn, "giao_dich_diem", {"tai_khoan_khach_id": kh, "thoi_diem": bay_gio, "loai": "Trừ do hoàn tiền",
                                              "so_diem": -diem_tru, "phieu_hoan_tien_id": id_})
                _tieu_diem(conn, kh, diem_tru)
        nhan = {p["nguoi_de_nghi_id"], *(thu_ngan_trong_ca(conn, "Thanh toán", "Cả hai") if duyet else [])}
        thong_bao.gui(conn, nhan, "Hoàn tiền", f"Phiếu {p['so_phieu']} " + ("đã duyệt, chi tiền cho khách"
                                                                                              if duyet else "bị từ chối"
                                                                                              + (f": {ly_do}" if ly_do else "")),
                      "phieu_hoan_tien", id_)
        if duyet and goc["ngay_kd"] < p["ngay_kd"] and dong_ho.da_chot_bao_cao(conn, goc["ngay_kd"]):     # QT-BC-04
            them(conn, "ghi_chu_bao_cao", {
                "ngay_kd": goc["ngay_kd"], "ngay_kd_phat_sinh": p["ngay_kd"], "loai_chung_tu": "Phiếu hoàn tiền",
                "so_chung_tu": p["so_phieu"], "thoi_diem": bay_gio, "nguoi_ghi_id": ng.nhan_vien_id,
                "noi_dung": "Hoàn " + f"{p['so_tien_hoan']:,}đ".replace(",", ".") + f" của hóa đơn {goc['so_hoa_don']}: {p['ly_do']}"})
        nhat_ky.ghi(conn, ng, "phieu_hoan_tien", id_, "Duyệt" if duyet else "Từ chối", ly_do=ly_do)


# --------------------------------------------------------------------------- F1.5.7 thu cọc, F1.5.8 hoàn cọc (7.12)
def coc_cho_thu(conn) -> list[dict]:
    from app.ban.dich_vu_dat_ban import yeu_cau_decor
    return [{**yeu_cau_decor(conn, r["id"]), "datBan": {"soPhieu": r["so_dat"], "tenKhach": r["ten_khach"],
                                                        "sdtKhach": che_sdt(r["sdt_khach"]), "gioHen": r["gio_hen"]}}
            for r in nhieu(conn, "SELECT y.id, d.so_phieu AS so_dat, d.ten_khach, d.sdt_khach, d.gio_hen FROM yeu_cau_decor y"
                                 " JOIN dat_ban d ON d.id = y.dat_ban_id WHERE y.trang_thai = 'Chờ cọc'"
                                 " AND d.trang_thai = 'Chờ đến' ORDER BY y.han_coc")]


def thu_coc(conn, ng: NguoiGoi, y_id: int, phuong_thuc_tt_id: int, ma_giao_dich: str | None) -> int:
    y = mot(conn, "SELECT * FROM yeu_cau_decor WHERE id = ?", (y_id,))
    if y is None:
        raise khong_tim_thay("yêu cầu decor")
    with giao_dich(conn):
        if y["trang_thai"] != "Chờ cọc":
            raise xung_dot(f"Yêu cầu decor đang {y['trang_thai']}", "QT-HD-09")
        bay_gio = dong_ho.bay_gio(conn)
        giu = gia_tri(conn, "SELECT coalesce(sum(so_tien), 0) FROM phieu_thu_coc WHERE yeu_cau_decor_id = ?"
                            " AND trang_thai = 'Đang giữ'", (y_id,))
        thu = y["tien_coc"] - giu          # đổi gói sau khi cọc (QT-BG-11): chỉ thu phần còn thiếu, không xét hạn cọc lần đầu
        if y["han_coc"] < bay_gio and not giu:
            raise vi_pham("QT-BG-11", "Đã quá hạn đặt cọc")
        if gia_tri(conn, "SELECT 1 FROM yc_decor_phu_kien WHERE yeu_cau_decor_id = ? AND trang_thai_duyet = 'Chờ duyệt'", (y_id,)):
            raise vi_pham("QT-BG-10", "Còn phụ kiện ngoài bảng giá chờ chủ quán duyệt giá")
        pt = mot(conn, "SELECT * FROM phuong_thuc_tt WHERE id = ? AND dang_dung = 1", (phuong_thuc_tt_id,))
        if pt is None:
            raise khong_hop_le("Phương thức thanh toán không hợp lệ")
        ma_giao_dich = _ma_giao_dich(pt, ma_giao_dich)
        id_ = them(conn, "phieu_thu_coc", {
            "so_phieu": so_chung_tu.cap_so(conn, "TC", dong_ho.ngay_kd_cua(bay_gio), "phieu_thu_coc"), "yeu_cau_decor_id": y_id,
            "so_tien": thu, "phuong_thuc_tt_id": pt["id"], "ma_giao_dich": ma_giao_dich, "thoi_diem": bay_gio,
            "ngay_kd": dong_ho.ngay_kd_cua(bay_gio), "thu_ngan_id": ng.nhan_vien_id, "phan_ca_id": _ca_con_mo(conn, ng)})
        conn.execute("UPDATE yeu_cau_decor SET trang_thai = 'Đã xác nhận' WHERE id = ?", (y_id,))
        from app.ban.dich_vu_decor import tao_viec_decor
        tao_viec_decor(conn, y_id)
        thong_bao.gui(conn, [y["nguoi_tao_id"]] + quan_ly_ca_trong_ca(conn), "Đã thu cọc",
                      f"{y['so_phieu']} đã thu cọc {thu:,}đ, yêu cầu decor đã xác nhận".replace(",", "."),
                      "yeu_cau_decor", y_id)
        nhat_ky.ghi(conn, ng, "phieu_thu_coc", id_, "Thêm", moi={"yeuCauDecor": y["so_phieu"], "soTien": thu})
    return id_


def lap_hoan_coc(conn, ng: NguoiGoi, t_id: int, phuong_thuc_tt_id: int, ma_giao_dich: str | None) -> int:
    t = mot(conn, "SELECT t.*, d.thoi_diem_huy, d.ben_huy, d.trang_thai AS tt_dat FROM phieu_thu_coc t"
                  " JOIN yeu_cau_decor y ON y.id = t.yeu_cau_decor_id JOIN dat_ban d ON d.id = y.dat_ban_id WHERE t.id = ?", (t_id,))
    if t is None:
        raise khong_tim_thay("phiếu thu cọc")
    ly_do = {"Đã trừ vào hóa đơn": "Cọc đã trừ vào hóa đơn của tiệc, không hoàn",
             "Đã hoàn": "Cọc của phiếu này đã hoàn cho khách rồi",
             "Đã chuyển doanh thu": "Cọc đã chuyển doanh thu vì khách hủy muộn hoặc không đến"}.get(t["trang_thai"])
    if ly_do:
        raise vi_pham("QT-HD-11", ly_do)
    if t["tt_dat"] != "Đã hủy" or t["ben_huy"] == "Hệ thống":
        raise vi_pham("QT-BG-11", "Chỉ hoàn cọc khi khách hoặc quán hủy đặt phòng")
    co = mot(conn, "SELECT id, so_phieu, trang_thai FROM phieu_hoan_coc WHERE phieu_thu_coc_id = ?", (t_id,))
    if co and co["trang_thai"] != "Từ chối":
        raise xung_dot(f"Đã có phiếu hoàn cọc {co['so_phieu']} ({co['trang_thai'].lower()})", "QT-HD-11")
    if phuong_thuc_tt_id != t["phuong_thuc_tt_id"]:
        raise vi_pham("QT-HD-11", "Hoàn bằng đúng phương thức khách đã cọc")
    with giao_dich(conn):
        bay_gio = dong_ho.bay_gio(conn)
        if co:                             # QT-HD-11: phiếu bị từ chối thì lập lại trên chính phiếu đó, gửi duyệt lần nữa
            id_ = co["id"]
            conn.execute("UPDATE phieu_hoan_coc SET trang_thai = 'Chờ duyệt', ma_giao_dich = ?, nguoi_lap_id = ?,"
                         " nguoi_duyet_id = NULL, thoi_diem_duyet = NULL WHERE id = ?", (ma_giao_dich, ng.nhan_vien_id, id_))
        else:
            id_ = them(conn, "phieu_hoan_coc", {
                "so_phieu": so_chung_tu.cap_so(conn, "HCO", dong_ho.ngay_kd_cua(bay_gio), "phieu_hoan_coc"), "phieu_thu_coc_id": t_id,
                # cùng mốc theo phút với _xu_ly_coc_khi_huy; trigger so tới giây
                "thoi_diem_khach_huy": t["thoi_diem_huy"][:16] + ":00", "so_tien": t["so_tien"], "phuong_thuc_tt_id": phuong_thuc_tt_id,
                "ma_giao_dich": ma_giao_dich, "han_hoan": dong_ho.cong_phut(t["thoi_diem_huy"], 3 * 24 * 60)[:10],
                "nguoi_lap_id": ng.nhan_vien_id})
        thong_bao.gui(conn, quan_ly_ca_trong_ca(conn), "Chờ duyệt", f"Phiếu hoàn cọc {t['so_tien']:,}đ chờ duyệt".replace(",", "."),
                      "phieu_hoan_coc", id_)
        nhat_ky.ghi(conn, ng, "phieu_hoan_coc", id_, "Lập lại" if co else "Thêm", moi={"phieuThuCoc": t["so_phieu"]})
    return id_


def ds_hoan_coc(conn) -> dict:
    ngu_canh = (" FROM phieu_thu_coc t JOIN yeu_cau_decor y ON y.id = t.yeu_cau_decor_id JOIN dat_ban d ON d.id = y.dat_ban_id"
                " JOIN phuong_thuc_tt pt ON pt.id = t.phuong_thuc_tt_id LEFT JOIN ban b ON b.id = d.ban_id")
    cot = ("t.id AS thu_id, t.so_phieu AS so_thu, t.so_tien AS tien_thu, t.thoi_diem AS luc_thu, pt.id AS pt_id, pt.ten AS pt_ten,"
           " t.trang_thai AS tt_thu, d.so_phieu AS so_dat, d.ten_khach, d.sdt_khach, d.gio_hen, d.thoi_diem_huy, d.ly_do_huy, b.ma AS ban")

    def thu(r) -> dict:
        return {"phieuThuCoc": {"id": r["thu_id"], "soPhieu": r["so_thu"], "soTien": r["tien_thu"], "thoiDiem": r["luc_thu"],
                                "phuongThuc": {"id": r["pt_id"], "ten": r["pt_ten"]}, "trangThai": r["tt_thu"]},
                "datBan": {"soPhieu": r["so_dat"], "tenKhach": r["ten_khach"], "sdtKhach": che_sdt(r["sdt_khach"]), "gioHen": r["gio_hen"],
                           "ban": r["ban"], "thoiDiemHuy": r["thoi_diem_huy"], "lyDoHuy": r["ly_do_huy"]}}

    can = nhieu(conn, f"SELECT {cot}{ngu_canh} WHERE t.trang_thai = 'Đang giữ' AND d.trang_thai = 'Đã hủy' AND d.ben_huy <> 'Hệ thống'"
                      " AND NOT EXISTS (SELECT 1 FROM phieu_hoan_coc h WHERE h.phieu_thu_coc_id = t.id) ORDER BY d.thoi_diem_huy")
    phieu = nhieu(conn, f"SELECT h.id, h.so_phieu, h.so_tien, h.ma_giao_dich, h.han_hoan, h.trang_thai, h.thoi_diem_duyet, h.thoi_diem_chi,"
                        " h.ly_do_tu_choi,"
                        f" l.ho_ten AS nguoi_lap, n.ho_ten AS nguoi_duyet, p2.ten AS pt_hoan, {cot}{ngu_canh}"
                        " JOIN phieu_hoan_coc h ON h.phieu_thu_coc_id = t.id JOIN phuong_thuc_tt p2 ON p2.id = h.phuong_thuc_tt_id"
                        " JOIN nhan_vien l ON l.id = h.nguoi_lap_id LEFT JOIN nhan_vien n ON n.id = h.nguoi_duyet_id ORDER BY h.id DESC")
    return {"canHoan": [thu(r) for r in can],
            "phieu": [{"id": r["id"], "soPhieu": r["so_phieu"], "soTien": r["so_tien"], "maGiaoDich": r["ma_giao_dich"],
                       "hanHoan": r["han_hoan"], "trangThai": r["trang_thai"], "lyDoTuChoi": r["ly_do_tu_choi"],
                       "thoiDiemDuyet": r["thoi_diem_duyet"],
                       "thoiDiemChi": r["thoi_diem_chi"], "nguoiLap": r["nguoi_lap"], "nguoiDuyet": r["nguoi_duyet"],
                       "phuongThucHoan": r["pt_hoan"], **thu(r)} for r in phieu]}


def xu_ly_hoan_coc(conn, ng: NguoiGoi, id_: int, hanh_dong: str, ma_giao_dich: str | None = None,
                   ly_do: str | None = None) -> None:
    p = mot(conn, "SELECT * FROM phieu_hoan_coc WHERE id = ?", (id_,))
    if p is None:
        raise khong_tim_thay("phiếu hoàn cọc")
    with giao_dich(conn):
        bay_gio = dong_ho.bay_gio(conn)
        if hanh_dong in ("duyet", "tu-choi"):
            if not co_mot_quyen(conn, ng, "QUAN_LY_CA", "CHU_QUAN"):
                raise tu_choi_quyen(ng, "QUAN_LY_CA", "CHU_QUAN")
            if p["trang_thai"] != "Chờ duyệt":
                raise xung_dot(f"Phiếu đang {p['trang_thai']}")
            if hanh_dong == "tu-choi" and not ly_do:
                raise khong_hop_le("Ghi lý do từ chối để thu ngân sửa phiếu", [{"truong": "lyDo", "message": "Bắt buộc"}])
            # Từ chối chỉ trả phiếu về để lập lại: khách đã hủy đúng hạn nên cọc vẫn là tiền phải hoàn (QT-HD-11)
            conn.execute("UPDATE phieu_hoan_coc SET trang_thai = ?, nguoi_duyet_id = ?, thoi_diem_duyet = ?, ly_do_tu_choi = ?"
                         " WHERE id = ?", ("Đã duyệt" if hanh_dong == "duyet" else "Từ chối", ng.nhan_vien_id, bay_gio,
                                           p["ly_do_tu_choi"] if hanh_dong == "duyet" else ly_do, id_))
            thong_bao.gui(conn, [p["nguoi_lap_id"]], "Hoàn cọc", f"Phiếu {p['so_phieu']} " +
                          ("đã duyệt, chi tiền cho khách" if hanh_dong == "duyet" else f"bị từ chối: {ly_do}. Sửa rồi gửi duyệt lại"),
                          "phieu_hoan_coc", id_)
        else:
            if not co_mot_quyen(conn, ng, "THU_NGAN_TT"):
                raise khong_du_quyen("Thu ngân thanh toán trong ca chi tiền hoàn cọc")
            if p["trang_thai"] != "Đã duyệt":
                raise xung_dot(f"Phiếu đang {p['trang_thai']}", "QT-HD-11")
            ma = _ma_giao_dich(mot(conn, "SELECT * FROM phuong_thuc_tt WHERE id = ?", (p["phuong_thuc_tt_id"],)),
                               ma_giao_dich or p["ma_giao_dich"])
            conn.execute("UPDATE phieu_hoan_coc SET trang_thai = 'Đã chi', thoi_diem_chi = ?, phan_ca_id = ?, ma_giao_dich = ?"
                         " WHERE id = ?", (bay_gio, _ca_con_mo(conn, ng), ma, id_))
            conn.execute("UPDATE phieu_thu_coc SET trang_thai = 'Đã hoàn' WHERE id = ?", (p["phieu_thu_coc_id"],))
        nhat_ky.ghi(conn, ng, "phieu_hoan_coc", id_, {"duyet": "Duyệt", "tu-choi": "Từ chối", "chi": "Chi tiền"}[hanh_dong],
                    ly_do=ly_do if hanh_dong == "tu-choi" else None)


# --------------------------------------------------------------------------- F1.5.9 chốt ca thu ngân (7.14)
def _ca_chot(conn, ng: NguoiGoi) -> dict:
    p_id = ca_thu_tien(conn, ng)
    p = mot(conn, "SELECT p.*, v.ma AS vi_tri FROM phan_ca p JOIN vi_tri v ON v.id = p.vi_tri_id WHERE p.id = ?", (p_id,))
    if p["vi_tri"] != "THU_NGAN":
        raise vi_pham("QT-HD-07", "Chỉ thu ngân chốt ca")
    return p


def tong_hop_ca(conn, phan_ca_id: int, tien_dau_ca: int) -> list[dict]:
    kq = []
    for pt in nhieu(conn, "SELECT * FROM phuong_thuc_tt ORDER BY id"):
        thu = gia_tri(conn, "SELECT coalesce(sum(k.so_tien), 0) FROM khoan_thanh_toan k JOIN hoa_don h ON h.id = k.hoa_don_id"
                            " WHERE h.phan_ca_id = ? AND h.trang_thai = 'Đã thanh toán' AND k.phuong_thuc_tt_id = ?",
                      (phan_ca_id, pt["id"]))
        hoan = gia_tri(conn, "SELECT coalesce(sum(so_tien_hoan), 0) FROM phieu_hoan_tien WHERE phan_ca_id = ?"
                             " AND trang_thai = 'Đã duyệt' AND thoi_diem_chi IS NOT NULL AND phuong_thuc_tt_id = ?", (phan_ca_id, pt["id"]))
        coc = gia_tri(conn, "SELECT coalesce(sum(so_tien), 0) FROM phieu_thu_coc WHERE phan_ca_id = ? AND phuong_thuc_tt_id = ?",
                      (phan_ca_id, pt["id"]))
        hoan_coc = gia_tri(conn, "SELECT coalesce(sum(so_tien), 0) FROM phieu_hoan_coc WHERE phan_ca_id = ?"
                                 " AND trang_thai = 'Đã chi' AND phuong_thuc_tt_id = ?", (phan_ca_id, pt["id"]))
        if pt["la_tien_mat"]:               # cọc nhiều hơn hóa đơn: phần dư trả khách bằng tiền mặt lúc thanh toán (QT-HD-09)
            hoan_coc += gia_tri(conn, "SELECT coalesce(sum(coc_du_tra_khach), 0) FROM hoa_don WHERE phan_ca_id = ?"
                                      " AND trang_thai = 'Đã thanh toán'", (phan_ca_id,))
        if not (thu or hoan or coc or hoan_coc or pt["la_tien_mat"]):
            continue
        he_thong = thu - hoan + coc - hoan_coc + (tien_dau_ca if pt["la_tien_mat"] else 0)
        kq.append({"phuongThucTtId": pt["id"], "ma": pt["ma"], "ten": pt["ten"], "laTienMat": bool(pt["la_tien_mat"]),
                   "thuHoaDon": thu, "hoanTien": hoan, "thuCoc": coc, "hoanCoc": hoan_coc, "soHeThong": he_thong})
    return kq


def _dau_ca(conn, phan_ca_id: int) -> dict | None:
    r = mot(conn, "SELECT t.*, nv.ho_ten FROM tien_dau_ca t JOIN nhan_vien nv ON nv.id = t.nguoi_giao_id WHERE t.phan_ca_id = ?",
            (phan_ca_id,))
    return {"soTien": r["so_tien"], "nguoiGiao": kieu_nguoi(r["nguoi_giao_id"], r["ho_ten"]), "thoiDiemGiao": r["thoi_diem_giao"],
            "thoiDiemXacNhan": r["thoi_diem_xac_nhan"]} if r else None


def ds_tien_dau_ca(conn, ngay_kd: str) -> list[dict]:
    """Các ca thu ngân có thu tiền trong ngày và tiền đầu ca đã giao (QT-HD-07)."""
    return [{"phanCaId": r["id"], "ca": r["ca"], "thuNgan": kieu_nguoi(r["nhan_vien_id"], r["ho_ten"]), "vaiThuNgan": r["vai_thu_ngan"],
             "daChot": r["chot"], **(_dau_ca(conn, r["id"]) or {"soTien": None, "nguoiGiao": None, "thoiDiemGiao": None,
                                                              "thoiDiemXacNhan": None})} for r in nhieu(
        conn, "SELECT p.id, p.nhan_vien_id, p.vai_thu_ngan, nv.ho_ten, c.ma AS ca, (SELECT so_phieu FROM phieu_chot_ca x"
              " WHERE x.phan_ca_id = p.id) AS chot FROM phan_ca p JOIN vi_tri v ON v.id = p.vi_tri_id"
              " JOIN nhan_vien nv ON nv.id = p.nhan_vien_id JOIN ca_lam_viec c ON c.id = p.ca_lam_viec_id WHERE p.ngay = ?"
              " AND p.trang_thai = 'Hiệu lực' AND v.ma = 'THU_NGAN' AND (p.vai_thu_ngan IN ('Thanh toán', 'Cả hai')"
              " OR EXISTS (SELECT 1 FROM tien_dau_ca t WHERE t.phan_ca_id = p.id)) ORDER BY c.gio_bat_dau, nv.ma", (ngay_kd,))]


def giao_tien_dau_ca(conn, ng: NguoiGoi, phan_ca_id: int, so_tien: int) -> None:
    p = mot(conn, "SELECT p.*, v.ma AS vi_tri FROM phan_ca p JOIN vi_tri v ON v.id = p.vi_tri_id WHERE p.id = ?", (phan_ca_id,))
    if p is None:
        raise khong_tim_thay("ca làm")
    if p["vi_tri"] != "THU_NGAN" or p["trang_thai"] != "Hiệu lực":
        raise vi_pham("QT-HD-07", "Chỉ giao tiền đầu ca cho ca thu ngân đang hiệu lực")
    with giao_dich(conn):
        if gia_tri(conn, "SELECT 1 FROM phieu_chot_ca WHERE phan_ca_id = ?", (phan_ca_id,)):
            raise xung_dot("Ca này đã chốt, không giao tiền đầu ca nữa", "QT-HD-07")
        cu = _dau_ca(conn, phan_ca_id)
        if cu and cu["thoiDiemXacNhan"]:
            raise xung_dot("Thu ngân đã xác nhận tiền đầu ca, không sửa được", "QT-HD-07")
        conn.execute("INSERT INTO tien_dau_ca (phan_ca_id, so_tien, nguoi_giao_id, thoi_diem_giao) VALUES (?, ?, ?, ?)"
                     " ON CONFLICT (phan_ca_id) DO UPDATE SET so_tien = excluded.so_tien, nguoi_giao_id = excluded.nguoi_giao_id,"
                     " thoi_diem_giao = excluded.thoi_diem_giao", (phan_ca_id, so_tien, ng.nhan_vien_id, dong_ho.bay_gio(conn)))
        thong_bao.gui(conn, [p["nhan_vien_id"]], "Tiền đầu ca", f"{ng.ho_ten} giao tiền đầu ca {so_tien:,}đ: đếm rồi xác nhận ở màn"
                      .replace(",", ".") + " chốt ca", "phan_ca", phan_ca_id)
        nhat_ky.ghi(conn, ng, "phan_ca", phan_ca_id, "Giao tiền đầu ca", {"soTien": cu["soTien"]} if cu else None, {"soTien": so_tien})


def xac_nhan_tien_dau_ca(conn, ng: NguoiGoi, phan_ca_id: int, so_tien: int) -> None:
    p = mot(conn, "SELECT nhan_vien_id FROM phan_ca WHERE id = ?", (phan_ca_id,))
    if p is None:
        raise khong_tim_thay("ca làm")
    if p["nhan_vien_id"] != ng.nhan_vien_id:
        raise khong_du_quyen("Chỉ thu ngân của ca xác nhận tiền đầu ca")
    with giao_dich(conn):
        cu = _dau_ca(conn, phan_ca_id)
        if cu is None or cu["thoiDiemXacNhan"]:
            raise xung_dot("Tiền đầu ca đã xác nhận rồi" if cu else "Quản lý ca chưa giao tiền đầu ca", "QT-HD-07")
        if cu["soTien"] != so_tien:         # quản lý ca vừa sửa số: thu ngân phải xem lại số mới
            raise xung_dot(f"Quản lý ca đã sửa tiền đầu ca thành {cu['soTien']:,}đ, đếm lại rồi xác nhận".replace(",", "."), "QT-HD-07")
        conn.execute("UPDATE tien_dau_ca SET thoi_diem_xac_nhan = ? WHERE phan_ca_id = ?", (dong_ho.bay_gio(conn), phan_ca_id))
        nhat_ky.ghi(conn, ng, "phan_ca", phan_ca_id, "Nhận tiền đầu ca", moi={"soTien": so_tien})


def _tien_dau_ca_de_chot(conn, p: dict) -> int:
    """QT-HD-07: lấy số quản lý ca giao và thu ngân đã xác nhận, không để thu ngân tự khai lúc chốt."""
    d = _dau_ca(conn, p["id"])
    if d is None and p["vai_thu_ngan"] == "Phụ trách bàn":     # không cầm két
        return 0
    if d is None:
        raise vi_pham("QT-HD-07", "Quản lý ca chưa giao tiền đầu ca. Két không có tiền lẻ thì quản lý ca giao số 0")
    if not d["thoiDiemXacNhan"]:
        raise vi_pham("QT-HD-07", "Xác nhận tiền đầu ca trước khi chốt ca")
    return d["soTien"]


def xem_truoc_chot_ca(conn, ng: NguoiGoi) -> dict:
    p = _ca_chot(conn, ng)
    dau_ca = _dau_ca(conn, p["id"])
    tien_dau_ca = dau_ca["soTien"] if dau_ca else 0
    return {"phanCaId": p["id"], "ngayKd": p["ngay"], "tienDauCa": tien_dau_ca, "dauCa": dau_ca,
            "canTienDauCa": p["vai_thu_ngan"] != "Phụ trách bàn",
            "soHoaDon": gia_tri(conn, "SELECT count(*) FROM hoa_don WHERE phan_ca_id = ? AND trang_thai = 'Đã thanh toán'", (p["id"],)),
            "dong": tong_hop_ca(conn, p["id"], tien_dau_ca),
            "daChot": gia_tri(conn, "SELECT so_phieu FROM phieu_chot_ca WHERE phan_ca_id = ?", (p["id"],))}


def _kiem_so_thuc_te(conn, so_thuc_te: dict) -> None:
    la = set(so_thuc_te) - {r["ma"] for r in nhieu(conn, "SELECT ma FROM phuong_thuc_tt")}
    if la:
        raise khong_hop_le("Phương thức thanh toán không có: " + ", ".join(sorted(la)))


def _ghi_dong_chot(conn, phieu_id: int, phan_ca_id: int, tien_dau_ca: int, so_thuc_te: dict) -> int:
    chenh_tm = 0
    for d in tong_hop_ca(conn, phan_ca_id, tien_dau_ca):
        thuc = so_thuc_te.get(d["ma"])
        if thuc is None:
            raise khong_hop_le("Nhập số tiền mặt đếm được" if d["laTienMat"] else f"Nhập số {d['ten'].lower()} đã đối chiếu",
                               [{"truong": f"soThucTe.{d['ma']}", "message": "Bắt buộc"}])
        conn.execute("INSERT INTO dong_chot_ca (phieu_chot_ca_id, phuong_thuc_tt_id, thu_hoa_don, hoan_tien, thu_coc, hoan_coc,"
                     " so_thuc_te) VALUES (?, ?, ?, ?, ?, ?, ?)",
                     (phieu_id, d["phuongThucTtId"], d["thuHoaDon"], d["hoanTien"], d["thuCoc"], d["hoanCoc"], thuc))
        if d["laTienMat"]:
            chenh_tm = thuc - d["soHeThong"]
    return chenh_tm


def chot_ca(conn, ng: NguoiGoi, so_thuc_te: dict, ly_do: str | None) -> int:
    p = _ca_chot(conn, ng)
    ly_do = (ly_do or "").strip() or None       # lý do trống coi như chưa ghi (trigger chặn khi có chênh lệch)
    _kiem_so_thuc_te(conn, so_thuc_te)
    with giao_dich(conn):
        if gia_tri(conn, "SELECT 1 FROM phieu_chot_ca WHERE phan_ca_id = ?", (p["id"],)):
            raise xung_dot("Ca này đã có phiếu chốt ca")
        tien_dau_ca = _tien_dau_ca_de_chot(conn, p)
        tam = nhieu(conn, "SELECT h.so_hoa_don, b.ma FROM v_hoa_don h JOIN ban b ON b.id = h.ban_id WHERE h.phan_ca_id IS NULL"
                          " AND h.trang_thai = 'Tạm' AND h.nguoi_lap_id = ? ORDER BY h.id", (ng.nhan_vien_id,))
        if tam:
            raise vi_pham("QT-HD-07", "Còn hóa đơn tạm bạn lập chưa thanh toán: "
                          + ", ".join(f"{h['so_hoa_don']} ({h['ma']})" for h in tam)
                          + ". Hết ca thì nhờ thu ngân ca sau lập lại hóa đơn")
        bay_gio = dong_ho.bay_gio(conn)
        id_ = them(conn, "phieu_chot_ca", {
            "so_phieu": so_chung_tu.cap_so(conn, "CC", p["ngay"], "phieu_chot_ca"), "phan_ca_id": p["id"], "ngay_kd": p["ngay"],
            "tien_dau_ca": tien_dau_ca, "so_hoa_don": gia_tri(conn, "SELECT count(*) FROM hoa_don WHERE phan_ca_id = ?"
                                                                    " AND trang_thai = 'Đã thanh toán'", (p["id"],)),
            "ly_do_chenh_lech": ly_do, "thoi_diem_chot": bay_gio})
        chenh = _ghi_dong_chot(conn, id_, p["id"], tien_dau_ca, so_thuc_te)
        if abs(chenh) > tham_so(conn, "NGUONG_CHOT_CA", 50000):
            conn.execute("UPDATE phieu_chot_ca SET da_bao_chu_quan = 1 WHERE id = ?", (id_,))
            thong_bao.gui(conn, thong_bao.nguoi_co_vai_tro(conn, "CHU_QUAN"), "Chênh lệch chốt ca",
                          f"Chốt ca {ng.ho_ten}: tiền mặt lệch {chenh:,}đ – {ly_do}".replace(",", "."), "phieu_chot_ca", id_)
        thong_bao.gui(conn, quan_ly_ca_trong_ca(conn), "Chờ nhận chốt ca", f"{ng.ho_ten} đã chốt ca, chờ nhận bàn giao",
                      "phieu_chot_ca", id_)
        nhat_ky.ghi(conn, ng, "phieu_chot_ca", id_, "Thêm", moi={"tienDauCa": tien_dau_ca, "soThucTe": so_thuc_te,
                                                                  "chenhLechTienMat": chenh})
    return id_


def chi_tiet_chot_ca(conn, id_: int) -> dict:
    p = mot(conn, "SELECT c.*, v.tien_mat_he_thong, v.tien_mat_thuc_te, v.chenh_lech, nv.ho_ten, nv.id AS nv_id FROM phieu_chot_ca c"
                  " JOIN v_phieu_chot_ca v ON v.id = c.id JOIN phan_ca p ON p.id = c.phan_ca_id JOIN nhan_vien nv"
                  " ON nv.id = p.nhan_vien_id WHERE c.id = ?", (id_,))
    if p is None:
        raise khong_tim_thay("phiếu chốt ca")
    return {"id": p["id"], "soPhieu": p["so_phieu"], "phanCaId": p["phan_ca_id"], "ngayKd": p["ngay_kd"],
            "thuNgan": kieu_nguoi(p["nv_id"], p["ho_ten"]), "tienDauCa": p["tien_dau_ca"], "soHoaDon": p["so_hoa_don"],
            "tienMatHeThong": p["tien_mat_he_thong"], "tienMatThucTe": p["tien_mat_thuc_te"], "chenhLech": p["chenh_lech"],
            "lyDoChenhLech": p["ly_do_chenh_lech"], "daBaoChuQuan": bool(p["da_bao_chu_quan"]), "trangThai": p["trang_thai"],
            "thoiDiemChot": p["thoi_diem_chot"], "nguoiNhanId": p["nguoi_nhan_id"], "thoiDiemNhan": p["thoi_diem_nhan"],
            "traLai": {"lyDo": p["ly_do_tra_lai"], "thoiDiem": p["thoi_diem_tra_lai"]} if p["ly_do_tra_lai"] else None,
            "dong": [{"ma": r["ma"], "ten": r["ten"], "thuHoaDon": r["thu_hoa_don"], "hoanTien": r["hoan_tien"],
                      "thuCoc": r["thu_coc"], "hoanCoc": r["hoan_coc"], "soHeThong": r["so_he_thong"],
                      "soThucTe": r["so_thuc_te"], "chenhLech": r["chenh_lech"]} for r in nhieu(
                conn, "SELECT d.*, t.ma, t.ten FROM v_dong_chot_ca d JOIN phuong_thuc_tt t ON t.id = d.phuong_thuc_tt_id"
                      " WHERE d.phieu_chot_ca_id = ? ORDER BY t.id", (id_,))]}


def xu_ly_chot_ca(conn, ng: NguoiGoi, id_: int, hanh_dong: str, ly_do: str | None = None, so_thuc_te: dict | None = None,
                  ly_do_chenh: str | None = None) -> None:
    c = mot(conn, "SELECT c.*, p.nhan_vien_id FROM phieu_chot_ca c JOIN phan_ca p ON p.id = c.phan_ca_id WHERE c.id = ?", (id_,))
    if c is None:
        raise khong_tim_thay("phiếu chốt ca")
    with giao_dich(conn):
        bay_gio = dong_ho.bay_gio(conn)
        if hanh_dong == "nhan":
            if c["trang_thai"] != "Chờ nhận":
                raise xung_dot(f"Phiếu đang {c['trang_thai']}", "QT-HD-07")
            conn.execute("UPDATE phieu_chot_ca SET trang_thai = 'Đã nhận', nguoi_nhan_id = ?, thoi_diem_nhan = ? WHERE id = ?",
                         (ng.nhan_vien_id, bay_gio, id_))
            from app.nhan_vien import dong_quan
            dong_quan.danh_dau_xong(conn, c["nhan_vien_id"], "Chốt ca", c["ngay_kd"])
        elif hanh_dong == "tra-lai":
            if c["trang_thai"] != "Chờ nhận":
                raise xung_dot(f"Phiếu đang {c['trang_thai']}", "QT-HD-07")
            conn.execute("UPDATE phieu_chot_ca SET trang_thai = 'Trả lại', ly_do_tra_lai = ?, nguoi_tra_lai_id = ?,"
                         " thoi_diem_tra_lai = ? WHERE id = ?", (ly_do, ng.nhan_vien_id, bay_gio, id_))
            thong_bao.gui(conn, [c["nhan_vien_id"]], "Chốt ca", f"Phiếu chốt ca bị trả lại: {ly_do}", "phieu_chot_ca", id_)
        else:   # gửi lại sau khi đếm lại
            if c["trang_thai"] != "Trả lại":
                raise xung_dot(f"Phiếu đang {c['trang_thai']}", "QT-HD-07")
            if c["nhan_vien_id"] != ng.nhan_vien_id:
                raise khong_du_quyen("Chỉ thu ngân của ca gửi lại phiếu")
            ly_do_chenh = (ly_do_chenh or "").strip() or None
            _kiem_so_thuc_te(conn, so_thuc_te or {})
            # dòng chốt ca không xóa (NFR-03): sửa số thực tế; lý do giữ tạm lý do cũ để trigger kiểm từng dòng
            if ly_do_chenh:
                conn.execute("UPDATE phieu_chot_ca SET ly_do_chenh_lech = ? WHERE id = ?", (ly_do_chenh, id_))
            for d in tong_hop_ca(conn, c["phan_ca_id"], c["tien_dau_ca"]):
                thuc = (so_thuc_te or {}).get(d["ma"])
                if thuc is not None:
                    conn.execute("UPDATE dong_chot_ca SET so_thuc_te = ? WHERE phieu_chot_ca_id = ? AND phuong_thuc_tt_id = ?",
                                 (thuc, id_, d["phuongThucTtId"]))
            conn.execute("UPDATE phieu_chot_ca SET ly_do_chenh_lech = ?, trang_thai = 'Chờ nhận' WHERE id = ?", (ly_do_chenh, id_))
        nhat_ky.ghi(conn, ng, "phieu_chot_ca", id_, {"nhan": "Nhận bàn giao", "tra-lai": "Trả lại", "gui-lai": "Gửi lại"}[hanh_dong],
                    ly_do=ly_do)


def nguoi_nhan_thong_bao_thanh_toan(conn) -> list[int]:
    return thu_ngan_trong_ca(conn, "Thanh toán", "Cả hai")
