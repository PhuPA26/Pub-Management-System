"""F1.1.1 Sơ đồ bàn và xếp bàn, F1.1.3 chuyển và gộp bàn, F1.1.4 tách bàn (thiết kế CSDL 7.1, 7.5).

Trạng thái bàn do trigger đổi theo order: mở order, ghép, chuyển, đóng (trg_order_*). Ứng dụng chỉ đổi tay các
bước không có order: Chờ dọn → Trống (dọn xong), Đang phục vụ ↔ Chờ thanh toán.
"""
from __future__ import annotations

from app.ban.chung import (ban_cua_order, bao_khach_cho, kiem_khu_cua_ban, kiem_quyen_xep, lay_ban, lay_ban_dang_dung, order_mo_cua_ban,
                           phuc_vu_khu, quan_ly_ca_trong_ca, tham_so, thu_ngan_trong_ca)
from app.chung import dong_ho, nhat_ky, so_chung_tu, thong_bao
from app.chung.ket_noi import gia_tri, giao_dich, mot, nhieu, them
from app.chung.kieu import che_sdt
from app.chung.loi import khong_hop_le, khong_tim_thay, vi_pham, xung_dot
from app.chung.xac_thuc import NguoiGoi
from app.hoa_don.hoa_don_tam import huy_hoa_don_tam


# --------------------------------------------------------------------------- đọc
def khu_vuc(conn) -> list[dict]:
    kq = []
    for k in nhieu(conn, "SELECT * FROM khu_vuc WHERE dang_dung = 1 ORDER BY id"):
        ban = nhieu(conn, "SELECT so_cho, trang_thai FROM ban WHERE khu_vuc_id = ? AND dang_dung = 1", (k["id"],))
        trong: dict[int, int] = {}
        for b in ban:
            if b["trang_thai"] == "Trống":
                trong[b["so_cho"]] = trong.get(b["so_cho"], 0) + 1
        kq.append({"id": k["id"], "ma": k["ma"], "ten": k["ten"], "loaiXep": k["loai_xep"],
                   "laPhongRieng": bool(k["la_phong_rieng"]), "soBan": len(ban),
                   "soBanTrong": sum(trong.values()), "banTrongTheoSoCho": {str(s): n for s, n in sorted(trong.items())}})
    return kq


def _dat_sap_den(conn, ban_id: int, bay_gio: str, phut: float) -> dict | None:
    return mot(conn, "SELECT * FROM dat_ban WHERE ban_id = ? AND trang_thai = 'Chờ đến'"
                     " AND coalesce(chan_tu, gio_hen) <= datetime(?, '+' || ? || ' minutes')"
                     " AND gio_hen >= datetime(?, '-' || ? || ' minutes') ORDER BY gio_hen LIMIT 1",
               (ban_id, bay_gio, int(phut), bay_gio, int(tham_so(conn, "PHUT_GIU_PHONG_VIP_CO_COC", 60))))


def _dat_can_chuyen(conn, b: dict) -> tuple[dict | None, list[str]]:
    """QT-BG-02: đưa khách vào bàn có đặt trước sắp tới thì cảnh báo, kèm phiếu đặt cần chuyển sang bàn khác."""
    d = _dat_sap_den(conn, b["id"], dong_ho.bay_gio(conn), tham_so(conn, "PHUT_CANH_BAO_DAT_TRUOC", 60))
    if d is None:
        return None, []
    return ({"id": d["id"], "soPhieu": d["so_phieu"], "tenKhach": d["ten_khach"], "gioHen": d["gio_hen"],
             "soKhach": d["so_khach"]},
            [f"Bàn {b['ma']} có khách đặt {d['ten_khach']} lúc {d['gio_hen'][11:16]}; chuyển đặt trước sang bàn khác"])


def ban(conn, khu: str | None = None, so_khach: int | None = None, ban_id: int | None = None) -> list[dict]:
    bay_gio = dong_ho.bay_gio(conn)
    canh_bao = tham_so(conn, "PHUT_CANH_BAO_DAT_TRUOC", 60)
    dk, ts = ["b.dang_dung = 1"], []
    if khu:
        dk.append("(k.ma = ? OR k.id = ?)"); ts += [khu, int(khu) if str(khu).isdigit() else -1]
    if ban_id:
        dk.append("b.id = ?"); ts.append(ban_id)
    kq = []
    for b in nhieu(conn, "SELECT b.*, k.ma AS ma_khu, k.ten AS ten_khu, k.loai_xep FROM ban b"
                         " JOIN khu_vuc k ON k.id = b.khu_vuc_id WHERE " + " AND ".join(dk) + " ORDER BY k.id, b.ma", ts):
        lien_ke = [r["ma"] for r in nhieu(conn, "SELECT b2.ma FROM v_ban_lien_ke l JOIN ban b2 ON b2.id = l.ban_lien_ke_id"
                                               " WHERE l.ban_id = ? ORDER BY b2.ma", (b["id"],))]
        o = order_mo_cua_ban(conn, b["id"])
        order = None
        if o:
            cac_ban = ban_cua_order(conn, o["id"])
            order = {"id": o["id"], "soOrder": o["so_order"], "soKhach": o["so_khach"], "gioVao": o["thoi_diem_mo"],
                     "banChinh": next(x["ma"] for x in cac_ban if x["vai_tro"] == "Bàn chính"),
                     "banGhep": [x["ma"] for x in cac_ban if x["vai_tro"] == "Bàn ghép"], "vaiBan": o["vai_ban"],
                     "phienBan": o["phien_ban"]}
        d = _dat_sap_den(conn, b["id"], bay_gio, canh_bao)
        dat = {"id": d["id"], "soPhieu": d["so_phieu"], "tenKhach": d["ten_khach"], "sdtKhach": che_sdt(d["sdt_khach"]),
               "soKhach": d["so_khach"], "gioHen": d["gio_hen"]} if d else None
        if so_khach and (b["trang_thai"] != "Trống" or b["so_cho"] < so_khach):
            continue
        kq.append({"id": b["id"], "ma": b["ma"], "khuVuc": {"id": b["khu_vuc_id"], "ma": b["ma_khu"], "ten": b["ten_khu"],
                                                           "loaiXep": b["loai_xep"]},
                   "soCho": b["so_cho"], "trangThai": b["trang_thai"], "lienKe": lien_ke, "order": order,
                   "datTruoc": dat, "sapDen": bool(dat) and b["trang_thai"] == "Trống"})
    return kq


# --------------------------------------------------------------------------- xếp bàn (7.1)
def _lich_su(conn, ng: NguoiGoi, order_id: int, loai: str, ban_den: int, ban_tu: int | None = None,
             order_lq: int | None = None) -> None:
    them(conn, "lich_su_ban_order", {"don_goi_mon_id": order_id, "loai": loai, "ban_tu_id": ban_tu, "ban_den_id": ban_den,
                                     "order_lien_quan_id": order_lq, "thoi_diem": dong_ho.bay_gio(conn),
                                     "nguoi_thuc_hien_id": ng.nhan_vien_id})


def _mo_order(conn, ng: NguoiGoi, ban_id: int, so_khach: int, dat_ban_id: int | None = None,
              tach_tu: int | None = None) -> int:
    bay_gio = dong_ho.bay_gio(conn)
    ngay = dong_ho.ngay_kd_cua(bay_gio)
    return them(conn, "don_goi_mon", {
        "so_order": so_chung_tu.cap_so(conn, "OD", ngay, "don_goi_mon", "so_order"), "ngay_kd": ngay, "ban_id": ban_id,
        "dat_ban_id": dat_ban_id, "so_khach": so_khach, "thoi_diem_mo": bay_gio, "nguoi_mo_id": ng.nhan_vien_id,
        "tach_tu_order_id": tach_tu})


def xep_ban(conn, ng: NguoiGoi, ma: str, so_khach: int, nhan_dat_truoc: bool, dat_ban_id: int | None,
            ghep: list[str]) -> dict:
    b = lay_ban_dang_dung(conn, ma)
    kiem_quyen_xep(conn, ng, b["loai_xep"])
    with giao_dich(conn):
        bay_gio = dong_ho.bay_gio(conn)
        b = lay_ban(conn, ma)
        dat = None
        if nhan_dat_truoc or b["trang_thai"] == "Đã đặt":
            if not nhan_dat_truoc:
                d = _dat_sap_den(conn, b["id"], bay_gio, 24 * 60)
                raise vi_pham("QT-BG-01", f"Bàn {b['ma']} đã đặt" + (f" cho {d['ten_khach']} lúc {d['gio_hen'][11:16]}"
                                                                       if d else "") + "; chỉ xếp cho đúng khách đã đặt")
            dat = mot(conn, "SELECT * FROM dat_ban WHERE id = ?", (dat_ban_id,)) if dat_ban_id else \
                _dat_sap_den(conn, b["id"], bay_gio, 24 * 60)
            if dat is None or dat["ban_id"] != b["id"] or dat["trang_thai"] != "Chờ đến":
                raise vi_pham("QT-BG-01", f"Bàn {b['ma']} không có đặt bàn đang chờ đến")
            if dong_ho.ngay_kd_cua(dat["gio_hen"]) != dong_ho.ngay_kd_cua(bay_gio):
                g = dat["gio_hen"]
                raise vi_pham("QT-BG-02", f"Đặt bàn {dat['so_phieu']} hẹn {g[11:16]} ngày {g[8:10]}/{g[5:7]}/{g[:4]}, không phải"
                                          " hôm nay; đổi giờ hẹn của phiếu trước, hoặc xếp như khách vãng lai")
        if b["trang_thai"] not in ("Trống", "Đã đặt"):
            raise xung_dot(f"Bàn {b['ma']} đang {b['trang_thai']}", "QT-BG-01")
        can_chuyen, bao_dat = _dat_can_chuyen(conn, b) if dat is None else (None, [])
        order_id = _mo_order(conn, ng, b["id"], so_khach, dat["id"] if dat else None)
        _lich_su(conn, ng, order_id, "Mở bàn", b["id"])
        khu = {b["khu_vuc_id"]}
        for m in ghep:
            g = lay_ban_dang_dung(conn, m)
            if g["trang_thai"] != "Trống":
                raise vi_pham("F1.1.1", f"Bàn {g['ma']} không còn Trống nên không ghép được")
            them(conn, "order_ban_ghep", {"don_goi_mon_id": order_id, "ban_id": g["id"], "thoi_diem_ghep": bay_gio,
                                          "nguoi_thuc_hien_id": ng.nhan_vien_id})
            _lich_su(conn, ng, order_id, "Ghép bàn", g["id"])
            khu.add(g["khu_vuc_id"])
        tong_cho = gia_tri(conn, "SELECT sum(b.so_cho) FROM v_ban_dang_mo m JOIN ban b ON b.id = m.ban_id"
                                 " WHERE m.don_goi_mon_id = ?", (order_id,))
        if dat:
            conn.execute("UPDATE dat_ban SET trang_thai = 'Đã nhận bàn' WHERE id = ?", (dat["id"],))
        ten_ban = b["ma"] + ("+" + "+".join(m.upper() for m in ghep) if ghep else "")
        thong_bao.gui(conn, phuc_vu_khu(conn, khu), "Bàn mới", f"Bàn {ten_ban}, {so_khach} khách", "don_goi_mon", order_id)
        nhat_ky.ghi(conn, ng, "don_goi_mon", order_id, "Thêm",
                    moi={"ban": ten_ban, "soKhach": so_khach, "datBan": dat["so_phieu"] if dat else None})
    kq = ban(conn, ban_id=b["id"])[0]
    kq["datCanChuyen"] = can_chuyen
    kq["canhBao"] = ([f"Nhóm {so_khach} khách đông hơn {tong_cho} chỗ"] if so_khach > tong_cho else []) + bao_dat
    return kq


def yeu_cau_vip(conn, ng: NguoiGoi, so_khach: int, ma: str | None) -> dict:
    """QT-BG-01: thu ngân không xếp phòng VIP, chuyển yêu cầu của khách tại quầy cho quản lý ca đang trực."""
    b = lay_ban_dang_dung(conn, ma) if ma else None
    if b and b["loai_xep"] != "VIP":
        raise khong_hop_le(f"Bàn {b['ma']} không phải phòng VIP")
    with giao_dich(conn):
        ql = quan_ly_ca_trong_ca(conn)
        if not ql:
            raise vi_pham("QT-BG-01", "Không có quản lý ca nào đang trong ca để nhận yêu cầu")
        lien_quan = ("ban", b["id"]) if b else \
            ("khu_vuc", gia_tri(conn, "SELECT id FROM khu_vuc WHERE loai_xep = 'VIP' ORDER BY id LIMIT 1"))
        thong_bao.gui(conn, ql, "Yêu cầu phòng VIP", f"{ng.ho_ten} chuyển yêu cầu phòng VIP: {so_khach} khách đang ở quầy"
                      + (f", muốn phòng {b['ma']}" if b else ""), *lien_quan)
        nhat_ky.ghi(conn, ng, *lien_quan, "Yêu cầu phòng VIP", moi={"soKhach": so_khach, "ban": b["ma"] if b else None})
    return {"quanLyCa": [gia_tri(conn, "SELECT ho_ten FROM nhan_vien WHERE id = ?", (i,)) for i in ql]}

# --------------------------------------------------------------------------- dọn bàn, yêu cầu thanh toán (F1.2.1)
def don_xong(conn, ng: NguoiGoi, ma: str) -> dict:
    b = lay_ban(conn, ma)
    kiem_khu_cua_ban(conn, ng, b)
    with giao_dich(conn):
        if b["trang_thai"] != "Chờ dọn":
            raise xung_dot(f"Bàn {b['ma']} đang {b['trang_thai']}", "QT-BG-07")
        conn.execute("UPDATE ban SET trang_thai = 'Trống' WHERE id = ?", (b["id"],))
        bao_khach_cho(conn, b)
        nhat_ky.ghi(conn, ng, "ban", b["id"], "Đổi trạng thái", {"trang_thai": "Chờ dọn"}, {"trang_thai": "Trống"})
    return ban(conn, ban_id=b["id"])[0]


def yeu_cau_thanh_toan(conn, ng: NguoiGoi, ma: str) -> dict:
    from app.ban.chung import kiem_khu_phuc_vu
    b = lay_ban(conn, ma)
    o = order_mo_cua_ban(conn, b["id"])
    if o is None:
        raise xung_dot(f"Bàn {b['ma']} không có order đang mở", "QT-BG-07")
    kiem_khu_phuc_vu(conn, ng, o["id"])
    with giao_dich(conn):
        if not gia_tri(conn, "SELECT 1 FROM v_dong_order WHERE don_goi_mon_id = ? AND so_luong_tinh > 0", (o["id"],)):
            raise vi_pham("QT-BG-07", "Order chưa có món tính tiền")
        chua_ra = nhieu(conn, "SELECT d.trang_thai, d.so_luong_tinh, m.ten FROM v_dong_order d JOIN mon m ON m.id = d.mon_id"
                              " WHERE d.don_goi_mon_id = ? AND d.so_luong_tinh > 0"
                              " AND d.trang_thai IN ('Chờ xác nhận', 'Chờ làm', 'Đang làm', 'Đã xong') ORDER BY d.id", (o["id"],))
        cho_qr = [x["ten"] for x in chua_ra if x["trang_thai"] == "Chờ xác nhận"]
        if cho_qr:
            raise vi_pham("QT-KQ-08", "Còn món khách gọi qua QR chưa xác nhận: " + ", ".join(cho_qr)
                          + "; xác nhận hoặc từ chối trước khi yêu cầu thanh toán")
        cac_ban = ban_cua_order(conn, o["id"])
        if any(x["trang_thai"] == "Chờ thanh toán" for x in cac_ban):
            raise xung_dot("Bàn đã yêu cầu thanh toán")
        for x in cac_ban:
            conn.execute("UPDATE ban SET trang_thai = 'Chờ thanh toán' WHERE id = ?", (x["id"],))
        thong_bao.gui(conn, thu_ngan_trong_ca(conn, "Thanh toán", "Cả hai"), "Chờ thanh toán",
                      f"Bàn {b['ma']} yêu cầu thanh toán", "don_goi_mon", o["id"])
        nhat_ky.ghi(conn, ng, "don_goi_mon", o["id"], "Yêu cầu thanh toán")
    return {**ban(conn, ban_id=b["id"])[0], "canhBao": [
        "Còn món chưa ra: " + ", ".join(f"{x['ten']} × {x['so_luong_tinh']} ({x['trang_thai'].lower()})" for x in chua_ra)]
        if chua_ra else []}


def ve_dang_phuc_vu(conn, order_id: int) -> None:
    """Gọi thêm món, hủy dòng... khi bàn đang Chờ thanh toán: bàn về Đang phục vụ (QT-BG-07)."""
    conn.execute("UPDATE ban SET trang_thai = 'Đang phục vụ' WHERE trang_thai = 'Chờ thanh toán'"
                 " AND id IN (SELECT ban_id FROM v_ban_dang_mo WHERE don_goi_mon_id = ?)", (order_id,))


# --------------------------------------------------------------------------- chuyển, gộp (7.5)
def _order_cua_ban_chinh(conn, b: dict) -> dict:
    o = order_mo_cua_ban(conn, b["id"])
    if o is None:
        raise xung_dot(f"Bàn {b['ma']} không có order đang mở")
    if o["vai_ban"] != "Bàn chính":
        raise vi_pham("QT-BG-05", f"Bàn {b['ma']} đang ghép vào order của bàn khác; thao tác trên bàn chính")
    return o


def _bao_doi_ban(conn, ng: NguoiGoi, loai: str, khu: set[int], noi_dung: str, order_id: int, hd_huy: list[str]) -> None:
    """QT-BG-05, 13: phục vụ hai khu phải biết để bưng đúng bàn, thu ngân thanh toán phải biết để tính đúng bàn."""
    thong_bao.gui(conn, phuc_vu_khu(conn, khu), loai, noi_dung, "don_goi_mon", order_id)
    if hd_huy:
        noi_dung += f"; hóa đơn tạm {', '.join(hd_huy)} đã hủy, lập lại khi khách trả tiền"
    thong_bao.gui(conn, set(thu_ngan_trong_ca(conn, "Thanh toán", "Cả hai")) - {ng.nhan_vien_id}, loai, noi_dung,
                  "don_goi_mon", order_id)


def chuyen_ban(conn, ng: NguoiGoi, ma: str, ma_dich: str) -> dict:
    nguon, dich = lay_ban(conn, ma), lay_ban_dang_dung(conn, ma_dich)
    kiem_quyen_xep(conn, ng, nguon["loai_xep"], dich["loai_xep"])
    with giao_dich(conn):
        o = _order_cua_ban_chinh(conn, nguon)
        if dich["trang_thai"] != "Trống":
            raise vi_pham("QT-BG-05", f"Bàn đích {dich['ma']} phải Trống")
        can_chuyen, bao_dat = _dat_can_chuyen(conn, dich)
        bay_gio = dong_ho.bay_gio(conn)
        hd_huy = huy_hoa_don_tam(conn, [o["id"]], "Chuyển bàn")
        for g in nhieu(conn, "SELECT ban_id FROM order_ban_ghep WHERE don_goi_mon_id = ? AND thoi_diem_bo IS NULL", (o["id"],)):
            conn.execute("UPDATE order_ban_ghep SET thoi_diem_bo = ? WHERE don_goi_mon_id = ? AND ban_id = ?",
                         (bay_gio, o["id"], g["ban_id"]))
        conn.execute("UPDATE don_goi_mon SET ban_id = ?, phien_ban = phien_ban + 1 WHERE id = ?", (dich["id"], o["id"]))
        _lich_su(conn, ng, o["id"], "Chuyển bàn", dich["id"], nguon["id"])
        _bao_doi_ban(conn, ng, "Chuyển bàn", {nguon["khu_vuc_id"], dich["khu_vuc_id"]},
                     f"Bàn {nguon['ma']} chuyển sang {dich['ma']}", o["id"], hd_huy)
        nhat_ky.ghi(conn, ng, "don_goi_mon", o["id"], "Chuyển bàn", {"ban": nguon["ma"]}, {"ban": dich["ma"]})
    return {**ban(conn, ban_id=dich["id"])[0], "datCanChuyen": can_chuyen, "canhBao": bao_dat}


def _ke_chung(conn, ng: NguoiGoi, order_dich: int, cac_ban: list[int], bay_gio: str) -> None:
    """Các bàn của order bị gộp thành bàn ghép của order đích, khách vẫn ngồi ở đó. Mỗi bàn phải liền kề một bàn đã có."""
    con = list(cac_ban)
    while con:
        da_co = {b["id"] for b in ban_cua_order(conn, order_dich)}
        ke = next((b for b in con if gia_tri(
            conn, f"SELECT 1 FROM v_ban_lien_ke WHERE ban_id = ? AND ban_lien_ke_id IN ({','.join('?' for _ in da_co)})",
            (b, *da_co))), None)
        ten = gia_tri(conn, "SELECT ma FROM ban WHERE id = ?", (ke or con[0],))
        if ke is None:
            raise vi_pham("QT-BG-05", f"Bàn {ten} không liền kề bàn nhận nên không kê chung được; chọn khách dồn sang")
        if gia_tri(conn, "SELECT 1 FROM order_ban_ghep WHERE don_goi_mon_id = ? AND ban_id = ?", (order_dich, ke)):
            raise vi_pham("QT-BG-05", f"Bàn {ten} từng ghép vào order này rồi bỏ ghép; chọn khách dồn sang")
        them(conn, "order_ban_ghep", {"don_goi_mon_id": order_dich, "ban_id": ke, "thoi_diem_ghep": bay_gio,
                                      "nguoi_thuc_hien_id": ng.nhan_vien_id})
        _lich_su(conn, ng, order_dich, "Ghép bàn", ke)
        con.remove(ke)


def gop_ban(conn, ng: NguoiGoi, ma: str, ma_dich: str, cach: str) -> dict:
    """QT-BG-05. `cach`: "Dồn sang" (khách ngồi hết sang bàn đích, bàn nguồn chờ dọn) hoặc "Kê chung" (hai bàn kê sát,
    bàn nguồn thành bàn ghép của bàn đích, vẫn đang phục vụ)."""
    nguon, dich = lay_ban(conn, ma), lay_ban(conn, ma_dich)
    kiem_quyen_xep(conn, ng, nguon["loai_xep"], dich["loai_xep"])
    with giao_dich(conn):
        o_n, o_d = _order_cua_ban_chinh(conn, nguon), _order_cua_ban_chinh(conn, dich)
        if o_n["id"] == o_d["id"]:
            raise khong_hop_le("Hai bàn cùng một order")
        if gia_tri(conn, "SELECT 1 FROM hoa_don WHERE don_goi_mon_id = ? AND trang_thai = 'Đã thanh toán'", (o_n["id"],)):
            raise vi_pham("QT-BG-05", f"Order bàn {nguon['ma']} đã thanh toán một phần, không gộp được")
        bay_gio = dong_ho.bay_gio(conn)
        hd_huy = huy_hoa_don_tam(conn, [o_n["id"], o_d["id"]], "Gộp bàn")
        ban_nguon = [b["id"] for b in ban_cua_order(conn, o_n["id"])]
        conn.execute("UPDATE de_nghi_giam_gia SET trang_thai = 'Đã hủy' WHERE don_goi_mon_id = ? AND trang_thai = 'Chờ duyệt'",
                     (o_n["id"],))
        conn.execute("UPDATE dong_order SET don_goi_mon_id = ? WHERE don_goi_mon_id = ?", (o_d["id"], o_n["id"]))
        for g in nhieu(conn, "SELECT ban_id FROM order_ban_ghep WHERE don_goi_mon_id = ? AND thoi_diem_bo IS NULL", (o_n["id"],)):
            conn.execute("UPDATE order_ban_ghep SET thoi_diem_bo = ? WHERE don_goi_mon_id = ? AND ban_id = ?",
                         (bay_gio, o_n["id"], g["ban_id"]))
        conn.execute("UPDATE don_goi_mon SET trang_thai = 'Đã đóng', ly_do_dong = 'Gộp bàn', thoi_diem_dong = ?,"
                     " gop_vao_order_id = ?, phien_ban = phien_ban + 1 WHERE id = ?", (bay_gio, o_d["id"], o_n["id"]))
        conn.execute("UPDATE don_goi_mon SET so_khach = so_khach + ?, phien_ban = phien_ban + 1 WHERE id = ?",
                     (o_n["so_khach"], o_d["id"]))
        _lich_su(conn, ng, o_d["id"], "Gộp bàn", dich["id"], nguon["id"], o_n["id"])
        if cach == "Kê chung":
            _ke_chung(conn, ng, o_d["id"], ban_nguon, bay_gio)
        ve_dang_phuc_vu(conn, o_d["id"])
        _bao_doi_ban(conn, ng, "Gộp bàn", {nguon["khu_vuc_id"], dich["khu_vuc_id"]}, f"Bàn {nguon['ma']} gộp vào {dich['ma']}"
                     + (", kê chung hai bàn" if cach == "Kê chung" else ", khách dồn sang"), o_d["id"], hd_huy)
        nhat_ky.ghi(conn, ng, "don_goi_mon", o_n["id"], "Gộp bàn", moi={"gopVaoOrder": o_d["so_order"], "cach": cach})
    return ban(conn, ban_id=dich["id"])[0]


# --------------------------------------------------------------------------- tách (7.5, QT-BG-13)
def tach_dong_order(conn, dong: dict, so_luong: int, order_dich: int) -> int:
    """Tách `so_luong` của dòng sang order đích: dòng mới cùng món, giá, giờ gọi, trạng thái, hạn ra món; giữ tồn
    chuyển theo tỷ lệ; dòng_order_tach trỏ về dòng gốc. Dùng chung với duyệt hủy một phần (7.3). Trả id dòng mới."""
    conn.execute("UPDATE dong_order SET so_luong_goi = so_luong_goi - ? WHERE id = ?", (so_luong, dong["id"]))
    moi = them(conn, "dong_order", {k: dong[k] for k in (
        "mon_id", "gia_luc_goi", "ghi_chu", "nguon", "nguoi_goi_id", "tai_khoan_khach_id", "thoi_diem_goi",
        "nguoi_xac_nhan_id", "thoi_diem_xac_nhan", "han_ra_mon", "thoi_diem_bat_dau", "thoi_diem_xong",
        "thoi_diem_phuc_vu", "nguoi_phuc_vu_id", "trang_thai")} | {"don_goi_mon_id": order_dich, "so_luong_goi": so_luong})
    them(conn, "dong_order_tach", {"dong_order_id": moi, "tach_tu_dong_id": dong["id"]})
    for g in nhieu(conn, "SELECT * FROM giu_ton WHERE dong_order_id = ?", (dong["id"],)):
        conn.execute("UPDATE giu_ton SET luong_giu = round(luong_giu - ?, 3) WHERE dong_order_id = ? AND nguyen_lieu_id = ?",
                     (round(so_luong * g["luong_moi_don_vi"], 3), dong["id"], g["nguyen_lieu_id"]))
        them(conn, "giu_ton", {"dong_order_id": moi, "nguyen_lieu_id": g["nguyen_lieu_id"],
                               "luong_moi_don_vi": g["luong_moi_don_vi"],
                               "luong_giu": round(so_luong * g["luong_moi_don_vi"], 3), "thoi_diem_giu": g["thoi_diem_giu"]})
    return moi


def tach_ban(conn, ng: NguoiGoi, ma: str, ma_dich: str, so_khach: int, dong: list[dict]) -> dict:
    nguon, dich = lay_ban(conn, ma), lay_ban_dang_dung(conn, ma_dich)
    kiem_quyen_xep(conn, ng, dich["loai_xep"])
    if nguon["loai_xep"] != dich["loai_xep"]:
        kiem_quyen_xep(conn, ng, "VIP")
    if not dong:
        raise khong_hop_le("Chọn dòng order cần chuyển")
    # Một dòng gửi hai lần thì cộng lại, để kiểm và tách theo tổng
    gop: dict[int, int] = {}
    for x in dong:
        gop[x["dong_order_id"]] = gop.get(x["dong_order_id"], 0) + x["so_luong"]
    dong = [{"dong_order_id": k, "so_luong": v} for k, v in gop.items()]
    with giao_dich(conn):
        o = _order_cua_ban_chinh(conn, nguon)
        if dich["trang_thai"] != "Trống":
            raise vi_pham("QT-BG-13", f"Bàn đích {dich['ma']} phải Trống")
        can_chuyen, bao_dat = _dat_can_chuyen(conn, dich)
        if so_khach >= o["so_khach"]:
            raise vi_pham("QT-BG-13", "Số khách sang bàn mới phải ít hơn số khách của bàn cũ")
        hd_huy = huy_hoa_don_tam(conn, [o["id"]], "Tách bàn")
        moi = _mo_order(conn, ng, dich["id"], so_khach, tach_tu=o["id"])
        tinh = {r["id"]: r for r in nhieu(conn, "SELECT * FROM v_dong_order WHERE don_goi_mon_id = ?", (o["id"],))}
        for i, x in enumerate(dong):
            d = tinh.get(x["dong_order_id"])
            if d is None or d["trang_thai"] in ("Đã hủy", "Hủy sau chế biến"):
                raise khong_hop_le("Dòng order không thuộc bàn hoặc đã hủy", [{"truong": f"dong[{i}]", "message": "Dòng không hợp lệ"}])
            da_tinh = gia_tri(conn, "SELECT coalesce(sum(dh.so_luong), 0) FROM dong_hoa_don dh JOIN hoa_don h"
                                    " ON h.id = dh.hoa_don_id AND h.trang_thai = 'Đã thanh toán' WHERE dh.dong_order_id = ?",
                              (d["id"],))
            co_the = d["so_luong_tinh"] - da_tinh
            if x["so_luong"] > co_the:
                raise vi_pham("QT-BG-13", f"Dòng {d['id']} chỉ còn {co_the} phần chuyển được",
                              [{"truong": f"dong[{i}].soLuong", "message": f"Tối đa {co_the}"}])
            if x["so_luong"] == d["so_luong_goi"] and da_tinh == 0:
                conn.execute("UPDATE dong_order SET don_goi_mon_id = ? WHERE id = ?", (moi, d["id"]))
            else:
                tach_dong_order(conn, d, x["so_luong"], moi)
            d["so_luong_tinh"] -= x["so_luong"]
        if not gia_tri(conn, "SELECT 1 FROM v_dong_order WHERE don_goi_mon_id = ? AND so_luong_tinh > 0", (o["id"],)):
            raise vi_pham("QT-BG-13", "Order cũ phải còn ít nhất một dòng; chuyển hết thì dùng chuyển bàn")
        conn.execute("UPDATE don_goi_mon SET so_khach = so_khach - ?, phien_ban = phien_ban + 1 WHERE id = ?",
                     (so_khach, o["id"]))
        _lich_su(conn, ng, moi, "Tách bàn", dich["id"], nguon["id"], o["id"])
        _bao_doi_ban(conn, ng, "Tách bàn", {nguon["khu_vuc_id"], dich["khu_vuc_id"]},
                     f"Tách {so_khach} khách từ bàn {nguon['ma']} sang {dich['ma']}", moi, hd_huy)
        nhat_ky.ghi(conn, ng, "don_goi_mon", moi, "Tách bàn", moi={"tuBan": nguon["ma"], "dong": dong})
    return {"banNguon": ban(conn, ban_id=nguon["id"])[0], "banDich": ban(conn, ban_id=dich["id"])[0],
            "datCanChuyen": can_chuyen, "canhBao": bao_dat}


def lay_order(conn, order_id: int) -> dict:
    o = mot(conn, "SELECT * FROM don_goi_mon WHERE id = ?", (order_id,))
    if o is None:
        raise khong_tim_thay("order")
    return o
